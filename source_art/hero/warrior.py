import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/hero',ROOT+'/town']
from lib import *
from human import *
import bmesh,re
from mathutils.bvhtree import BVHTree
from mathutils import kdtree
K_=1.07
# ---------- materials
def hmats(M,cloth=(.03,.105,.07),skin='tan',hair='chestnut',eye=(.12,.2,.13),tag=''):
    def plate(name,c1,c2,r0,r1,metal=1):
        n=N(name+tag);P=n.tc.outputs['Object'];f=n.noise(P,14,8,.65);c=n.ramp(f,[(.3,c1),(.7,c2)])
        ao=n.a('ShaderNodeAmbientOcclusion',samples=4);ao.inputs['Distance'].default_value=.035;k=n.smooth(ao.outputs[1],.25,.85);c=n.mix(k,tuple(x*.22 for x in c1),c);n.col(c)
        g=n.noise(n.scale(P,60,60,9),3,5);n.l(n.ramp(n.mth('ADD',n.mth('MULTIPLY',f,.6),n.mth('MULTIPLY',g,.4)),[(.3,(r0,)*3),(.7,(r1,)*3)]),n.b.inputs['Roughness']);n.bump(n.mth('ADD',n.mth('MULTIPLY',g,.25),n.noise(P,22,4)),.12,.004);n.set(Metallic=metal);return n.m
    M['plate']=plate('plate',(.4,.415,.43),(.62,.63,.64),.2,.42);M['dplate']=plate('dplate',(.13,.14,.155),(.24,.25,.27),.26,.46);M['brass']=plate('brass',(.5,.3,.09),(.78,.52,.2),.22,.4)
    def weave(name,c,s=420,quilt=0):
        n=N(name+tag);P=n.tc.outputs['Object'];f=n.noise(P,7,6);n.col(n.mix(n.ramp(f,[(.3,(.0,)*3),(.7,(1,)*3)]),tuple(x*.55 for x in c),c))
        w=n.a('ShaderNodeTexWave',wave_type='BANDS',bands_direction='Z');w.inputs['Scale'].default_value=s/2.6;n.l(P,w.inputs['Vector']);w2=n.a('ShaderNodeTexWave',wave_type='BANDS',bands_direction='X');w2.inputs['Scale'].default_value=s/2.6;n.l(P,w2.inputs['Vector']);h=n.mth('MULTIPLY',n.mth('ADD',w.outputs[1],w2.outputs[1]),.12)
        if quilt:
            q=n.a('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL');q.inputs['Scale'].default_value=quilt;n.l(n.scale(P,1,1,1),q.inputs['Vector']);h=n.mth('ADD',h,n.mth('POWER',q.outputs[1],.4))
        n.bump(h,.6,.006);n.set(Roughness=.88,Sheen_Weight=.25);return n.m
    M['bcloth']=weave('bcloth',(.03,.105,.07));M['cloth']=weave('cloth',cloth);M['gamb']=weave('gamb',(.042,.036,.032),300,7);M['lashm']=weave('lashm',(.012,.009,.008));M['lin']=weave('lin',(.42,.36,.26))
    n=N('leath'+tag);P=n.tc.outputs['Object'];f=n.noise(P,16,8,.7);n.col(n.ramp(f,[(.3,(.045,.024,.013)),(.7,(.13,.072,.038))]));v=n.a('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');v.inputs['Scale'].default_value=190;n.l(P,v.inputs['Vector']);n.bump(n.mth('ADD',n.smooth(v.outputs[0],0,.15),f),.25,.002);n.set(Roughness=.52);M['leath']=n.m
    T={'light':((.60,.36,.26),(.70,.45,.34)),'tan':((.44,.24,.155),(.55,.32,.215)),'brown':((.215,.105,.06),(.29,.15,.09)),'deep':((.07,.032,.02),(.11,.054,.034))}[skin]
    n=N('sk'+tag);P=n.tc.outputs['Object'];f=n.noise(P,38,6,.6);c=n.ramp(f,[(.3,T[0]),(.7,T[1])]);fl=n.attr('flush').outputs[2];red=(T[1][0]*.95,T[1][1]*.52,T[1][2]*.5);c=n.mix(n.mth('MULTIPLY',fl,.55),c,red);lp=n.attr('lip').outputs[2];c=n.mix(n.mth('MULTIPLY',lp,.75),c,(T[0][0]*.82,T[0][1]*.42,T[0][2]*.42));st=n.attr('stubble').outputs[2];c=n.mix(n.mth('MULTIPLY',st,.32,clamp=True),c,tuple(x*.35 for x in T[0]))
    n.col(c);vr=n.a('ShaderNodeTexVoronoi');vr.inputs['Scale'].default_value=900;n.l(P,vr.inputs['Vector']);n.bump(n.mth('ADD',n.mth('MULTIPLY',vr.outputs[0],.5),n.noise(P,260,4)),.16,.0012);n.set(Subsurface_Weight=.28,Subsurface_Scale=.012,Specular_IOR_Level=.42);n.b.inputs['Subsurface Radius'].default_value=(1,.32,.16);n.l(n.ramp(n.mth('SUBTRACT',f,n.mth('MULTIPLY',lp,.3)),[(.1,(.34,)*3),(.7,(.54,)*3)]),n.b.inputs['Roughness']);M['sk']=n.m
    n=N('eye'+tag);O=n.tc.outputs['Object'];g=n.a('ShaderNodeVectorMath',operation='NORMALIZE');n.l(O,g.inputs[0]);s=n.a('ShaderNodeSeparateXYZ');n.l(g.outputs[0],s.inputs[0]);r=n.mth('SQRT',n.mth('ADD',n.mth('POWER',s.outputs[0],2),n.mth('POWER',s.outputs[2],2)))
    ir=n.mix(n.noise(n.scale(O,300,20,300),2,6),tuple(x*.35 for x in eye),tuple(min(1,x*1.7) for x in eye));c=n.ramp(r,[(0,(0,0,0)),(1,(1,1,1))]);c=n.mix(n.smooth(r,.165,.185),(.004,.004,.004),ir);c=n.mix(n.smooth(r,.34,.41),c,tuple(x*.1 for x in eye));c=n.mix(n.smooth(r,.41,.45),c,n.mix(n.smooth(r,.5,.95),(.62,.585,.55),(.5,.3,.26)));n.col(c);n.set(Roughness=.25,Coat_Weight=1,Coat_Roughness=.01,Subsurface_Weight=.05);M['eye']=n.m
    H={'chestnut':(.026,.011,.006),'black':(.006,.005,.005),'silver':(.36,.36,.38),'crimson':(.085,.006,.004),'brown':(.05,.024,.012)}[hair]
    m=bpy.data.materials.new('hr'+tag)
    try:m.use_nodes=True
    except:pass
    t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfHairPrincipled');b.parametrization='COLOR';b.inputs['Color'].default_value=(*H,1);b.inputs['Roughness'].default_value=.32;b.inputs['Radial Roughness'].default_value=.4
    if 'Random Color' in b.inputs:b.inputs['Random Color'].default_value=.3
    if 'Random Roughness' in b.inputs:b.inputs['Random Roughness'].default_value=.2
    t.links.new(b.outputs[0],o.inputs[0]);M['hr']=m
    return M
