import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
import sys,os,json,struct,math;sys.path[:0]=[(ROOT+'/hero'),(ROOT+'/game')]
from lib import *;from human import *;import bmesh
from mathutils.bvhtree import BVHTree;from mathutils import kdtree
from bvh import BVH
import hair as HAIR
EYE0=.0300;NB=13380;K_=1.07;OUT=(ROOT+'/game/out/');os.makedirs(OUT,exist_ok=True)
MO=(os.environ.get('CMU_MOCAP','cmu-mocap/data').rstrip('/')+'/');MO2=(os.environ.get('CMU_MOCAP','cmu-mocap/data').rstrip('/')+'/')
# uv
_vt=[];_ft=[]
for l in open(D+'3dobjs/base.obj'):
    if l.startswith('vt '):_vt.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('f '):_ft.append([[int(y)-1 for y in x.split('/')[:2]] for x in l.split()[1:]])
# softer, younger faces for the game: larger eyes, small nose, narrow chin
MALE={**MALE,'chin/chin-width-incr':.10,'head/head-square':0.,'head/head-invertedtriangular':.45,'head/head-oval':.25,'macrodetails/caucasian-male-old':0.,'eyes/*-eye-scale-incr':.62,'eyes/*-eye-height2-incr':.02,'eyes/*-eye-corner2-up':.35,'nose/nose-scale-horiz-decr':.55,'nose/nose-volume-decr':.35,'nose/nose-point-width-decr':.45,'nose/nose-flaring-decr':.4,'nose/nose-scale-vert-decr':.2,'cheek/*-cheek-bones-incr':.12,'neck/neck-scale-horiz-incr':.18,'mouth/mouth-scale-horiz-decr':.18,'mouth/mouth-lowerlip-height-decr':.35,'mouth/mouth-angles-up':.25,'mouth/mouth-lowerlip-middle-up':.45,'mouth/mouth-upperlip-volume-incr':.2,'eyebrows/eyebrows-trans-forward':.15,'eyebrows/eyebrows-trans-down':.1,'chin/chin-triangle':.2,'head/head-fat-decr':.35}
FEMALE={**FEMALE,'breast/female-young-averagemuscle-averageweight-maxcup-maxfirmness':.88,'head/head-invertedtriangular':.45,'head/head-oval':.35,'chin/chin-width-decr':.45,'chin/chin-triangle':.25,'eyes/*-eye-scale-incr':.95,'eyes/*-eye-height2-incr':.12,'eyes/*-eye-corner2-up':.45,'nose/nose-scale-horiz-decr':.5,'nose/nose-volume-decr':.45,'nose/nose-point-width-decr':.5,'nose/nose-flaring-decr':.5,'nose/nose-scale-vert-decr':.25,'nose/nose-point-up':.2,'mouth/mouth-scale-horiz-decr':.32,'mouth/mouth-lowerlip-height-decr':.45,'mouth/mouth-angles-up':.35,'mouth/mouth-lowerlip-middle-up':.55,'mouth/mouth-upperlip-middle-down':.30,'mouth/mouth-upperlip-volume-incr':.35,'neck/neck-scale-horiz-decr':.3}
class Human(Human):
    def __init__(s,mods):
        super().__init__(mods);ek=s.rest[grp('helper-l-eye')].mean(0)[2];f='breast/female-young-averagemuscle-averageweight-maxcup-maxfirmness' in mods;L_=region('mouth/mouth-lowerlip-volume-incr');U_=region('mouth/mouth-upperlip-volume-incr');x=np.abs(s.rest[:,0]);w=np.clip(1-(x/.019)**3,0,1)
        # bring the lips together, so a calm face has a closed mouth
        for q in(s.v,s.rest):q[:,2]+=(L_*.0021-U_*.0010)*w*(1 if f else 1.1);q[:,1]-=L_*.0003*w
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
    r={k:np.concatenate([a[k] for a in L]) for k in('p','n','uv','w','c')+tuple(q for q in('_BLINK','_SMILE','_TALK') if all(q in a for a in L))};o=0;i=[]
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
nz_=lambda a:np.array(a,float)/(np.linalg.norm(a)+1e-12)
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
def belly(a,gender):
    "bare waist: only a light shadow where cloth begins, and a soft dimple at the navel"
    if gender=='m':return
    p=a['p'];k=np.clip((p[:,2]-.90)/.02,0,1)*np.clip((1.12-p[:,2])/.03,0,1)*(np.abs(p[:,0])<.19)*(a['w'][:,[JO.index(b+'_'+s) for s in 'lr' for b in('upperarm','lowerarm','hand')]].sum(1)<.05);a['ao']=a['ao']*(1-k)+np.maximum(a['ao'],.88)*k
    d=np.hypot(p[:,0]/.0050,(p[:,2]-1.040)/.0085);n_=np.exp(-d*d)*(p[:,1]<0)*k;a['ao']=a['ao']*(1-.50*n_)
