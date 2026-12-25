import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
import sys,os,json,struct,math;sys.path[:0]=[(ROOT+'/hero'),(ROOT+'/game')]
from lib import *;from human import *;import bmesh
from mathutils.bvhtree import BVHTree;from mathutils import kdtree
from bvh import BVH
NB=13380;K_=1.07;OUT=(ROOT+'/game/out/');os.makedirs(OUT,exist_ok=True)
MO=(os.environ.get('CMU_MOCAP','cmu-mocap/data').rstrip('/')+'/')
# uv
_vt=[];_ft=[]
for l in open(D+'3dobjs/base.obj'):
    if l.startswith('vt '):_vt.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('f '):_ft.append([[int(y)-1 for y in x.split('/')[:2]] for x in l.split()[1:]])
VT=np.array(_vt);FT=[q for q in _ft if max(a[0] for a in q)<NB and len(q)==4];FB=np.array([[a[0] for a in q] for q in FT]);FU=np.array([[a[1] for a in q] for q in FT])
FING={};
JO=['pelvis','spine_01','spine_02','spine_03','neck_01','head']+[f'{b}_{s}' for s in 'lr' for b in('clavicle','upperarm','lowerarm','hand','thigh','calf','foot','ball')]
PAR={b:(RIG[b].get('parent') if RIG[b].get('parent') in JO else None) for b in JO}
def red_w(w):
    r=np.zeros((len(w),len(JO)))
    for i,b in enumerate(BN):
        t=b
        if t not in JO:
            s=t[-2:];t='hand'+s if t.split('_')[0] in('index','middle','ring','pinky','thumb') else 'pelvis'
        r[:,JO.index(t)]+=w[:,i]
    return r
RW=red_w(W[:NB])
AD=[set() for _ in range(NB)]
for q in FB:
    for i in range(4):AD[q[i]].add(q[(i+1)%4]);AD[q[(i+1)%4]].add(q[i])
_I=np.concatenate([np.full(len(a),i) for i,a in enumerate(AD)]);_J=np.array([j for a in AD for j in a]);_D=np.maximum(1,np.bincount(_I,minlength=NB))
def lap(x):
    r=np.zeros_like(x);np.add.at(r,_I,x[_J]);return r/(_D[:,None] if x.ndim>1 else _D)
def nrm(v,F=FB):
    n=np.cross(v[F[:,2]]-v[F[:,0]],v[F[:,3]]-v[F[:,1]]);r=np.zeros_like(v)
    for i in range(4):np.add.at(r,F[:,i],n)
    return r/(np.linalg.norm(r,axis=1)[:,None]+1e-12)
def wsum(*b):return sum(RW[:,JO.index(x)] for x in b)
def mkmesh(p,F,U,wts):
    ids=np.unique(F);mp=-np.ones(len(p),int);mp[ids]=np.arange(len(ids));bm=bmesh.new();L=bm.loops.layers.uv.new('uv');dv=bm.verts.layers.deform.new();vs=[]
    for i in ids:
        v=bm.verts.new(p[i]);
        for j in np.nonzero(wts[i]>.01)[0]:v[dv][int(j)]=float(wts[i,j])
        vs.append(v)
    for q,u in zip(F,U):
        f=bm.faces.new([vs[mp[i]] for i in q]);f.smooth=True
        for l,t in zip(f.loops,u):l[L].uv=VT[t]
    return bm
def cut(bm,planes):
    for co,no in planes:bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector(co),plane_no=Vector(no).normalized(),clear_outer=True)
    bm.verts.ensure_lookup_table();seen=set();best=[]
    for v in bm.verts:
        if v in seen:continue
        st=[v];isl=[];seen.add(v)
        while st:
            a=st.pop();isl.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen:seen.add(b);st.append(b)
        if len(isl)>len(best):best=isl
    k=set(best);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in k],context='VERTS');return bm
def toobj(bm,name):
    m=bpy.data.meshes.new(name);bm.to_mesh(m);bm.free();o=link(bpy.data.objects.new(name,m))
    for b in JO:o.vertex_groups.new(name=b)
    return o