# ---------- helpers
NB=13380
AD=[set() for _ in range(NB)]
for q in FB:
    for i in range(4):AD[q[i]].add(q[(i+1)%4]);AD[q[(i+1)%4]].add(q[i])
_I=np.concatenate([np.full(len(a),i) for i,a in enumerate(AD)]);_Jx=np.array([j for a in AD for j in a]);_DG=np.maximum(1,np.bincount(_I,minlength=NB))
def lap(x):
    r=np.zeros_like(x);np.add.at(r,_I,x[_Jx]);return r/(_DG[:,None] if x.ndim>1 else _DG)
def nrm(v):
    a,b,c,d=(v[FB[:,i]] for i in range(4));n=np.cross(c-a,d-b);r=np.zeros_like(v)
    for i in range(4):np.add.at(r,FB[:,i],n)
    return r/(np.linalg.norm(r,axis=1)[:,None]+1e-12)
def wsum(*bs):return W[:NB][:,[BN.index(b) for b in bs]].sum(1)
def curves(name,P,rad,mat,coll=None):
    "P: (n,k,3)"
    c=bpy.data.hair_curves.new(name);n,k,_=P.shape;c.add_curves([k]*n);c.position_data.foreach_set('vector',P.astype(np.float32).ravel())
    a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');t=np.linspace(0,1,k);r=rad*(1-.75*t**2);a.data.foreach_set('value',np.tile(r,n).astype(np.float32));c.materials.append(mat);o=bpy.data.objects.new(name,c);return link(o)
def svgpoly(d):
    out=[];cur=None;tok=re.findall(r'[MLCVHZ]|-?\d+\.?\d*',d);i=0;p=(0,0);pts=[];cmd=None
    while i<len(tok):
        if tok[i].isalpha():cmd=tok[i];i+=1
        if cmd=='Z':
            if pts:out.append(pts);pts=[]
            continue
        g=lambda k:[float(x) for x in tok[i:i+k]]
        if cmd=='M':p=tuple(g(2));i+=2;pts=[p];cmd='L'
        elif cmd=='L':p=tuple(g(2));i+=2;pts.append(p)
        elif cmd=='V':p=(p[0],g(1)[0]);i+=1;pts.append(p)
        elif cmd=='H':p=(g(1)[0],p[1]);i+=1;pts.append(p)
        elif cmd=='C':
            a=g(6);i+=6;q=p
            for t in(.34,.67,1):pts.append(tuple((1-t)**3*q[j]+3*(1-t)**2*t*a[j]+3*(1-t)*t*t*a[2+j]+t**3*a[4+j] for j in(0,1)))
            p=(a[4],a[5])
    return out
_S=re.search(r'<svg.*?</svg>',open(ROOT+'/logo/oathwyrm.svg').read(),re.S).group(0)
_paths=re.findall(r'<path d="([^"]+)"',_S)
def emblem(mat,size,matrix,ext=.0008,wrap=None,off=.002):
    "guild placeholder mark: wyrm ring and sword"
    polys=[]
    for d in(_paths[0],_paths[2],_paths[4]):polys+=svgpoly(d)
    ring=svgpoly(max(_paths[:8],key=len));polys+=ring
    hm=re.search(r'translate\((\S+) (\S+)\) rotate\((\S+)\) scale\((\S+) (\S+)\)">\s*<path d="([^"]+)"',_S);tx,ty,ro,sx,sy=(float(hm[i]) for i in range(1,6));ro=math.radians(ro)
    for q in svgpoly(hm[6]):polys.append([(tx+math.cos(ro)*x*sx-math.sin(ro)*y*sy,ty+math.sin(ro)*x*sx+math.cos(ro)*y*sy) for x,y in q])
    os_=[]
    for q in polys:
        c=bpy.data.curves.new('e','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ext;s=c.splines.new('POLY');s.points.add(len(q)-1);s.use_cyclic_u=True
        for a,(x,y) in zip(s.points,q):a.co=((x-200)/400*size,-(y-215)/400*size,0,1)
        o=link(bpy.data.objects.new('emb',c));o.matrix_world=matrix;c.materials.append(mat);os_.append(o)
    if wrap:
        dg=bpy.context.evaluated_depsgraph_get()
        for o in os_:
            m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));m.transform(matrix);x=link(bpy.data.objects.new('emb',m));bpy.data.objects.remove(o)
            bm=bmesh.new();bm.from_mesh(m);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.012],cuts=3,use_grid_fill=True);bm.to_mesh(m);s=x.modifiers.new('w','SHRINKWRAP');s.target=wrap;s.wrap_method='PROJECT';s.use_negative_direction=True;s.use_positive_direction=True;s.project_axis_flags if 0 else None;s.use_project_y=True;s.offset=off