def loops(bm):
    "open edges of a cloth as ordered rings of points"
    nb={}
    for e in bm.edges:
        if e.is_boundary:a,b=e.verts;nb.setdefault(a,[]).append(b);nb.setdefault(b,[]).append(a)
    out=[];seen=set()
    for v in nb:
        if v in seen:continue
        r=[v];seen.add(v)
        while True:
            q=[x for x in nb[r[-1]] if x not in seen]
            if not q:break
            r.append(q[0]);seen.add(q[0])
        if len(r)>8:out.append([x.co.copy() for x in r])
    return out
def even(P,step,closed=True):
    "the same line with points at equal distances"
    P=[Vector(p) for p in P]+([Vector(P[0])] if closed else []);d=[0.]
    for a,b in zip(P,P[1:]):d.append(d[-1]+(b-a).length)
    n=max(4,int(round(d[-1]/step)));o=[]
    for k in range(n if closed else n+1):
        t=d[-1]*k/n;i=min(max(int(np.searchsorted(d,t,'right'))-1,0),len(P)-2);o.append(P[i].lerp(P[i+1],(t-d[i])/max(1e-9,d[i+1]-d[i])))
    return o
def build(gender):
    reset();mods=MALE if gender=='m' else FEMALE;h=Human(mods);h.curl('r',72,34);h.curl('l',62,28);h.skin();v=h.v[:NB].copy()
    nip=np.clip(np.linalg.norm(tgt('breast/nipple-size-incr'),axis=1)[:NB],0,None);nip=nip/(nip.max()+1e-9);nip=(nip>.02).astype(float)
    for _ in range(3 if gender=='m' else 9):nip=np.maximum(nip,lap(nip)*1.4).clip(0,1)
    q=v.copy()
    for _ in range(60 if gender=='m' else 160):q=q*(1-nip[:,None])+lap(q)*nip[:,None]
    if gender=='f':
        # chest under cloth: average the depth over a few centimetres of space, so only the broad shape is left
        q=v.copy();n0=nrm(q);tw=wsum('spine_02','spine_03','spine_01');z0,z1=h.pos('spine_01').z,h.pos('clavicle_l').z;ar=np.zeros(NB);fa=np.linalg.norm(np.cross(q[FB[:,2]]-q[FB[:,0]],q[FB[:,3]]-q[FB[:,1]]),axis=1)*.5
        for i_ in range(4):np.add.at(ar,FB[:,i_],fa/4)
        cand=np.nonzero((tw>.35)&(n0[:,1]<.15)&(q[:,1]<h.pos('spine_03').y))[0];src=q[cand];new=q.copy()
        for i_ in cand:
            d2=((src[:,[0,2]]-q[i_][[0,2]])**2).sum(1);w_=np.exp(-d2/(2*.021**2))*ar[cand];s_=(w_*src[:,1]).sum()/w_.sum();f_=np.clip((q[i_,2]-z0-.02)/.05,0,1)*np.clip((z1-.02-q[i_,2])/.05,0,1)*np.clip((-n0[i_,1]+.15)/.35,0,1)*np.clip((tw[i_]-.35)/.3,0,1);new[i_,1]=q[i_,1]*(1-f_)+(s_-.004)*f_
        q=new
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
        s=mask[FB].min(1);bm=cut(mkmesh(p,FB[s],FU[s],RW),planes);shell.edge=loops(bm);return fin(toobj(bm,'s'),tris,solid,smooth)
    zh=J('spine_01').z;sx=J('upperarm_l').x;zn=J('neck_01').z;zs=J('upperarm_l').z;hipz=J('thigh_l').z;f=gender=='f'
    parts={}
    # skin: head dense, rest sparse; drop what clothes hide
    hd=wsum('neck_01','head')>.4;hand=wsum('hand_l','hand_r');torso=wsum('spine_01','spine_02','spine_03','pelvis')
    kneef=.60
    th=np.maximum(wsum('thigh_l'),wsum('thigh_r'));zk=J('calf_l').z;zcut=hipz+(zk-hipz)*kneef
    ay=J('spine_03').y
    def tm0(p):
        x=np.abs(p[:,0]);front=1/(1+np.exp((p[:,1]-ay)*60));a=((.60 if gender=='m' else .66)*sx+.80*np.clip(zs-.01-p[:,2],0,1)-x);s=np.clip((x-(.20 if gender=='m' else .37)*sx)/((.20 if gender=='m' else .15)*sx),0,1);s=s*s*(3-2*s);zl=(zs-(.055 if gender=='m' else .050))*front+(zs+(.005 if gender=='m' else -.035))*(1-front)+.24*s;return np.minimum(a,zl-p[:,2])
    armw=wsum('upperarm_l','upperarm_r','lowerarm_l','lowerarm_r')
    zcrop=J('spine_02').z+(J('spine_03').z-J('spine_02').z)*.62;print('crop',gender,round(zh,3),round(J('spine_02').z,3),round(J('spine_03').z,3),round(zcrop,3)) # hem of the crop top, just under the ribs
    zw=zh if gender=='m' else zh-.040 # waistband; lower for her, so the navel shows between shorts and crop top
    ws=v[(np.abs(v[:,2]-zh)<.03)&(torso>.9)][:,1];wy0,wy1=ws.min(),ws.max();wm=0. if gender=='m' else (zh+.018-zw)/(wy1-wy0);wz=lambda y:zw+wm*(np.clip(y,wy0,wy1)-wy0) # low in front, usual height at the back
    hide=(tm0(v)>.028)&(v[:,2]>(zh-.03 if gender=='m' else zcrop+.035))&(armw<.35)&(hand<.01)|((v[:,2]<wz(v[:,1]))&(v[:,2]>zcut+.05)&(hand<.01)&(wsum('lowerarm_l','lowerarm_r')<.01))
    bv0=BVHTree.FromPolygons([tuple(p) for p in v],[tuple(map(int,q)) for q in FB]);inn=np.zeros(NB,bool);ecz=h.v[grp('helper-l-eye')].mean(0)
    for i in np.nonzero(hd&(v[:,2]<ecz[2]-.02)&(v[:,2]>ecz[2]-.12)&(np.abs(v[:,0])<.05))[0]:
        c_=0;nv=Vector(n[i])
        for a_ in((0,0),(.5,0),(-.5,0),(0,.5),(0,-.5)):
            u_=nv.orthogonal().normalized();w_=nv.cross(u_);q=bv0.ray_cast(Vector(v[i])+nv*.0015,(nv+u_*a_[0]+w_*a_[1]).normalized(),.06);c_+=q[0] is not None
        inn[i]=False
    s1=hd[FB].max(1)&~inn[FB].all(1);s2=~hd[FB].min(1)&~hide[FB].all(1)
    A=fin(toobj(mkmesh(v,FB[s1],FU[s1],RW),'h'),None);mid=np.zeros(NB,bool) if gender=='m' else (v[:,2]>wz(v[:,1])-.035)&(v[:,2]<zcrop+.05)&(torso>.9)&(hand<.01);s3=s2&mid[FB].any(1);s2=s2&~mid[FB].all(1);B_=fin(toobj(mkmesh(v,FB[s2],FU[s2],RW),'b'),2600);M_=[] if gender=='m' else [fin(toobj(mkmesh(v,FB[s3],FU[s3],RW),'w'),None)]
    # weld normals across the seam
    kd=kdtree.KDTree(NB);[kd.insert(p,i) for i,p in enumerate(v)];kd.balance()
    # soft face light: normals lean towards those of a much smoother head, so nose and mouth never throw hard patches
    xs_=v.copy();
    for _ in range(26):xs_=lap(xs_)
    ns=nrm(xs_);fz=np.clip((ecz[2]+.07-v[:,2])/.03,0,1)*np.clip((v[:,2]-ecz[2]+.135)/.04,0,1)*np.clip((J('head').y-.02-v[:,1])/.03,0,1)*hd;mo_=np.exp(-((v[:,2]-ecz[2]+.068)/.016)**2-(v[:,0]/.024)**2);ks=np.maximum(.62 if gender=='f' else .50,.90*mo_)*fz;nf=n*(1-ks[:,None])+ns*ks[:,None];nf/=np.linalg.norm(nf,axis=1)[:,None]+1e-9
    ex=lambda q,a=1:conv(tgt('expression/units/caucasian/'+q))[:NB]*a
    MORPH=dict(_BLINK=ex('eye-left-closure')+ex('eye-right-closure'),_SMILE=ex('mouth-corner-puller',.55)+ex('eye-left-slit',.22)+ex('eye-right-slit',.22)+ex('eyebrows-left-up',.10)+ex('eyebrows-right-up',.10),_TALK=ex('mouth-open',.20))
    from face import Face
    fc=Face(gender)
    # close the lids fully: stretch the closing move until the ball is covered
    d_=np.abs(v[:,0]);lid=(np.linalg.norm(MORPH['_BLINK'],axis=1)>1e-5);MORPH['_BLINK'][lid]*=1.12;MORPH['_BLINK'][lid,1]-=.0012*np.clip(np.linalg.norm(MORPH['_BLINK'][lid],axis=1)/.006,0,1)
    LP,LF=fc.lashes()
    for a in M_:a['p']=a['p']+a['n']*.0009 # lies just above the coarser skin where the two overlap
    for a in(A,B_,*M_):
        ix=np.array([kd.find(p)[1] for p in a['p']]);a['n']=nf[ix];a['c']=np.ones((len(a['p']),3))
        for m_,d in MORPH.items():a[m_]=d[ix]
    up_=np.array([kd.find(tuple(p))[1] for p in LP]);la=rigid(LP,LF,'head',(.055,.04,.04),np.tile([[.40,.75]],(len(LP),1)));lift=np.array([(0,0,-.0) if k%3<2 else (0,0,-.0070 if gender=='f' else -.0045) for k in range(len(LP))]);base_=up_.copy()
    for k in range(2,len(LP),3):base_[k]=base_[k-1]
    la['n']=nf[base_];la['_dark']=1
    for m_,d in MORPH.items():la[m_]=d[base_]+(lift if m_=='_BLINK' else 0)
    parts['skin']=merge([A,B_,*M_,la]);nl_=len(LP)
    # tank top
    def tk(p,nn):
        q=p.copy();t=np.clip(((zh if gender=='m' else zcrop)+.12-q[:,2])/.16,0,1);q+=nn*((.010 if gender=='m' else .006)*t+(.004 if gender=='m' else .0015)*np.sin(q[:,2]*70+np.arctan2(q[:,1],q[:,0])*5)*t)[:,None];return q
    hem=zh-.035 if gender=='m' else zcrop;ay=J('spine_03').y;X0=(.60 if gender=='m' else .66)*sx
    def tmar(p):
        "positive inside the shirt"
        x=np.abs(p[:,0]);front=1/(1+np.exp((p[:,1]-ay)*60));a=(X0+.80*np.clip(zs-.01-p[:,2],0,1)-x);s=np.clip((x-(.20 if gender=='m' else .37)*sx)/((.20 if gender=='m' else .15)*sx),0,1);s=s*s*(3-2*s);zl=(zs-(.055 if gender=='m' else .050))*front+(zs+(.005 if gender=='m' else -.035))*(1-front)+.24*s;b=zl-p[:,2];return np.minimum(np.minimum(a,b),(p[:,2]-hem)*1.0)
    x,nn,d=sm(5);p=x+nn*(d+.0075)[:,None]
    q=p.copy()
    for _ in range(14 if gender=='m' else 8):q=lap(q)
    kq=np.clip((zs-.07-p[:,2])/.05,0,1)*np.clip((p[:,2]-(zh if gender=='m' else zcrop-.03)-.05)/.05,0,1);p=p*(1-kq[:,None])+(q+nn*(.004 if gender=='m' else .012))*kq[:,None]
    if gender=='f':  # cloth hangs smoothly over the chest and never lets skin through beside the arm
        for _ in range(4):p=p*(1-.7*kq[:,None])+lap(p)*.7*kq[:,None]
        push=np.maximum(0,.0045-np.einsum('ij,ij->i',p-v,n))
        for _ in range(6):push=np.maximum(push*.6,lap(push))
        p=p+n*push[:,None]
        for _ in range(3):p=p*(1-.6*kq[:,None])+lap(p)*.6*kq[:,None]
        # below the armpits the shirt is a smooth ring around the body: measure the body from outside, let the cloth fall from the chest, round it off
        arm_=wsum('upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r');bt=BVHTree.FromPolygons([tuple(q) for q in v],[tuple(map(int,q)) for q in FB[(arm_[FB].max(1)<.35)]]);yb=J('spine_03').y-.01;za,zb_=zcrop-.03,zs-.02;NA,NZ=144,56;Rg=np.zeros((NZ,NA));An=np.linspace(-math.pi,math.pi,NA,endpoint=False);Zg=np.linspace(za,zb_,NZ)
        for i_,z_ in enumerate(Zg):
            for j_,a_ in enumerate(An):
                d_=Vector((math.sin(a_),-math.cos(a_),0));h_=bt.ray_cast(Vector((0,yb,z_))+d_*.6,-d_,.6);Rg[i_,j_]=.6-h_[3] if h_[0] is not None else 0
        dz_=Zg[1]-Zg[0]
        for i_ in range(NZ-2,-1,-1):Rg[i_]=np.maximum(Rg[i_],Rg[i_+1]-dz_*.40)
        big=np.max([np.roll(np.roll(np.pad(Rg,((1,1),(0,0)),'edge'),o_,1),q_,0)[1:-1] for o_ in range(-3,4) for q_ in(-1,0,1)],0)
        kr=lambda s_:np.exp(-.5*(np.arange(-3*s_,3*s_+1)/s_)**2)/np.exp(-.5*(np.arange(-3*s_,3*s_+1)/s_)**2).sum()
        big=sum(np.roll(big,o_,1)*w_ for o_,w_ in zip(range(-9,10),kr(3)));pd=np.pad(big,((6,6),(0,0)),'edge');big=sum(pd[6+o_:6+o_+NZ]*w_ for o_,w_ in zip(range(-6,7),kr(2)));big=np.maximum(big,Rg)+.0065
        dx_,dy_=p[:,0],p[:,1]-yb;th_=np.arctan2(dx_,-dy_);u_=(th_+math.pi)/(2*math.pi)*NA;j0=np.floor(u_).astype(int);fu=u_-j0;w0=np.clip((p[:,2]-za)/dz_,0,NZ-1.001);i0=w0.astype(int);fw_=w0-i0;at_=lambda i,j:big[i,j%NA];rr=(at_(i0,j0)*(1-fu)+at_(i0,j0+1)*fu)*(1-fw_)+(at_(i0+1,j0)*(1-fu)+at_(i0+1,j0+1)*fu)*fw_
        ks_=np.clip((zs-.055-p[:,2])/.05,0,1);ks_=(ks_*ks_*(3-2*ks_)*(arm_<.5))[:,None];p=p*(1-ks_)+np.stack([np.sin(th_)*rr,yb-np.cos(th_)*rr,p[:,2]],1)*ks_
    p=p+0;p=tk(p,nn);m=(torso+wsum('clavicle_l','clavicle_r','neck_01','thigh_l','thigh_r','upperarm_l','upperarm_r')>.6)&(wsum('head')<.1);s=m[FB].min(1);RT=RW.copy();aw=[JO.index(b+'_'+z) for z in 'lr' for b in('upperarm','lowerarm','hand')];RT[:,JO.index('spine_03')]+=RT[:,aw].sum(1);RT[:,aw]=0;bm=mkmesh(p,FB[s],FU[s],RT)
    for _ in range(3):
        E_=[]
        for f_ in bm.faces:
            k=tmar(np.array([q.co[:] for q in f_.verts]))
            if k.min()<.006 and k.max()>-.006:E_+=list(f_.edges)
        bmesh.ops.subdivide_edges(bm,edges=list(set(E_)),cuts=1,use_grid_fill=True)
    vk=[q for q in bm.verts];mk=tmar(np.array([q.co[:] for q in vk]));bmesh.ops.delete(bm,geom=[q for q,k in zip(vk,mk) if k<0],context='VERTS');bm=cut(bm,[])
    for _ in range(12):
        nb={}
        for e in bm.edges:
            if e.is_boundary:a,b=e.verts;nb.setdefault(a,[]).append(b.co.copy());nb.setdefault(b,[]).append(a.co.copy())
        for q,l in nb.items():
            if len(l)==2:q.co=q.co*.4+(l[0]+l[1])*.3
    tedge=loops(bm);tank=fin(toobj(bm,'t'),1700,.005,0)
    tank['uv']=np.stack([tank['p'][:,0]*1.5+tank['p'][:,1]*.6,tank['p'][:,2]*1.5],1) # even weave, no pinched spots
    parts['tank']=tank
    # shorts
    def sh(p,nn):
        q=p.copy();t=np.clip((hipz+.02-q[:,2])/(hipz-zcut),0,1);q+=nn*(.006+.024*t**.8+.004*np.sin(np.arctan2(q[:,1]-J('thigh_l').y,np.abs(q[:,0])-J('thigh_l').x)*6)*t)[:,None];l=q[:,0]>0;q[:,0]=np.where(np.abs(q[:,0])<.012,np.sign(q[:,0])*.012*(t>.2)+q[:,0]*(t<=.2),q[:,0]);return q
    shorts=shell(wsum('pelvis','thigh_l','thigh_r','spine_01','calf_l','calf_r')>.55,9,.006,[((0,wy0,zw),(0,-wm,1)),((0,0,zcut),(0,0,-1))],1500,.006,sh,1)
    sedge=shell.edge;shorts['c']=np.ones((len(shorts['p']),3));G=[]
    # rope belt
    x,nn,d=sm(9);sec=x[(np.abs(x[:,2]-zw)<.02)&(torso>.5)];rx=np.abs(sec[:,0]).max()+.026;y0,y1=sec[:,1].min()-.026,sec[:,1].max()+.026;cy=(y0+y1)/2;ry=(y1-y0)/2;wb=np.zeros(len(JO));wb[JO.index('spine_01')]=.5;wb[JO.index('pelvis')]=.5
    def rad(a,z):
        q=bv0.ray_cast(Vector((0,cy,z)),Vector((math.cos(a),math.sin(a),0)));return q[3] if q[0] is not None and q[3]<.25 else .15
    def sh_(dz):
        o_=[]
        for a in np.linspace(0,2*math.pi,25)[:-1]:
            z=zw+dz;
            for _ in range(3):rr=max(rad(a,z),rad(a,z-.02))+.0165;z=float(wz(cy+rr*math.sin(a)))+dz
            o_.append((rr*math.cos(a),cy+rr*math.sin(a),z))
        return o_
    ry=max(rad(-math.pi/2,zw-.02),rad(-math.pi/2,zw-.04))+.0165
    for dz in(-.012,-.026):G.append(rigid(*tube(sh_(dz),.0075,5,True),wb,(.52,.40,.25)))
    for e in(-.03,.035):G.append(rigid(*tube([(e*.3,cy-ry-.006,zw-.022),(e*.7,cy-ry-.018,zw-.07),(e,cy-ry-.02,zw-.15)],[.008,.007,.004],5),wb,(.52,.40,.25)))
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
    tank['c']=np.ones((len(tank['p']),3))
    # light the last few centimetres above a hem like the cloth above it: no dark corners where the edge curls
    for q_,z0_,cx_ in((tank,hem,None),(shorts,zcut,J('thigh_l').x)):
        k_=np.clip((z0_+.085-q_['p'][:,2])/.045,0,1);rx_=q_['p'][:,0] if cx_ is None else q_['p'][:,0]-np.sign(q_['p'][:,0])*cx_;ry_=q_['p'][:,1]-J('spine_03').y if cx_ is None else q_['p'][:,1]-J('thigh_l').y;out_=np.stack([rx_,ry_,np.zeros(len(rx_))],1);out_/=np.linalg.norm(out_,axis=1)[:,None]+1e-9;side_k=((q_['n']*out_).sum(1)>-.25);k_=(k_*side_k)[:,None];m_n=q_['n']*(1-k_)+(out_*.8+q_['n']*np.array([.35,.35,.0]))*k_;q_['n']=m_n/(np.linalg.norm(m_n,axis=1)[:,None]+1e-9)
    # rolled hems, seams and stitches: thin raised lines that keep the edges of the clothes crisp
    def follow(P,src,r,n,col,closed=True):
        kd_=kdtree.KDTree(len(src['p']));[kd_.insert(q,i) for i,q in enumerate(src['p'])];kd_.balance();v_,f_=tube(P,r,n,closed);return rigid(v_,f_,np.array([src['w'][kd_.find(q)[1]] for q in v_]),col)
    T_=[tank];S_=[shorts]
    for e_ in tedge:
        if len(e_)>14:T_.append(follow(even(e_,.018),tank,.0034,4,(.80,.80,.80)))
    for e_ in sedge:
        if len(e_)<=14:continue
        e_=even(e_,.018);cut_=[i for i,q in enumerate(e_) if abs(q[0])<.024 and q[2]<zw-.08]
        if not cut_:S_.append(follow(e_,shorts,.0040,4,(.74,.74,.74)));continue
        e_=e_[cut_[0]:]+e_[:cut_[0]];run_=[]
        for q in e_+[Vector((0,0,0))]: # the two legs are hemmed apart, nothing may span the gap
            if abs(q[0])>=.024:run_.append(q)
            else:
                if len(run_)>3:S_.append(follow(run_,shorts,.0040,4,(.74,.74,.74),False))
                run_=[]
    bsh=BVHTree.FromPolygons([tuple(q) for q in shorts['p']],[tuple(q) for q in shorts['i'].reshape(-1,3).tolist()])
    def onto(pts,mid,off=.0012):
        o_=[]
        for q in pts:
            d_=Vector(q)-Vector(mid(q));h_=bsh.ray_cast(Vector(mid(q))+d_.normalized()*.4,-d_.normalized(),.5)
            if h_[0] is not None:o_.append(h_[0]+h_[1]*off)
        return o_
    lx=J('thigh_l').x;ly=J('thigh_l').y
    for g_ in(1,-1):
        legm=lambda q:(g_*lx*.95,ly,q[2]);bod=lambda q:(0,ly,q[2])
        side_=onto([(g_*(lx+.3),ly+.01,z) for z in np.linspace(zw-.03,zcut+.012,14)],legm)
        if len(side_)>5:S_.append(follow(even(side_,.022,False),shorts,.0022,4,(.70,.70,.70),False))
        pk=onto([(g_*(lx*.55+.30*k),ly-.30+.16*k,zw-.026-.075*k) for k in np.linspace(0,1,8)],legm)
        if len(pk)>4:S_.append(follow(even(pk,.014,False),shorts,.0026,4,(.55,.55,.55),False))
        bp=onto([(g_*(lx*.80+a_),ly+.4,hipz+.035+b_) for a_,b_ in((-.045,.03),(.045,.03),(.045,-.045),(.0,-.062),(-.045,-.045))],lambda q:(q[0],ly,q[2]))
        if len(bp)==5:S_.append(follow(even(bp,.018),shorts,.0020,4,(.66,.66,.66)))
    fly=onto([(.006,-.4,z) for z in np.linspace(zw-.04,hipz-.035,8)],lambda q:(q[0],ly,q[2]))
    if len(fly)>4:S_.append(follow(even(fly,.018,False),shorts,.0022,4,(.62,.62,.62),False))
    parts['gear']=merge(G);parts['shorts']=merge(S_);tank=parts['tank']=merge(T_)
    # eyes
    ev=[];ef=[];eu=[]
    for s in 'lr':
        he=h.rest[grp(f'helper-{s}-eye')];c=he.mean(0);r=.0149*K_*max(1,np.ptp(he[:,0])/EYE0);o=len(ev);print('eye',gender,s,round(np.ptp(he[:,0]),4))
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
    def hline(y):return np.interp(y,[-.13,-.108,-.075,-.045,-.012,.015,.05,.09],[.062,.052,.034,-.006,.002,-.03,-.05,-.055])*K_+ek
    y=r0[:,1]/K_;ear=(np.abs(r0[:,0])>.071*K_)&(y>-.05)&(y<.03)&(r0[:,2]<ek+.034);sc=(r0[:,2]>hline(y)-.001)&~ear&(r0[:,2]>ek-.07)&(wsum('head','neck_01')>.5)
    s=hd[FB].max(1);hb=BVHTree.FromPolygons([tuple(p) for p in r0],[tuple(map(int,q)) for q in FB[s]])
    def cap(off,plane=None,tris=420):
        x,nn,d=sm(2);p=x+nn*(d+off)[:,None];m=sc if plane is None else (r0[:,2]>ek-.06)&(wsum('head')>.5);q=m[FB].min(1);g=fin(toobj(cut(mkmesh(p,FB[q],FU[q],RW),plane or []),'cap'),tris,0);g['c']=np.ones((len(g['p']),3));return g
    ids=np.nonzero(sc)[0]
    torso_f=(wsum('upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r')[FB].max(1)<.5)&~hd[FB].any(1)
    xb,nb_,db=sm(30);vb=xb+nb_*db[:,None];ctx=dict(r0=r0,n=n,ids=ids,ek=ek,K=K_,hb=hb,body=BVHTree.FromPolygons([tuple(p) for p in vb],[tuple(map(int,q)) for q in FB[torso_f]]),zs=zs,nj=len(JO),iH=JO.index('head'),iS=JO.index('spine_03'),rigid=rigid)
    cp=cap(.0025);cp['uv']=np.stack([.05+.4*((np.arctan2(cp['p'][:,1],cp['p'][:,0])/6.283*3)%1),(cp['p'][:,2]-ek)*6],1);cp['c'][:]=.42
    for k,st in enumerate(HAIR.STYLES):parts['hair%d'%k]=merge([cp]+HAIR.grow(ctx,st,np.random.default_rng(11+k)))
    zb=ek+.045*K_;print('band',gender,round(float(zb),4));bn=cap(.0115,[((0,-.10,zb),(0,-.62,-1)),],700);kn=[]
    q0=max(bn['p'],key=lambda p:p[1]-abs(p[0])*3-(p[2]>ek+.02)*.3);q0=Vector(q0)+Vector((0,.012,.012))
    for a in(-1,1):kn.append(rigid(*tube([q0,q0+Vector((a*.018,.018,-.03)),q0+Vector((a*.03,.02,-.085))],[.012,.014,.004],6),'head',(1,1,1)))
    kn.append(rigid(*tube([q0-Vector((.014,0,0)),q0+Vector((.0,.01,0)),q0+Vector((.014,0,0))],[.008,.015,.008],7),'head',(1,1,1)));parts['bandana']=merge([bn]+kn)
    # leather strap that carries the weapon: right shoulder to left hip
    vp=[];ff=[];ww=[];o=0
    for k in('tank','skin','shorts'):
        q=parts[k];arm=q['w'][:,[JO.index(b+'_'+s) for s in 'lr' for b in('upperarm','lowerarm','hand')]].sum(1);t=q['i'].reshape(-1,3);t=t[(arm[t].max(1)<.45)];vp+=[tuple(x) for x in q['p']];ff+=[tuple(x) for x in (t+o).tolist()];ww.append(q['w']);o+=len(q['p'])
    ww=np.concatenate(ww);bs=BVHTree.FromPolygons(vp,ff);ks=kdtree.KDTree(len(vp));[ks.insert(p,i) for i,p in enumerate(vp)];ks.balance()
    A_=Vector((-.135*(1 if gender=='m' else .9),0,zs+.045));B_=Vector((.155*(1 if gender=='m' else .95),0,zh+.03));c0=(A_+B_)/2;c0.y=J('spine_03').y+.01;e1=(A_-B_).normalized();e2=Vector((0,1,0));en=e1.cross(e2).normalized();hl=(A_-B_).length/2;N1=60;ring=[]
    for i in range(N1):
        t=2*math.pi*i/N1;d=(e1*math.cos(t)*hl*1.15+e2*math.sin(t)*.17);r=[]
        for sd in(-1,1):
            q0=c0+en*sd*.021+d*2.2;h_=bs.ray_cast(q0,(-d).normalized(),1.2);r.append((h_[0],h_[1]) if h_[0] is not None else None)
        ring.append(r)
    ring=[r for r in ring if all(r)];vv=[];wv=[];nv=[]
    P_=np.array([[tuple(q[0]+q[1]*.0125) for q in r] for r in ring])
    for _ in range(3):P_=np.where((np.linalg.norm(P_-np.roll(P_,1,0),axis=2)<.12)[...,None],P_*.6+(np.roll(P_,1,0)+np.roll(P_,-1,0))*.2,P_)
    mc_=P_.mean(1);wd_=P_[:,1]-P_[:,0];wd_/=np.linalg.norm(wd_,axis=1)[:,None]
    for _ in range(6):wd_=wd_*.4+(np.roll(wd_,1,0)+np.roll(wd_,-1,0))*.3;wd_/=np.linalg.norm(wd_,axis=1)[:,None]
    P_=np.stack([mc_-wd_*.0205,mc_+wd_*.0205],1) # the same width all the way round
    # a thick leather belt: bevelled edges, stitches from the picture, a brass buckle with its keeper, and rivets
    m_=len(ring);NN=np.array([[tuple(q[1]) for q in r] for r in ring]).mean(1);NN/=np.linalg.norm(NN,axis=1)[:,None];along=np.concatenate([[0],np.cumsum(np.linalg.norm(np.roll(P_.mean(1),-1,0)-P_.mean(1),axis=1))]);reps=round(along[-1]/.13);uv_=[]
    for r in range(m_+1):
        g=P_[r%m_];nn_=NN[r%m_];ac=g[1]-g[0];ac_=ac/np.linalg.norm(ac);w_=ww[ks.find(Vector(g.mean(0)))[1]]
        for t_,up__,sd in((0.,-.0085,-1),(.10,.0,-.45),(.90,.0,.45),(1.,-.0085,1)):vv.append(g[0]+ac*t_+nn_*up__);wv.append(w_);nv.append(nz_(nn_+ac_*sd));uv_.append((along[r]/along[-1]*reps,t_))
    ST=dict(p=np.array(vv),n=np.array(nv),uv=np.array(uv_),w=np.array(wv),i=np.array([k for r in range(m_) for j in range(3) for k in(4*r+j,4*r+j+1,4*r+j+5,4*r+j,4*r+j+5,4*r+j+4)]),c=np.tile([.34,.20,.11],(4*(m_+1),1)))
    mid_=P_.mean(1);fr=[r for r in range(m_) if NN[r][1]<-.5];bk_=[r for r in range(m_) if NN[r][1]>.5];rb=min(fr,key=lambda r:abs(mid_[r][2]-(zs-.150)));BR=(.78,.55,.20);XS=[ST];plain=lambda q:(q.update(uv=np.tile([[.5,.5]],(len(q['p']),1))),q)[1]
    def frame(r):
        g=P_[r];o_=Vector(mid_[r]);a_=Vector(g[1]-g[0]).normalized();n_=Vector(NN[r]);t_=n_.cross(a_).normalized();return o_,a_,t_,a_.cross(t_)*(1 if a_.cross(t_).dot(n_)>0 else -1),ww[ks.find(o_)[1]]
    def bar(pts,r,col,w_,closed=True,n=5):XS.append(plain(rigid(*tube(pts,r,n,closed),w_,col)))
    o_,a_,t_,n_,w_=frame(rb);W2,H2=.031,.020;box_=[(-1,-.8),(-.8,-1),(.8,-1),(1,-.8),(1,.8),(.8,1),(-.8,1),(-1,.8)];bar([o_+a_*W2*x_+t_*H2*y_+n_*.006 for x_,y_ in box_],.0042,BR,w_)
    bar([o_+a_*W2*.95+n_*.0065,o_-a_*W2*.95+n_*.0065],.0030,BR,w_,False);bar([o_+n_*.010,o_+t_*H2*.55+n_*.011,o_+t_*H2*1.06+n_*.008],.0028,BR,w_,False)
    o2,a2,t2,n2,w2=frame((rb+3)%m_);bar([o2-a2*.025-n2*.004,o2-a2*.025+n2*.005,o2+a2*.025+n2*.005,o2+a2*.025-n2*.004],.0042,(.24,.14,.08),w2,False)
    for r in [(rb+5)%m_,(rb+7)%m_,(rb+9)%m_]+bk_[2::7]:
        o3,a3,t3,n3,w3=frame(r);XS.append(plain(rigid(*tube([o3-n3*.001,o3+n3*.0022,o3+n3*.0036],[.0050,.0046,.0016],7),w3,BR)))
    parts['strap']=merge([dict(q) for q in XS])
    ao([parts[k] for k in('skin','tank','shorts','gear')]);parts['skin']['ao'][-nl_:]=1;parts['shorts']['ao']=np.maximum(.5+.5*parts['shorts']['ao'],.82);parts['tank']['ao']=np.maximum(.5+.5*parts['tank']['ao'],.86);belly(parts['skin'],gender);fa_=parts['skin'];zz_=np.clip((ecz[2]+.05-fa_['p'][:,2])/.02,0,1)*np.clip((fa_['p'][:,2]-ecz[2]+.10)/.02,0,1)*np.clip((J('head').y-.03-fa_['p'][:,1])/.02,0,1);fa_['ao']=fa_['ao']*(1-zz_*.75)+zz_*.75*np.clip((fa_['ao']-.22)/.25,0,1);parts['strap']['ao']=np.ones(len(parts['strap']['p']))
    for k in parts:
        a=parts[k];a['c']=a['c']*(a['ao'][:,None]**1.15*.9+.1) if 'ao' in a else a['c']
    0
    # grip frames of both hands
    def gf(s):
        G0=sum([h.pos('index_01_'+s),h.pos('pinky_01_'+s),h.pos('index_03_'+s,'tail'),h.pos('pinky_03_'+s,'tail'),h.pos('middle_02_'+s,'tail')],Vector())/5;up=(h.pos('index_01_'+s)-h.pos('pinky_01_'+s)).normalized();fw=(h.pos('middle_01_'+s)-h.pos('hand_'+s));return G0,up,(fw-up*fw.dot(up)).normalized()
    h.grip_l=gf('l');return h,parts,gf('r')
if __name__=='__main__':
    import time;t=time.time()
    for g in 'mf':
        h,p,G=build(g);print(g,time.time()-t,{k:len(a['i'])//3 for k,a in p.items()})