def fin(o,tris,solid=0,smooth=0):
    "decimate and read arrays"
    if smooth:s=o.modifiers.new('sm','SMOOTH');s.iterations=smooth;s.factor=.5
    if solid:s=o.modifiers.new('so','SOLIDIFY');s.thickness=solid;s.offset=-1;s.use_rim_only=True
    n=sum(len(p.vertices)-2 for p in o.data.polygons)*(1.05 if solid else 1)
    if tris and tris<n:d=o.modifiers.new('d','DECIMATE');d.ratio=tris/n;d.use_collapse_triangulate=True
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();P=np.array([v.co[:] for v in m.vertices]);N_=np.array([v.normal[:] for v in m.vertices]);w=np.zeros((len(P),len(JO)))
    for v in m.vertices:
        for g in v.groups:w[v.index,g.group]=g.weight
    uv=m.uv_layers[0].data;key={};pi=[];uu=[];idx=[]
    for t in m.loop_triangles:
        for li,vi in zip(t.loops,t.vertices):
            u=uv[li].uv;k=(vi,round(u[0],4),round(u[1],4))
            if k not in key:key[k]=len(pi);pi.append(vi);uu.append((u[0],u[1]))
            idx.append(key[k])
    pi=np.array(pi);r=dict(p=P[pi],n=N_[pi],uv=np.array(uu),w=w[pi],i=np.array(idx));bpy.data.objects.remove(o);return r
def merge(L):
    r={k:np.concatenate([a[k] for a in L]) for k in('p','n','uv','w','c')};o=0;i=[]
    for a in L:i.append(a['i']+o);o+=len(a['p'])
    r['i']=np.concatenate(i);return r
def rigid(p,f,bone,c,uv=None):
    "flat list geometry -> smooth arrays bound to one bone (or weight row)"
    p=np.array(p,float);tri=[]
    for q in f:
        for k in range(1,len(q)-1):tri.append((q[0],q[k],q[k+1]))
    tri=np.array(tri);n=np.zeros_like(p);fn=np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]])
    for k in range(3):np.add.at(n,tri[:,k],fn)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;w=np.zeros((len(p),len(JO)))
    if isinstance(bone,str):w[:,JO.index(bone)]=1
    else:w[:]=bone
    return dict(p=p,n=n,uv=np.array(uv) if uv is not None else p[:,[0,2]]*4,w=w,i=tri.ravel(),c=np.tile(np.array(c,float),(len(p),1)))
def tube(pts,r,n,closed=False):
    pts=[Vector(q) for q in pts];vs=[];m=len(pts)
    for k,p in enumerate(pts):
        a=pts[(k-1)%m] if closed or k else p;b=pts[(k+1)%m] if closed or k<m-1 else p;d=(b-a).normalized();u=d.orthogonal().normalized() if k==0 else (u-d*u.dot(d)).normalized();w=d.cross(u);rr=r[k] if hasattr(r,'__len__') else r
        for i in range(n):t=2*math.pi*i/n;vs.append(p+(u*math.cos(t)+w*math.sin(t))*rr)
    f=[(k*n+i,k*n+(i+1)%n,((k+1)%m)*n+(i+1)%n,((k+1)%m)*n+i) for k in range(m if closed else m-1) for i in range(n)]
    if not closed:f+=[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]
    return vs,f
def ao(parts,rays=40,dist=.35):
    P=[];F=[];o=0
    for a in parts:P+=[tuple(x) for x in a['p']];F+=[tuple(x) for x in (a['i'].reshape(-1,3)+o).tolist()];o+=len(a['p'])
    bv=BVHTree.FromPolygons(P,F);g=np.random.default_rng(1);d=g.normal(size=(rays,3));d/=np.linalg.norm(d,axis=1)[:,None]
    for a in parts:
        A=np.zeros(len(a['p']))
        for k,(p,n) in enumerate(zip(a['p'],a['n'])):
            v=Vector(n);q=Vector(p)+v*.004;h=0;t=0
            for r in d:
                r=Vector(r);c=r.dot(v)
                if c<0:r=-r;c=-c
                t+=c;x=bv.ray_cast(q,r,dist)
                if x[0] is not None:h+=c*(1-x[3]/dist)
            A[k]=1-h/t if t>1e-6 else 1
        a['ao']=A