class Knight:
    def __init__(s,M,h,X=Matrix(),beard=0,female=False):
        s.M=M;s.h=h;s.X=X;s.v=h.v[:NB].copy()
        q=s.v.copy()
        for _ in range(40):q=lap(q)
        zs=h.pos('upperarm_l').z;c=np.array([h.pos('upperarm_l').x*.52,0,zs-.13]);n0=nrm(s.v);k=np.exp(-(((np.abs(s.v[:,0])-c[0])/.055)**2+((s.v[:,2]-c[2])/.075)**2))*(n0[:,1]<-.2);s.v=s.v*(1-k[:,None])+(q+n0*.004)*k[:,None];s.n=nrm(s.v);s.cache={};s.obs0=set(bpy.data.objects)
    def smooth(s,it):
        if it not in s.cache:
            x=s.v.copy()
            for _ in range(it):x=lap(x)
            n=nrm(x);d=np.maximum(0,np.einsum('ij,ij->i',s.v-x,n))
            for _ in range(8 if it<20 else 60):d=lap(d)
            s.cache[it]=(x,n,d)
        return s.cache[it]
    def shell(s,mask,it,off,planes,mat,th=.003,trim='brass',tr=.0042,fn=None,sub=1,kd_=1,grid=None):
        if grid:p,f=grid
        else:
            x,n,d=s.smooth(it);p=x+n*(d*kd_+off)[:,None]
            if fn:p=fn(p,n)
            f=FB[mask[FB].min(1)]
        bm=bmesh.new();ids=np.unique(f);vs={i:bm.verts.new(p[i]) for i in ids}
        for q in f:bm.faces.new([vs[i] for i in q])
        for co,no in planes:
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector(co),plane_no=Vector(no).normalized(),clear_outer=True)
        # keep biggest island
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
        ks=set(best);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in ks],context='VERTS');bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0015)
        for _ in range(3):
            be=[e for e in bm.edges if e.is_boundary];nb={}
            for e in be:
                a,b=e.verts;nb.setdefault(a,[]).append(b.co.copy());nb.setdefault(b,[]).append(a.co.copy())
            for v,l in nb.items():
                if len(l)==2:v.co=v.co*.5+(l[0]+l[1])*.25
        loops=[];be={e for e in bm.edges if e.is_boundary}
        while be:
            e=be.pop();a,b=e.verts;L=[a,b]
            while 1:
                q=[x for x in L[-1].link_edges if x in be]
                if not q:break
                be.discard(q[0]);L.append(q[0].other_vert(L[-1]))
            if len(L)>7:loops.append([v.co.copy() for v in L])
        for fc in bm.faces:fc.smooth=True
        me=bpy.data.meshes.new('sh');bm.to_mesh(me);bm.free();me.materials.append(s.M[mat]);o=link(bpy.data.objects.new('sh',me))
        if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
        q=o.modifiers.new('t','SOLIDIFY');q.thickness=th;q.offset=1
        if trim:
            for L in loops:s.rope(L,tr,trim,closed=(L[0]-L[-1]).length<1e-5)
        return o
    def torso(s,off,ridge=.014):
        "clean cylindrical shell around the trunk"
        h=s.h;T=wsum('spine_01','spine_02','spine_03','clavicle_l','clavicle_r','pelvis','neck_01','upperarm_l','upperarm_r','thigh_l','thigh_r')>.5
        f=FB[T[FB].min(1)];bv=BVHTree.FromPolygons([tuple(p) for p in s.v],[tuple(map(int,q)) for q in f]);z0=h.pos('spine_01').z-.03;z1=h.pos('neck_01').z+.02;nz,nt=64,128;c0=Vector((0,h.pos('spine_01').y,z0));c1=Vector((0,h.pos('spine_03').y-.01,z1));Rr=np.zeros((nz,nt));C=[]
        for j in range(nz):
            c=c0.lerp(c1,j/(nz-1));C.append(np.array(c))
            for i in range(nt):
                a=2*math.pi*i/nt;d=Vector((math.cos(a),math.sin(a),0));q=bv.ray_cast(c,d,.5);rr=q[3] if q[0] is not None else .2;Rr[j,i]=min(rr,.205/max(.3,abs(d.x)) if abs(d.x)>.3 else rr)
        def sm(A,n):
            for _ in range(n):
                A=(A+np.roll(A,1,1)+np.roll(A,-1,1))/3;P=np.pad(A,((1,1),(0,0)),'edge');A=(P[:-2]+P[1:-1]+P[2:])/3
            return A
        S=sm(Rr,7);S=sm(np.maximum(S,Rr-.004),6)+off;th=2*np.pi*np.arange(nt)/nt;S=S+ridge*np.exp(-((th-1.5*math.pi)/.085)**2)[None]
        p=np.array([[C[j][0]+S[j,i]*math.cos(th[i]),C[j][1]+S[j,i]*math.sin(th[i]),C[j][2]] for j in range(nz) for i in range(nt)]);return p,np.array([(j*nt+i,j*nt+(i+1)%nt,(j+1)*nt+(i+1)%nt,(j+1)*nt+i) for j in range(nz-1) for i in range(nt)])
    def rope(s,L,r,mat,closed=False,flat=1):
        c=bpy.data.curves.new('r','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;c.resolution_u=3;q=L[:-1] if closed else L;sp=c.splines.new('NURBS');sp.points.add(len(q)-1);sp.order_u=4;sp.use_cyclic_u=closed;sp.use_endpoint_u=not closed
        for a,p in zip(sp.points,q):a.co=(*p,1)
        c.materials.append(s.M[mat]);return link(bpy.data.objects.new('r',c))
    def dome(s,c,R3,rx,ry,rz,ang,mat,trim='brass',tr=.0036,th=.0035,ridge=0,cut=None,nu=40,nv=12):
        "dome opening around local +Z; R3 maps local to world"
        vs=[];c=Vector(c)
        for j in range(nv+1):
            t=ang*j/nv
            for i in range(nu):
                a=2*math.pi*i/nu;k=1+ridge*math.exp(-(math.sin(a)/.16)**2)*math.sin(min(1,t/ang)*math.pi*.5) if ridge else 1
                vs.append(c+R3@Vector((rx*math.sin(t)*math.cos(a)*k,ry*math.sin(t)*math.sin(a)*k,rz*math.cos(t)*k)))
        fs=[(j*nu+i,(j+1)*nu+i,(j+1)*nu+(i+1)%nu,j*nu+(i+1)%nu) for j in range(nv) for i in range(nu)]
        o=rawmesh('dome',vs,fs,s.M[mat],smooth=True);q=o.modifiers.new('t','SOLIDIFY');q.thickness=th;q.offset=-1
        if trim:s.rope(vs[-nu:]+[vs[-nu]],tr,trim,True)
        return o
    def bone(s,b,t):return s.h.pos(b).lerp(s.h.pos(b,'tail'),t)
    def dirn(s,b):return (s.h.pos(b,'tail')-s.h.pos(b)).normalized()
    # ---- head
    def head(s,style=0,seed=5,beard=0,stub=1.0,lash=1):
        h=s.h;v=s.v;zc=h.J['neck_01','head'].z;m=(wsum('head','neck_01','spine_03')>.02)&(h.rest[:NB,2]>zc-.09);f=FB[m[FB].min(1)];ids=np.unique(f);mp=-np.ones(NB,int);mp[ids]=np.arange(len(ids))
        o=rawmesh('head',v[ids],mp[f],s.M['sk'],smooth=True);q=o.modifiers.new('s','SUBSURF');q.levels=1;q.render_levels=2
        lip=np.clip(region('mouth/mouth-lowerlip-volume-incr')+region('mouth/mouth-upperlip-volume-incr'),0,1)[:NB]**1.3
        r0=h.rest[:NB];ec=h.rest[grp('helper-l-eye')].mean(0);ek=ec[2]
        fl=np.clip(.75*(region('cheek/l-cheek-volume-incr')+region('cheek/r-cheek-volume-incr'))+.7*region('nose/nose-point-up')+.0,0,1)[:NB]
        ear=(np.abs(r0[:,0])>.074*K_)&(np.abs(r0[:,2]-ek)<.045);fl[ear]=.55
        st=1.35*np.clip((ek-.042-r0[:,2])/.012,0,1)*np.clip((r0[:,2]-(ek-.125))/.02,0,1)*np.clip((.0-r0[:,1])/.03,0,1)*(1-lip)*stub
        _hl=np.interp(r0[:,1]/K_,[-.13,-.108,-.075,-.045,-.012,.015,.05,.09],[.068,.058,.046,.012,.004,-.03,-.05,-.055])*K_+ek+.006;st=np.maximum(st,1.9*np.clip((r0[:,2]-_hl)/.012,0,1)*(~ear))
        for nm,a in(('lip',lip),('flush',fl),('stubble',st)):at=o.data.attributes.new(nm,'FLOAT','POINT');at.data.foreach_set('value',a[ids].astype(np.float32))
        s.headobj=o;HM=h.M['head'];Hr=np.array(HM)
        for sd in 'lr':
            c=h.rest[grp(f'helper-{sd}-eye')];r=.0148*K_;cc=Vector(c.mean(0));e=B(s.M,['eye']);vs=[];nu,nv=48,32
            for j in range(nv+1):
                for i in range(nu):a,b=2*math.pi*i/nu,math.pi*j/nv;vs.append((r*math.sin(b)*math.cos(a),-r*math.cos(b),r*math.sin(b)*math.sin(a)))
            e.add(vs,[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv) for i in range(nu)],'eye',smooth=True);x=e.obj('eye');x.matrix_world=HM@Matrix.Translation(cc)@Matrix.Rotation(math.radians(getattr(s,'gaze',0)),4,'Z')@Matrix.Rotation(math.radians(5),4,'X')
        # surface for rooting, in rest space
        bm=bmesh.new();vv=[bm.verts.new(r0[i]) for i in ids]
        for q in mp[f]:bm.faces.new([vv[i] for i in q])
        bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bvh=BVHTree.FromBMesh(bm)
        tri=np.array([[a.co for a in q.verts] for q in bm.faces]);tn=np.array([q.normal for q in bm.faces]);bm.free()
        s.bvh=bvh;rg=np.random.default_rng(seed)
        out=lambda P:(P.reshape(-1,3)@Hr[:3,:3].T+Hr[:3,3]).reshape(P.shape)
        # eyebrows
        bp=[]
        for sg in(1,-1):
            for _ in range(520):
                u=rg.random()**.9;x=ec[0]*(.36+1.22*u);z=ek+.0118*K_+.0085*math.sin(min(1,u*1.22)*math.pi*.5)-.0035*max(0,u-.8)/.2+rg.normal(0,1)*.0021*(1-.65*u);q=bvh.ray_cast(Vector((sg*x,-.4,z)),Vector((0,1,0)))
                if q[0] is None:continue
                d=Vector((sg*(.35+.75*u),-.12,  .62-.8*u+rg.normal(0,.12))).normalized();d=(d-q[1]*d.dot(q[1])*.85+q[1]*.12).normalized();L=.0085*rg.uniform(.7,1.2);bp.append([q[0]+d*L*t+q[1]*.0004 for t in(0,.33,.66,1)])
        curves('brow',out(np.array(bp)),.00011,s.M['hr'])
        if lash:
            lp=[]
            for sd in 'lr':
                e0=h.rest[grp(f'helper-{sd}-eye')].mean(0)
                for g,nn,k in((1,900,1),(2,900,1)):
                    gs=set(grp(f'helper-{sd}-eyelashes-{g}'));fs=[q for q in F0 if len(q)==4 and set(q)<=gs]
                    for _ in range(170):
                        q=h.rest[np.array(fs[rg.integers(len(fs))])];dd=np.linalg.norm(q-e0,axis=1);od=np.argsort(dd);a,b=q[od[0]],q[od[1]];c_,d_=q[od[2]],q[od[3]]
                        if np.linalg.norm(a-c_)>np.linalg.norm(a-d_):c_,d_=d_,c_
                        u=rg.random();r_=a+(b-a)*u;t_=c_+(d_-c_)*u;lp.append([r_+(t_-r_)*w for w in(0,.4,.75,1)])
            curves('lash',out(np.array(lp)),.00009,s.M['lashm'] if 'lashm' in s.M else s.M['hr'])
        # hair
        def hairline(y):return np.interp(y,[-.13,-.108,-.075,-.045,-.012,.015,.05,.09],[.068,.058,.046,.012,.004,-.03,-.05,-.055])*K_+ek
        ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
        def roots(n,cond):
            R=[];Nn=[]
            while len(R)<n:
                i=rg.choice(len(tri),n*3,p=ar/ar.sum());a,b=rg.random((2,n*3));k=a+b>1;a[k],b[k]=1-a[k],1-b[k];p=tri[i,0]+(tri[i,1]-tri[i,0])*a[:,None]+(tri[i,2]-tri[i,0])*b[:,None];w=cond(p);R+=list(p[w]);Nn+=list(tn[i][w])
            return np.array(R[:n]),np.array(Nn[:n])
        jit=lambda p:rg.normal(0,.0022,len(p))
        def scalp(p):
            y=p[:,1]/K_;e=(np.abs(p[:,0])>.071*K_)&(y>-.05)&(y<.03)&(p[:,2]<ek+.034);return (p[:,2]>hairline(y)+rg.exponential(.0042,len(p))-.003+.0025*np.sin(p[:,0]*170+1))&~e&(p[:,2]>ek-.07)
        def field(p,n,style,g):
            x,y,z=p[:,0]/K_,p[:,1]/K_,(p[:,2]-ek)/K_;top=np.clip((z-.035)/.05,0,1)
            if style==0: # swept back
                fr=np.clip((-.055-y)/.04,0,1);L=.019+.046*top**1.2;sd=np.where(x>-.018,1.,-1.);nzx=g.normal(0,.16,len(x));d=np.stack([sd*(.62*top+.05)+nzx,.55*(1-fr)-.32*fr,.1*top-.9*(1-top)],1);lift=.34*top+.05;gr=3.4
            elif style==1: # long
                L=.25+.05*g.random(len(x));side=np.where(x>.012,1.,-1.);ft_=np.clip((-.05-y)/.03,0,1);d=np.stack([side*(.42*top+1.25*ft_),.42+.3*(y>-.06),-.45-.9*(1-top)],1);lift=.12*top+.03;gr=8
            else: # tousled
                L=.022+.036*top;d=np.stack([g.normal(0,.5,len(x))+.2,g.normal(-.25,.5,len(x)),.4*top-.25],1);lift=.62;gr=.35
            return L*g.uniform(.82,1.12,len(x)),d,lift,gr
        def march(p,n,style,k=12):
            L,d,lift,gr=field(p,n,style,rg);d=d/np.linalg.norm(d,axis=1)[:,None];lift=np.broadcast_to(lift,(len(p),));cur=n*lift[:,None]+d*(1-lift[:,None]*.6);cur/=np.linalg.norm(cur,axis=1)[:,None];P=[p.copy()];x=p.copy();st=L/(k-1);wv=rg.normal(0,1,(len(p),3))
            for i in range(k-1):
                t=i/(k-1);cur=cur+d*.28+np.array([0,0,-1])*gr*.11*(1+t)+wv*(.05 if style!=2 else .1)*math.sin(i*1.1+1);cur/=np.linalg.norm(cur,axis=1)[:,None];x=x+cur*st[:,None]
                for j in range(len(x)):
                    q=bvh.find_nearest(Vector(x[j]));
                    if q[0] is None:continue
                    dv=Vector(x[j])-q[0];sd_=dv.dot(q[1]);mg=.004+.006*min(1,t*4)*(1 if style!=1 else 1.3)
                    if dv.length<.05 and sd_<mg:x[j]=np.array(q[0]+q[1]*mg)
                    if style==1 and x[j][2]<ek-.09:
                        rr=math.hypot(x[j][0],(x[j][1]+.02)*.9);mn=.078+.02*max(0,(ek-.12-x[j][2]))
                        if rr<mn:x[j][0]*=mn/rr;x[j][1]=(x[j][1]+.02)*mn/rr-.02
                P.append(x.copy())
            return np.stack(P,1)
        ng={0:520,1:800,2:420}[style];nc={0:44000,1:30000,2:26000}[style];gp,gn=roots(ng,scalp);G=march(gp,gn,style);kd=kdtree.KDTree(ng)
        for i,p in enumerate(gp):kd.insert(p,i)
        kd.balance();cp,cn=roots(nc,scalp);k=G.shape[1];t=np.linspace(0,1,k)[None,:,None];near=[kd.find_n(p,3) for p in cp]
        wgt=np.array([[1/(q[2]+.0015) for q in a] for a in near]);cl={0:.72,1:.6,2:.74}[style];w=wgt**(1+3*cl);w/=w.sum(1)[:,None];idx=np.array([[q[1] for q in a] for a in near]);gd=(G[idx]*w[:,:,None,None]).sum(1);rel=gd-gd[:,:1];offs=(cp-gd[:,0])[:,None,:];ln=rg.uniform(.78,1.08,(nc,1,1))
        fr=rg.normal(0,1,(nc,1,3))*.0016*np.sin(t*9+rg.uniform(0,6,(nc,1,1)))*t;C=cp[:,None,:]*0+gd[:,:1]+offs*(1-cl*t**.8)+rel*(1-t*(1-ln)*.6)+fr;curves('hair',out(C),.0001 if style!=1 else .00011,s.M['hr'])
        if beard:
            def bd(p):y=p[:,1]/K_;z=(p[:,2]-ek)/K_;ax=np.abs(p[:,0]);md=(ax<.027)&(z>-.079)&(z<-.056);return (z<np.interp(y,[-.14,-.1,-.05,-.01],[-.054,-.052,-.03,.0]))&(z>-.125)&(y<-.005)&~md&(y<-.02-.25*np.clip(-.09-z,0,1))
            p,n=roots(9000,bd);P=[p];x=p.copy();d=n*.5+np.array([0,-.2,-1.0]);d/=np.linalg.norm(d,axis=1)[:,None];L=beard*rg.uniform(.6,1.1,len(p))
            for i in range(5):d=d+rg.normal(0,.12,d.shape)+np.array([0,0,-.1]);d/=np.linalg.norm(d,axis=1)[:,None];x=x+d*(L/5)[:,None];P.append(x.copy())
            curves('beard',out(np.stack(P,1)),.0001,s.M['hr'])
    # ---- armour
    def armour(s,guild=True,bulk=1.0):
        h=s.h;M=s.M;J=lambda b,e='head':h.pos(b,e);zw=J('spine_01').z;hipz=J('thigh_l').z;zn=J('neck_01').z;sh={d:J('upperarm_'+d) for d in 'lr'}
        allb=np.ones(NB,bool);hd=wsum('head','neck_01')
        hw=wsum(*[b for b in BN if b.split('_')[0] in('hand','index','middle','ring','pinky','thumb')]);s.shell((hd<.55)&(hw<.6),3,.006,[((0,0,zn+.012),(0,0,1))],'gamb',.002,'leath',.004)
        tor=wsum('spine_01','spine_02','spine_03','clavicle_l','clavicle_r','pelvis','neck_01','upperarm_l','upperarm_r','thigh_l','thigh_r')>.6
        def ridge(a,w):
            def f(p,n):
                q=p.copy();k=(n[:,1]<-.2);q[k,1]-=a*np.exp(-(p[k,0]/w)**2);return q
            return f
        sx=abs(sh['l'].x);zt=zn-.028
        pl=[((sx*.84,0,sh['l'].z),(1,0,.16)),((-sx*.84,0,sh['r'].z),(-1,0,.16)),((0,0,zt),(0,-.42,1)),((0,0,zw-.005),(0,0,-1))]
        s.shell(None,0,0,pl,'plate',.004,'brass',.0048,sub=1,grid=s.torso(.018*bulk))
        s.shell(None,0,0,[((0,0,zw+.125),(.62,.3,1)),((0,0,zw+.125),(-.62,.3,1)),((0,0,zw-.012),(0,0,-1)),((sx*.8,0,0),(1,0,0)),((-sx*.8,0,0),(-1,0,0)),((0,-.0,0),(0,1,0))],'dplate',.003,'brass',.004,sub=1,grid=s.torso(.0245*bulk))
        # gorget
        nk=wsum('neck_01','head','spine_03','clavicle_l','clavicle_r')>.8
        s.shell(nk,10,.013,[((0,0,zn+.047),(0,-.32,1)),((0,0,zn-.03),(0,.35,-1)),((.098,0,0),(1,0,0)),((-.098,0,0),(-1,0,0))],'plate',.003,'brass',.004)
        # waist section -> faulds
        x,n,d=s.smooth(26);sec=x[(np.abs(x[:,2]-zw)<.02)&(np.abs(x[:,0])<.25)];rx=np.abs(sec[:,0]).max()+.022;y0,y1=sec[:,1].min()-.022,sec[:,1].max()+.022;cy=(y0+y1)/2;ry=(y1-y0)/2
        def band(z0,z1,k0,k1,mat,th,trim=None,a0=0,a1=360,nu=96,tr=.0036,dip=0):
            vs=[];cyc=a1-a0>=360;nn=nu if cyc else nu+1
            for j in range(5):
                t=j/4;z=z0+(z1-z0)*t;k=k0+(k1-k0)*t+.006*math.sin(t*math.pi)
                for i in range(nn):a=math.radians(a0+(a1-a0)*i/nu);dp=dip*max(0,-math.sin(a))**3;vs.append(((rx+k)*math.cos(a),cy+(ry+k)*math.sin(a),z-dp*t))
            fs=[(j*nn+i,(j+1)*nn+i,(j+1)*nn+(i+1)%nn,j*nn+(i+1)%nn) for j in range(4) for i in range(nn if cyc else nn-1)]
            o=rawmesh('band',vs,fs,M[mat],smooth=True);q=o.modifiers.new('t','SOLIDIFY');q.thickness=th;q.offset=1
            if trim:L=[Vector(p) for p in vs[-nn:]];s.rope(L+([L[0]] if cyc else []),tr,trim,cyc)
            return o
        band(zw+.032,zw-.012,-.002,.0,'leath',.005);s.rope([Vector((rx*math.cos(a)*1.02,cy+(ry+.004)*math.sin(a),zw+.03)) for a in np.linspace(0,2*math.pi,60)],.0022,'leath',True)
        for i in range(4):band(zw+.0-.036*i,zw-.046-.036*i,.0+.0075*i,.0125+.0085*i,'plate' if i%2==0 else 'dplate',.003,'brass' if i in(0,3) else None,dip=.004*i)
        b=B(M,['brass','leath','dplate']);b.loft([((0,cy-ry-.012,zw+.01),.0,.0)]*2,'brass',4) if 0 else None
        fy=cy-ry-.009
        for a,bb in(((-.034,fy,zw-.018),(-.034,fy,zw+.038)),((.034,fy,zw-.018),(.034,fy,zw+.038)),((-.034,fy,zw-.018),(.034,fy,zw-.018)),((-.034,fy,zw+.038),(.034,fy,zw+.038)),((0,fy-.003,zw-.012),(0,fy-.003,zw+.032))):b.beam(a,bb,.009,'brass',.007)
        0
        # pouch
        b=B(M,['leath','brass']);b.box((-(rx+.016),cy-.03,zw-.075),(.055,.1,.105),'leath',Matrix.Rotation(.1,3,'Y'));b.box((-(rx+.022),cy-.03,zw-.04),(.06,.106,.05),'leath',Matrix.Rotation(.1,3,'Y'));b.box((-(rx+.054),cy-.03,zw-.064),(.006,.018,.018),'brass');b.obj('pouch',.009)
        # tassets
        for sg in(1,-1):
            T=J('thigh_l' if sg>0 else 'thigh_r');D=s.dirn('thigh_l' if sg>0 else 'thigh_r')
            for k in range(3):
                vs=[];nu=22;nv=8;R0=.108+.004*(2-k)
                for j in range(nv+1):
                    t=j/nv;c=T+D*(.035+.075*k+.105*t)
                    for i in range(nu+1):
                        a=math.radians(-90+sg*(-34+112*i/nu));rr=(R0+.014*t+.007)*(1-.05*t*k);ed=.016*(1-(2*i/nu-1)**4)*(t if k==2 else 0);vs.append(Vector((c.x+rr*math.cos(a),c.y+rr*1.07*math.sin(a)+.0,c.z-ed)))
                n2=nu+1;o=rawmesh('tas',vs,[(j*n2+i,(j+1)*n2+i,(j+1)*n2+i+1,j*n2+i+1) for j in range(nv) for i in range(nu)],M['plate' if k!=1 else 'dplate'],smooth=True);q=o.modifiers.new('t','SOLIDIFY');q.thickness=.0035;q.offset=0
                if k==2:s.rope([Vector(p) for p in [vs[j*n2] for j in range(nv+1)]+vs[-n2:]+[vs[j*n2+nu] for j in range(nv,-1,-1)]],.0038,'brass')
        # waist cloth, front and back
        for sg,L in((-1,.40),(1,.46)):
            vs=[];nu,nv=44,44
            for j in range(nv+1):
                t=j/nv
                for i in range(nu+1):
                    u=2*i/nu-1;wd=.088+.022*t;fold=.011*math.sin(u*7+sg)*t**.7+.006*math.sin(u*15+2)*t;y=cy+sg*(ry+.021+.05*min(1,t*2.2)**.8+.012*t)+fold;vs.append(Vector((u*wd,y,zw-.02-L*t-(.045*(1-abs(u)) if 1 else 0)*t)))
            n2=nu+1;o=rawmesh('tab',vs,[(j*n2+i,(j+1)*n2+i,(j+1)*n2+i+1,j*n2+i+1) for j in range(nv) for i in range(nu)],M['cloth'],smooth=True);q=o.modifiers.new('t','SOLIDIFY');q.thickness=.003;q.offset=0
            s.rope([vs[j*n2] for j in range(nv+1)]+vs[-n2:]+[vs[j*n2+nu] for j in range(nv,-1,-1)],.0034,'brass')
            if sg<0 and guild:emblem(M['brass'],.15,Matrix.Translation((0,cy-ry-.14,zw-.27))@Matrix.Rotation(math.pi/2,4,'X'),.0004,o,.0042)
        # arms
        for d in 'lr':
            sg=1 if d=='l' else -1;U,Lw,H='upperarm_'+d,'lowerarm_'+d,'hand_'+d;S=J(U);E=J(Lw);Wr=J(H);ud=(E-S).normalized();fd=(Wr-E).normalized()
            wu=wsum(U,'clavicle_'+d,Lw)>.5;s.shell(wu,12,.013,[(S+ud*.12,-ud),(S+ud*.235,ud)],'plate',.003,'brass',.0032)
            wl=wsum(Lw,U,H)>.6;s.shell(wl,12,.011,[(E+fd*.055,-fd),(E+fd*.15,fd)],'plate',.003,None)
            # gauntlet cuff
            sd_=fd.orthogonal().normalized();R3=Matrix((sd_,fd.cross(sd_),fd)).transposed();L=(Wr-E).length;vs=[];nu=40;pf=[(.36,.066),(.42,.063),(.6,.054),(.82,.046),(.97,.043)]
            for t,r in pf:
                for i in range(nu):a=2*math.pi*i/nu;vs.append(E+fd*L*t+R3@Vector((r*math.cos(a),r*.94*math.sin(a),0)))
            o=rawmesh('cuff',vs,[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(4) for i in range(nu)],M['dplate'],smooth=True);q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=2;q=o.modifiers.new('t','SOLIDIFY');q.thickness=.004;q.offset=0
            s.rope(vs[:nu]+[vs[0]],.0046,'brass',True);s.rope([p*1 for p in vs[2*nu:3*nu]]+[vs[2*nu]],.003,'brass',True);s.rope(vs[4*nu:]+[vs[4*nu]],.0042,'brass',True)
            # elbow
            out=((E-(S+Wr)/2)).normalized();ax=ud.cross(fd);ax=(ax if ax.length>.05 else Vector((1,0,0))).normalized();z=out;xx=(ud+fd).normalized();xx=(xx-z*xx.dot(z)).normalized();R3=Matrix((xx,z.cross(xx),z)).transposed();s.dome(E-out*.012,R3,.068,.058,.066,1.45,'plate','brass',ridge=.12)
            # hand
            wh=wsum(*[b for b in BN if b.endswith('_'+d) and b.split('_')[0] in('hand','index','middle','ring','pinky','thumb')])>.45;s.shell(wh,1,.0028,[],'leath',.001,None)
            K1=[J(f'{f}_01_{d}') for f in('index','middle','ring','pinky')];km=sum(K1,Vector())/4;hf=(km-Wr).normalized();ku=(K1[0]-K1[3]).normalized();bn=hf.cross(ku)*(1 if d=='l' else -1);bn=bn.normalized()
            cu=J(f'middle_03_{d}','tail')-km
            if bn.dot(cu)>0:bn=-bn
            R3=Matrix((hf,bn.cross(hf),bn)).transposed();s.dome((Wr+km)/2+bn*.004,R3,.054,.047,.026,1.5,'plate','brass',.0028)
            for f,r in(('index',.0112),('middle',.0116),('ring',.011),('pinky',.0098),('thumb',.0125)):
                for k in(1,2,3):
                    if f=='thumb' and k==1:continue
                    a,c=J(f'{f}_0{k}_{d}'),J(f'{f}_0{k}_{d}','tail');dd=(c-a);o_=(-1*(a+c)/2+(a+c)/2);b=B(M,['plate','dplate']);ub=bn-dd.normalized()*bn.dot(dd.normalized());b.tube([a+dd*t for t in(.02,.12,.5,.86,.92)],[r*.96*K_,r*1.1*K_,r*1.06*K_,r*1.0*K_,r*.82*K_],'plate' if k!=2 else 'dplate',14);b.obj('fg')
            # pauldron
            base=S+Vector((sg*.004,0,.016));tilt=Vector((sg*.62,-.04,.78)).normalized()
            for k in range(5):
                ax=(tilt*(1-k*.2)+Vector((ud.x,ud.y,ud.z))*-.0+Vector((sg*1.0,-.03,-.05))*(k*.23)).normalized();fw=Vector((0,-1,0));fw=(fw-ax*fw.dot(ax)).normalized();R3=Matrix((fw,ax.cross(fw),ax)).transposed();r=.112-.0075*k
                s.dome(base+Vector((sg*.010*k,0,-.021*k)),R3,r*1.02,r*.98,r*.86,1.22-.02*k,'plate' if k%2==0 else 'dplate','brass' if k in(0,2,4) else None,.0036,ridge=.0)
            if d=='l' and guild:
                ax=Vector((.86,-.42,.35)).normalized();c=base+Vector((.0,0,.0))+ax*.108;up=Vector((0,0,1));up=(up-ax*up.dot(ax)).normalized();R4=Matrix((up.cross(ax),up,ax)).transposed();b=B(M,['cloth','brass'])
                q=[c+R4@Vector((.036*math.cos(a),.036*math.sin(a),0)) for a in np.linspace(0,2*math.pi,33)[:-1]];q2=[p+ax*.006 for p in q];b.add(q+q2,[tuple(range(32))[::-1],tuple(range(32,64))]+[(i,(i+1)%32,32+(i+1)%32,32+i) for i in range(32)],'cloth');b.obj('med');s.rope(q2+[q2[0]],.004,'brass',True);emblem(M['brass'],.062,Matrix.Translation(c+ax*.0072)@R4.to_4x4(),.0009)
        # legs
        for d in 'lr':
            T,C,F_='thigh_'+d,'calf_'+d,'foot_'+d;a,k_,an=J(T),J(C),J(F_);td=(k_-a).normalized();cd=(an-k_).normalized();sg=1 if d=='l' else -1
            s.shell(wsum(T,C,'pelvis')>.6,14,.012,[(a+td*.17,-td),(k_-td*.045,td)],'plate',.003,'brass',.0034,ridge(.004,.02) if 0 else None)
            def shin(p,n,kx=k_.x):
                q=p.copy();k=n[:,1]<-.3;ln=(k_.z-p[k,2])/(k_.z-an.z);q[k,1]-=.012*np.exp(-((p[k,0]-(k_.x+(an.x-k_.x)*ln))/.012)**2);return q
            s.shell(wsum(C,T,F_)>.6,12,.0115,[(k_+cd*.062,-cd),(an-cd*.03,cd)],'plate',.003,'brass',.0036,shin,2)
            fr=(Vector((sg*.12,-1,.0))).normalized();fr=(fr-cd*fr.dot(cd)).normalized();R3=Matrix((cd,fr.cross(cd),fr)).transposed()
            for q,(o_,rr,m_) in enumerate(((-.052,.064,'dplate'),(.056,.066,'dplate'),(0,.074,'plate'))):s.dome(k_+cd*o_+fr*-.004,R3,rr*.95,rr*.98,rr*(1.0 if q==2 else .86),1.38,m_,'brass',.0034,ridge=.1 if q==2 else 0)
            R5=Matrix((cd,fr,Vector((sg,0,0)))).transposed();s.dome(k_+Vector((sg*.05,-.006,0)),R5,.045,.05,.022,1.5,'plate','brass',.003)
            tp=J('ball_'+d,'tail');fd=tp-an;fd.z=0;Lf=fd.length;fd.normalize();sdv=Vector((-fd.y,fd.x,0));og=Vector((an.x,an.y,0))
            def sec(t,g=0):
                "t along the foot in metres from the ankle"
                w=np.interp(t,[-.075,-.055,.0,.06,.12,.17,.205,.232,.245],[.022,.04,.046,.05,.056,.052,.04,.022,.004])+g;hh=np.interp(t,[-.075,-.05,.0,.05,.1,.15,.2,.235,.247],[.07,.105,.125,.105,.08,.062,.05,.036,.0])+g;c=og+fd*t
                return [c+sdv*(w*math.copysign(abs(math.cos(a))**.8,math.cos(a)))+Vector((0,0,max(.0,hh*max(0,math.sin(a))**.85))) for a in np.linspace(-.12,math.pi+.12,25)]
            def lame(t0,t1,g0,g1,mat,trim):
                vs=[];
                for q in range(6):u=q/5;vs+=sec(t0+(t1-t0)*u,g0+(g1-g0)*u+.0025*math.sin(u*math.pi))
                o=rawmesh('sab',vs,[(q*25+i,q*25+i+1,(q+1)*25+i+1,(q+1)*25+i) for q in range(5) for i in range(24)],M[mat],smooth=True);q=o.modifiers.new('t','SOLIDIFY');q.thickness=.003;q.offset=0
                if trim:s.rope(vs[:25] if trim<0 else vs[-25:],.003,'brass')
            lame(-.075,.02,.0,.003,'plate',0)
            for q,(a_,b_) in enumerate(((.0,.05),(.036,.084),(.07,.118),(.104,.152),(.138,.186))):lame(a_,b_,.0075-.001*q,.0045-.001*q,'plate' if q%2 else 'dplate',-1 if q==0 else 0)
            lame(.172,.247,.001,.002,'plate',-1);b=B(M,['leath']);b.loft([((og+fd*.085).to_tuple(),.0,.0)]*2,'leath',4) if 0 else 0
            s.dome(an+Vector((0,.0,.012)),Matrix.Identity(3),.062,.066,.05,1.5,'dplate',None)
    # ---- weapons, origin = grip centre, +Z up
    def weapon(s,kind,MX,scale=1):
        b=B(s.M,['plate','dplate','brass','leath','cloth']);
        if kind=='longsword':
            w=.0275;v=[];zs=[(-.13,1.0),(-.2,1.0),(-.6,.88),(-.98,.72),(-1.07,.5),(-1.125,0)]
            for z,q in zs:
                for x,y in((-w,0),(-w*.72,.0032),(-w*.24,.0040),(0,.0022),(w*.24,.0040),(w*.72,.0032),(w,0),(w*.72,-.0032),(w*.24,-.0040),(0,-.0022),(-w*.24,-.0040),(-w*.72,-.0032)):v.append((x*q,y*(q if q<.6 else 1),z))
            nq=12;b.add(v,[(k*nq+i,(k+1)*nq+i,(k+1)*nq+(i+1)%nq,k*nq+(i+1)%nq) for k in range(len(zs)-1) for i in range(nq)],'plate')
            b.tube([(-.125,0,-.142),(-.1,0,-.134),(-.04,0,-.124),(.04,0,-.124),(.1,0,-.134),(.125,0,-.142)],[.0095,.0072,.0088,.0088,.0072,.0095],'brass',12);b.box((0,0,-.126),(.05,.026,.034),'brass')
            b.tube([(0,0,-.115),(0,0,-.03),(0,0,.0),(0,0,.12)],[.0135,.0155,.0165,.0125],'leath',16)
            for k in range(16):b.tube([(0,0,-.11+k*.0143),(0,0,-.106+k*.0143)],[.0172-.00022*abs(k-6)]*2,'leath',14)
            vs=[];b.loft([((0,0,.118),.013,.013),((0,0,.13),.017,.015)],'brass',18);b.X=Matrix.Translation((0,0,.152))@Matrix.Rotation(math.pi/2,4,'X');b.loft([((0,0,-.013),.018,.018),((0,0,-.0095),.0265,.0265),((0,0,.0095),.0265,.0265),((0,0,.013),.018,.018)],'brass',28);b.X=Matrix()
        else:
            b.tube([(0,0,-1.13),(0,0,-.6),(0,0,0),(0,0,.42)],[.0165,.0165,.0165,.0165],'leath',16)
            for z in(-1.12,-.42,.24):b.tube([(0,0,z-.03),(0,0,z+.03)],[.0215,.0215],'brass',18);b.tube([(0,0,z-.034),(0,0,z-.028)],[.024,.024],'brass',18);b.tube([(0,0,z+.028),(0,0,z+.034)],[.024,.024],'brass',18)
            b.loft([((0,0,-1.2),.002,.002),((0,0,-1.145),.014,.014)],'dplate',14)
            for k in range(22):b.tube([(0,0,-.36+k*.0265),(0,0,-.352+k*.0265)],[.0185]*2,'leath',14)
            if kind=='axe':
                for sg,sz in((1,1.0),(-1,.62)):
                    top=[];n_=18
                    for i in range(n_+1):
                        u=2*i/n_-1;xe=(.205-.055*u*u+.02*abs(u)**3)*sz;ze=.36+(.19*u)*sz;xi=(.028+.075*abs(u)**2.2)*sz if abs(u)>.25 else .024;zi=.36+(.055*u if abs(u)<.6 else .055*u+.10*(abs(u)-.6)/.4*math.copysign(1,u))*sz;top.append(((xi,zi),(xe*.86,.36+(ze-.36)*.93),(xe,ze)))
                    v=[];
                    for a,c,e in top:
                        for (x,z),y in((a,.0125),(c,.006),(e,.0),(c,-.006),(a,-.0125)):v.append((sg*x,y,z))
                    fs=[]
                    for i in range(n_):
                        for q in range(4):fs.append((i*5+q,i*5+q+1,(i+1)*5+q+1,(i+1)*5+q))
                    b.add(v,fs,'plate')
                b.box((0,0,.36),(.062,.044,.15),'dplate');b.box((0,0,.285),(.056,.05,.018),'brass');b.box((0,0,.435),(.056,.05,.018),'brass');b.loft([((0,0,.44),.02,.02),((0,0,.47),.014,.014),((0,0,.56),.001,.001)],'plate',12)
            else:
                b.box((0,0,.36),(.25,.112,.125),'dplate')
                for sg in(1,-1):b.box((sg*.138,0,.36),(.045,.142,.155),'plate');b.box((sg*.168,0,.36),(.02,.12,.133),'plate',Matrix.Rotation(0,3,'Y'));b.box((sg*.108,0,.36),(.014,.126,.139),'brass')
                b.box((0,0,.36),(.07,.13,.145),'brass');b.loft([((0,0,.43),.022,.022),((0,0,.46),.016,.016),((0,0,.51),.002,.002)],'plate',12)
        o=b.obj('weapon',.0016 if kind=='longsword' else .003);o.matrix_world=MX
        if kind=='hammer':
            for sy in(1,-1):emblem(s.M['dplate'],.085,MX@Matrix.Translation((0,sy*.066,.36))@Matrix.Rotation(sy*-1*-math.pi/2,4,'X')@(Matrix.Rotation(math.pi,4,'Z') if sy>0 else Matrix()),.001)
        return o
    def place(s):
        for o in bpy.data.objects:
            if o not in s.obs0:o.matrix_world=s.X@o.matrix_world
def grip(h,sd):
    p=[h.pos('index_01_'+sd),h.pos('pinky_01_'+sd),h.pos('index_03_'+sd,'tail'),h.pos('pinky_03_'+sd,'tail'),h.pos('middle_02_'+sd,'tail')];return sum(p,Vector())/5
def stand(mods,gripz=1.16,k=1):
    h=Human(mods);h.rot('spine_02',(0,0,1),-5);h.rot('head',(0,0,1),7);h.rot('thigh_l',(0,0,1),6);h.rot('thigh_r',(0,0,1),-8);h.rot('thigh_l',(0,1,0),-2.0);h.rot('thigh_r',(0,1,0),2.0)
    h.arm('r',(-.335*k,-.285,gripz),(-.75,.75,-.55));h.hand('r',(.42,-1,-.02),(0,.03,1));h.curl('r',74,34)
    a=h.pos('upperarm_l');h.arm('l',(a.x+.115*k,a.y-.07,a.z-.55*k),(.35,1,0));h.hand('l',(-.02,-.16,-1),(-.1,-1,.1));h.curl('l',24,8);h.skin();return h
def light(p,t,e,size,col=(1,1,1)):
    L=bpy.data.lights.new('a','AREA');L.energy=e;L.size=size;L.color=col;o=link(bpy.data.objects.new('a',L));o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
FS=0
def cam(l,t,f,rx,ry,out,spp,sx=0,sy=0):
    sc=bpy.context.scene;c=bpy.data.cameras.new('c');c.lens=f;c.shift_x=sx;c.shift_y=sy;co=link(bpy.data.objects.new('c',c));co.location=l;co.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler();sc.camera=co;sc.render.engine='CYCLES';y=sc.cycles;y.samples=spp;y.use_denoising=True;y.use_adaptive_sampling=True;y.adaptive_threshold=.02;y.max_bounces=7;y.transparent_max_bounces=8;y.caustics_reflective=False;y.caustics_refractive=False;sc.render.resolution_x,sc.render.resolution_y=rx,ry;sc.view_settings.view_transform='AgX'
    try:sc.view_settings.look='AgX - Medium High Contrast'
    except:pass
    c.dof.use_dof=FS>0;c.dof.focus_distance=(Vector((0,-.08,1.4))-Vector(l)).length;c.dof.aperture_fstop=max(FS,.1);sc.render.filepath=out;bpy.ops.render.render(write_still=True)