def build(gender):
    reset();mods=MALE if gender=='m' else FEMALE;h=Human(mods);h.curl('r',72,34);h.curl('l',40,14);h.skin();v=h.v[:NB].copy()
    nip=np.clip(np.linalg.norm(tgt('breast/nipple-size-incr'),axis=1)[:NB],0,None);nip=nip/(nip.max()+1e-9);nip=(nip>.02).astype(float)
    for _ in range(3):nip=np.maximum(nip,lap(nip)*1.4).clip(0,1)
    q=v.copy()
    for _ in range(60):q=q*(1-nip[:,None])+lap(q)*nip[:,None]
    v=q;n=nrm(v);J=lambda b,e='head':h.pos(b,e)
    S={}
    def sm(k):
        if k not in S:
            x=v.copy()
            for _ in range(k):x=lap(x)
            nn=nrm(x);d=np.maximum(0,np.einsum('ij,ij->i',v-x,nn))
            for _ in range(10):d=lap(d)
            S[k]=(x,nn,d)
        return S[k]
    def shell(mask,k,off,planes,tris,solid=.004,fn=None,smooth=0):
        x,nn,d=sm(k);p=x+nn*(d+(off if np.isscalar(off) else off))[:,None] if np.isscalar(off) else x+nn*(d+off)[:,None]
        if fn:p=fn(p,nn)
        s=mask[FB].min(1);return fin(toobj(cut(mkmesh(p,FB[s],FU[s],RW),planes),'s'),tris,solid,smooth)
    zh=J('spine_01').z;sx=J('upperarm_l').x;zn=J('neck_01').z;zs=J('upperarm_l').z;hipz=J('thigh_l').z;f=gender=='f'
    parts={}
    # skin: head dense, rest sparse; drop what clothes hide
    hd=wsum('neck_01','head')>.4;hand=wsum('hand_l','hand_r');torso=wsum('spine_01','spine_02','spine_03','pelvis')
    kneef=.60
    th=np.maximum(wsum('thigh_l'),wsum('thigh_r'));zk=J('calf_l').z;zcut=hipz+(zk-hipz)*kneef
    ay=J('spine_03').y
    def tm0(p):
        x=np.abs(p[:,0]);front=1/(1+np.exp((p[:,1]-ay)*60));a=(.60*sx+.80*np.clip(zs-.01-p[:,2],0,1)-x);s=np.clip((x-.20*sx)/(.20*sx),0,1);s=s*s*(3-2*s);zl=(zs-(.055 if gender=='m' else .030))*front+(zs+.005)*(1-front)+.24*s;return np.minimum(a,zl-p[:,2])
    armw=wsum('upperarm_l','upperarm_r','lowerarm_l','lowerarm_r')
    hide=(tm0(v)>.028)&(v[:,2]>zh-.03)&(armw<.35)&(hand<.01)|((v[:,2]<zh)&(v[:,2]>zcut+.05)&(hand<.01)&(wsum('lowerarm_l','lowerarm_r')<.01))
    bv0=BVHTree.FromPolygons([tuple(p) for p in v],[tuple(map(int,q)) for q in FB]);inn=np.zeros(NB,bool);ecz=h.v[grp('helper-l-eye')].mean(0)
    for i in np.nonzero(hd&(v[:,2]<ecz[2]-.02)&(v[:,2]>ecz[2]-.12)&(np.abs(v[:,0])<.05))[0]:
        c_=0;nv=Vector(n[i])
        for a_ in((0,0),(.5,0),(-.5,0),(0,.5),(0,-.5)):
            u_=nv.orthogonal().normalized();w_=nv.cross(u_);q=bv0.ray_cast(Vector(v[i])+nv*.0015,(nv+u_*a_[0]+w_*a_[1]).normalized(),.06);c_+=q[0] is not None
        inn[i]=c_>=5
    s1=hd[FB].max(1)&~inn[FB].all(1);s2=~hd[FB].max(1)&~hide[FB].all(1)
    A=fin(toobj(mkmesh(v,FB[s1],FU[s1],RW),'h'),3000);B_=fin(toobj(mkmesh(v,FB[s2],FU[s2],RW),'b'),2600)
    # weld normals across the seam
    kd=kdtree.KDTree(NB);[kd.insert(p,i) for i,p in enumerate(v)];kd.balance()
    for a in(A,B_):a['n']=np.array([n[kd.find(p)[1]] for p in a['p']]);a['c']=np.ones((len(a['p']),3))
    parts['skin']=merge([A,B_])
    # tank top
    def tk(p,nn):
        q=p.copy();t=np.clip((zh+.12-q[:,2])/.16,0,1);q+=nn*(.010*t+.004*np.sin(q[:,2]*70+np.arctan2(q[:,1],q[:,0])*5)*t)[:,None];return q
    ay=J('spine_03').y;X0=.60*sx
    def tmar(p):
        "positive inside the shirt"
        x=np.abs(p[:,0]);front=1/(1+np.exp((p[:,1]-ay)*60));a=(X0+.80*np.clip(zs-.01-p[:,2],0,1)-x);s=np.clip((x-.20*sx)/(.20*sx),0,1);s=s*s*(3-2*s);zl=(zs-(.055 if gender=='m' else .030))*front+(zs+.005)*(1-front)+.24*s;b=zl-p[:,2];return np.minimum(np.minimum(a,b),(p[:,2]-(zh-.035))*1.0)
    x,nn,d=sm(5);p=x+nn*(d+.0075)[:,None]
    q=p.copy()
    for _ in range(14):q=lap(q)
    kq=np.clip((zs-.07-p[:,2])/.05,0,1)*np.clip((p[:,2]-zh-.05)/.05,0,1);p=p*(1-kq[:,None])+(q+nn*.004)*kq[:,None];p=tk(p,nn);m=(torso+wsum('clavicle_l','clavicle_r','neck_01','thigh_l','thigh_r','upperarm_l','upperarm_r')>.6)&(wsum('head')<.1);s=m[FB].min(1);bm=mkmesh(p,FB[s],FU[s],RW)
    for _ in range(3):
        E_=[]
        for f_ in bm.faces:
            k=tmar(np.array([q.co[:] for q in f_.verts]))
            if k.min()<.006 and k.max()>-.006:E_+=list(f_.edges)
        bmesh.ops.subdivide_edges(bm,edges=list(set(E_)),cuts=1,use_grid_fill=True)
    vk=[q for q in bm.verts];mk=tmar(np.array([q.co[:] for q in vk]));bmesh.ops.delete(bm,geom=[q for q,k in zip(vk,mk) if k<0],context='VERTS');bm=cut(bm,[])
    for _ in range(4):
        nb={}
        for e in bm.edges:
            if e.is_boundary:a,b=e.verts;nb.setdefault(a,[]).append(b.co.copy());nb.setdefault(b,[]).append(a.co.copy())
        for q,l in nb.items():
            if len(l)==2:q.co=q.co*.4+(l[0]+l[1])*.3
    tank=fin(toobj(bm,'t'),1700,.005,0)
    parts['tank']=tank
    # shorts
    def sh(p,nn):
        q=p.copy();t=np.clip((hipz+.02-q[:,2])/(hipz-zcut),0,1);q+=nn*(.006+.024*t**.8+.004*np.sin(np.arctan2(q[:,1]-J('thigh_l').y,np.abs(q[:,0])-J('thigh_l').x)*6)*t)[:,None];l=q[:,0]>0;q[:,0]=np.where(np.abs(q[:,0])<.012,np.sign(q[:,0])*.012*(t>.2)+q[:,0]*(t<=.2),q[:,0]);return q
    shorts=shell(wsum('pelvis','thigh_l','thigh_r','spine_01','calf_l','calf_r')>.55,9,.006,[((0,0,zh+.0),(0,0,1)),((0,0,zcut),(0,0,-1))],1500,.006,sh,1)
    shorts['c']=np.tile([.42,.33,.23],(len(shorts['p']),1))
    G=[shorts]
    # rope belt
    x,nn,d=sm(9);sec=x[(np.abs(x[:,2]-zh)<.02)&(torso>.5)];rx=np.abs(sec[:,0]).max()+.026;y0,y1=sec[:,1].min()-.026,sec[:,1].max()+.026;cy=(y0+y1)/2;ry=(y1-y0)/2;wb=np.zeros(len(JO));wb[JO.index('spine_01')]=.5;wb[JO.index('pelvis')]=.5
    def rad(a,z):
        q=bv0.ray_cast(Vector((0,cy,z)),Vector((math.cos(a),math.sin(a),0)));return q[3] if q[0] is not None and q[3]<.25 else .15
    sh_=lambda z:[ (lambda rr:(rr*math.cos(a),cy+rr*math.sin(a),z))(max(rad(a,z),rad(a,z-.02))+.0165) for a in np.linspace(0,2*math.pi,25)[:-1]]
    ry=max(rad(-math.pi/2,zh-.02),rad(-math.pi/2,zh-.04))+.0165
    for dz in(-.012,-.026):G.append(rigid(*tube(sh_(zh+dz),.0075,5,True),wb,(.52,.40,.25)))
    for e in(-.03,.035):G.append(rigid(*tube([(e*.3,cy-ry-.006,zh-.022),(e*.7,cy-ry-.018,zh-.07),(e,cy-ry-.02,zh-.15)],[.008,.007,.004],5),wb,(.52,.40,.25)))
    # worn gloves
    for s in 'lr':
        E=J('lowerarm_'+s);H=J('hand_'+s);fd=(H-E).normalized();g=shell(wsum('hand_'+s,'lowerarm_'+s)>.6,1,.0032,[(H-fd*.055,-fd)],620,.004);g['c']=np.tile([.30,.20,.12],(len(g['p']),1));G.append(g)
        for q in(.045,.03):G.append(rigid(*tube([H-fd*q+Matrix.Rotation(a,3,fd)@(fd.orthogonal().normalized()*(.0325 if gender=='m' else .029)) for a in np.linspace(0,2*math.pi,15)[:-1]],.0042,4,True),'lowerarm_'+s,(.45,.36,.24)))
    # sandals
    for s in 'lr':
        ft=wsum('foot_'+s,'ball_'+s,'calf_'+s)>.5;an=J('foot_'+s);tp=J('ball_'+s,'tail');fd=tp-an;fd.z=0;L=fd.length;fd.normalize();sd=Vector((-fd.y,fd.x,0));low=v[ft&(v[:,2]<.035)];t=(low-np.array(an))@np.array(fd);u=(low-np.array(an))@np.array(sd);ts=np.linspace(t.min()-.006,t.max()+.008,15);prof=[]
        for a in ts:
            k=np.abs(t-np.clip(a,t.min()+.006,t.max()-.006))<.02;ed=min(1,(a-ts[0])/.03,(ts[-1]-a)/.03);ed=math.sqrt(max(0,1-(1-ed)**2));lo,hi=u[k].min()-.006,u[k].max()+.006;m=(lo+hi)/2;prof.append((m-(m-lo)*ed,m+(hi-m)*ed))
        ring=[(a,p[1]) for a,p in zip(ts,prof)]+[(a,p[0]) for a,p in list(zip(ts,prof))[::-1]];pt=lambda a,b,z:Vector((an.x,an.y,0))+fd*a+sd*b+Vector((0,0,z));N0=len(ring);vs=[pt(a,b,-.014) for a,b in ring]+[pt(a,b,.004) for a,b in ring]+[pt(a,b,.004) for a,b in ring];f=[(i,(i+1)%N0,N0+(i+1)%N0,N0+i) for i in range(N0)]+[tuple(range(N0))[::-1],tuple(range(2*N0,3*N0))];g=rigid(vs,f,'foot_'+s,(.26,.17,.10));bl=np.array([(Vector(p)-tp).dot(fd) for p in g['p']]);k=bl>-.055;g['w'][k]=0;g['w'][k,JO.index('ball_'+s)]=1;G.append(g)
        for c,wd,til in((L*.80,.030,.25),(L*.42,.024,.5)):
            nd=(fd*math.cos(til)+Vector((0,0,1))*math.sin(til)).normalized();q=an+fd*c;q.z=.03;g=shell(ft,3,.004,[(q+nd*wd/2,nd),(q-nd*wd/2,-nd)],110,.0035);g['c']=np.tile([.36,.23,.13],(len(g['p']),1));G.append(g)
        g=shell(ft,3,.004,[(an+Vector((0,0,.05)),(0,0,1)),(an+Vector((0,0,.028)),(0,0,-1))],110,.0035);g['c']=np.tile([.36,.23,.13],(len(g['p']),1));G.append(g)
    parts['gear']=merge(G);tank['c']=np.ones((len(tank['p']),3))
    # eyes
    ev=[];ef=[];eu=[]
    for s in 'lr':
        c=h.rest[grp(f'helper-{s}-eye')].mean(0);r=.0149*K_;o=len(ev)
        for j in range(8):
            for i in range(14):
                b=j/7*1.25;a=2*math.pi*i/14;ev.append((c[0]+r*math.sin(b)*math.cos(a),c[1]-r*math.cos(b),c[2]+r*math.sin(b)*math.sin(a)));eu.append((.5+.5*math.sin(b)*math.cos(a)/math.sin(1.25),.5-.5*math.sin(b)*math.sin(a)/math.sin(1.25)))
        ef+=[(o+j*14+i,o+(j+1)*14+i,o+(j+1)*14+(i+1)%14,o+j*14+(i+1)%14) for j in range(7) for i in range(14)]
    parts['eyes']=rigid(ev,ef,'head',(1,1,1),eu)
    # upper lashes as a thin dark strip
    lv=[];lf=[]
    for s in 'lr':
        for g_ in(1,2):
            gs=set(grp(f'helper-{s}-eyelashes-{g_}'))
            for q in F0:
                if len(q)==4 and set(q)<=gs:o=len(lv);lv+=[h.rest[a] for a in q];lf.append((o,o+1,o+2,o+3))
    lp=np.array(lv);ec={1:h.rest[grp('helper-l-eye')].mean(0),-1:h.rest[grp('helper-r-eye')].mean(0)}
    for k,p in enumerate(lp):c=ec[1 if p[0]>0 else -1];dd=np.linalg.norm(p-c);lp[k]=c+(p-c)*(min(dd,.0185*K_)/dd)
    la=rigid(lp,lf,'head',(.03,.02,.018));la['c'][:]=(.03,.02,.018)
    # hair
    r0=h.rest[:NB];ek=ec[1][2];R0=np.random.default_rng(3)
    def hline(y):return np.interp(y,[-.13,-.108,-.075,-.045,-.012,.015,.05,.09],[.068,.058,.046,.012,.004,-.03,-.05,-.055])*K_+ek
    y=r0[:,1]/K_;ear=(np.abs(r0[:,0])>.071*K_)&(y>-.05)&(y<.03)&(r0[:,2]<ek+.034);sc=(r0[:,2]>hline(y)-.001)&~ear&(r0[:,2]>ek-.07)&(wsum('head','neck_01')>.5)
    s=hd[FB].max(1);hb=BVHTree.FromPolygons([tuple(p) for p in r0],[tuple(map(int,q)) for q in FB[s]])
    def cap(off,plane=None,tris=420):
        x,nn,d=sm(2);p=x+nn*(d+off)[:,None];m=sc if plane is None else (r0[:,2]>ek-.06)&(wsum('head')>.5);q=m[FB].min(1);g=fin(toobj(cut(mkmesh(p,FB[q],FU[q],RW),plane or []),'cap'),tris,0);g['c']=np.ones((len(g['p']),3));return g
    ids=np.nonzero(sc)[0]
    def cards(style,nc):
        out=[]
        order=R0.permutation(len(ids));pk=[]
        for i in order:
            p=r0[ids[i]]
            if all(np.linalg.norm(p-r0[q])>(.0105 if style!=2 else .0115) for q in pk):pk.append(ids[i])
            if len(pk)>=nc:break
        for i in pk:
            p=r0[i].copy();nn=n[i];X,Y,Z=p[0]/K_,p[1]/K_,(p[2]-ek)/K_
            if style==1 and Y<-.070 and abs(X)<.034:continue
            top=np.clip((Z-.035)/.05,0,1);sgn=1. if X>-.018 else -1.
            if style==0:fr=np.clip((-.055-Y)/.04,0,1);Ln=.03+.045*top;d=np.array([sgn*(.62*top+.05)+R0.normal(0,.16),.55*(1-fr)-.32*fr,.1*top-.9*(1-top)]);lift=.34*top+.05;gr=3.4;kk=6;wd=.0125
            elif style==1:ft=np.clip((-.05-Y)/.03,0,1);Ln=.25+.05*R0.random();sg=1. if X>.012 else -1.;d=np.array([sg*(.42*top+1.25*ft),.42+.3*(Y>-.06),-.45-.9*(1-top)]);lift=.12*top+.03;gr=8;kk=10;wd=.016
            else:Ln=.03+.036*top;d=np.array([R0.normal(0,.5)+.2,R0.normal(-.25,.5),.4*top-.25]);lift=.62;gr=.35;kk=5;wd=.013
            Ln*=R0.uniform(.85,1.12);d/=np.linalg.norm(d);cur=nn*lift+d*(1-lift*.6);cur/=np.linalg.norm(cur);x=p+nn*.001;pts=[x.copy()];ns=[nn]
            for q in range(kk-1):
                cur=cur+d*.28*(12/kk)+np.array([0,0,-1])*gr*.11*(12/kk)*(1+q/kk);cur/=np.linalg.norm(cur);x=x+cur*Ln/(kk-1);near=hb.find_nearest(Vector(x));m_=.005+.006*min(1,q/kk*4)
                if near[0] is not None:
                    dv=Vector(x)-near[0];sd_=dv.dot(near[1])
                    if dv.length<.05 and sd_<m_:x=np.array(near[0]+near[1]*m_)
                    ns.append(np.array(near[1]) if style!=2 else nn)
                if style==1 and x[2]<ek-.09:
                    rr=math.hypot(x[0],(x[1]+.02)*.9);mn=.086+.02*max(0,ek-.12-x[2])
                    if rr<mn:x[0]*=mn/rr;x[1]=(x[1]+.02)*mn/rr-.02
                pts.append(x.copy())
            pts=np.array(pts);ns=np.array(ns);vs=[];uv=[];nm=[];u0=R0.integers(0,4)*.125+.5
            for q in range(kk):
                t=pts[min(q+1,kk-1)]-pts[max(q-1,0)];sdv=np.cross(t,ns[q]);sdv/=np.linalg.norm(sdv)+1e-9;w=wd*(1-.45*(q/(kk-1))**2)
                for a in(-1,1):vs.append(pts[q]+sdv*a*w);uv.append((u0+.0625+a*.0615,1-q/(kk-1)));nm.append(ns[q]*.8+sdv*a*.5)
            wt=np.zeros((2*kk,len(JO)));z=np.array(vs)[:,2];k3=np.clip((zs+.03-z)/.12,0,1)*(style==1);wt[:,JO.index('head')]=1-k3;wt[:,JO.index('spine_03')]=k3
            g=rigid(vs,[(2*q,2*q+1,2*q+3,2*q+2) for q in range(kk-1)],wt,(1,1,1),uv);g['n']=np.array(nm)/np.linalg.norm(nm,axis=1)[:,None];sh=R0.uniform(.85,1.1);g['c'][:]=sh*np.linspace(.62,1.05,kk).repeat(2)[:,None];out.append(g)
        cp=cap(.0035);cp['uv']=np.stack([.05+.4*((np.arctan2(cp['p'][:,1],cp['p'][:,0])/6.283*3)%1),(cp['p'][:,2]-ek)*6],1);cp['c'][:]=.55;return merge([cp]+out)
    parts['hair0']=cards(0,210);parts['hair1']=cards(1,130);parts['hair2']=cards(2,200)
    zb=ek+.045*K_;bn=cap(.0115,[((0,-.10,zb),(0,-.62,-1)),],700);kn=[]
    q0=max(bn['p'],key=lambda p:p[1]-abs(p[0])*3-(p[2]>ek+.02)*.3);q0=Vector(q0)+Vector((0,.012,.012))
    for a in(-1,1):kn.append(rigid(*tube([q0,q0+Vector((a*.018,.018,-.03)),q0+Vector((a*.03,.02,-.085))],[.012,.014,.004],6),'head',(1,1,1)))
    kn.append(rigid(*tube([q0-Vector((.014,0,0)),q0+Vector((.0,.01,0)),q0+Vector((.014,0,0))],[.008,.015,.008],7),'head',(1,1,1)));parts['bandana']=merge([bn]+kn)
    ao([parts[k] for k in('skin','tank','gear')])
    for k in parts:
        a=parts[k];a['c']=a['c']*(a['ao'][:,None]**1.15*.9+.1) if 'ao' in a else a['c']
    0
    # grip frame
    G0=sum([h.pos('index_01_r'),h.pos('pinky_01_r'),h.pos('index_03_r','tail'),h.pos('pinky_03_r','tail'),h.pos('middle_02_r','tail')],Vector())/5;up=(h.pos('index_01_r')-h.pos('pinky_01_r')).normalized();fw=(h.pos('middle_01_r')-h.pos('hand_r'));fw=(fw-up*fw.dot(up)).normalized()
    return h,parts,(G0,up,fw)
if __name__=='__main__':
    import time;t=time.time()
    for g in 'mf':
        h,p,G=build(g);print(g,time.time()-t,{k:len(a['i'])//3 for k,a in p.items()})
