import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/hero',ROOT+'/town']
import bpy,math,random
import numpy as np
from mathutils import Vector,Matrix,noise
R=random.Random(7); NP=np.random.default_rng(7)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def link(o): bpy.context.scene.collection.objects.link(o);return o
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name)
        try:s.m.use_nodes=True
        except:pass
        s.t=s.m.node_tree;s.t.nodes.clear()
        s.o=s.a('ShaderNodeOutputMaterial');s.b=s.a('ShaderNodeBsdfPrincipled');s.l(s.b.outputs[0],s.o.inputs[0])
        s.geo=s.a('ShaderNodeNewGeometry');s.tc=s.a('ShaderNodeTexCoord')
    def a(s,k,**kw):
        n=s.t.nodes.new(k)
        for a,b in kw.items():setattr(n,a,b)
        return n
    def l(s,x,y):s.t.links.new(x,y)
    def noise(s,vec,scale,detail=6,rough=.6):
        n=s.a('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough
        if vec:s.l(vec,n.inputs['Vector'])
        return n.outputs[0]
    def ramp(s,f,stops):
        r=s.a('ShaderNodeValToRGB');e=r.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for x,(p,c) in zip(e,stops):x.position=p;x.color=(*c,1) if len(c)==3 else c
        s.l(f,r.inputs[0]);return r.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        m=s.a('ShaderNodeMix',data_type='RGBA',blend_type=mode)
        for v,i in((f,0),(a,6),(b,7)):
            if hasattr(v,'node') or hasattr(v,'is_linked') and not isinstance(v,(tuple,float)):s.l(v,m.inputs[i])
            else:m.inputs[i].default_value=v if i==0 else (*v,1)
        return m.outputs[2]
    def mth(s,op,a,b=0,c=None,clamp=False):
        m=s.a('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)):
            if v is None:continue
            if isinstance(v,(int,float)):m.inputs[i].default_value=v
            else:s.l(v,m.inputs[i])
        return m.outputs[0]
    def bump(s,h,st=.4,d=.03):
        b=s.a('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=d;s.l(h,b.inputs['Height']);s.l(b.outputs[0],s.b.inputs['Normal']);return b
    def smooth(s,f,a,b):
        m=s.a('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');s.l(f,m.inputs[0]);m.inputs[1].default_value=a;m.inputs[2].default_value=b;return m.outputs[0]
    def set(s,**k):
        for a,v in k.items():s.b.inputs[a.replace('_',' ')].default_value=v
    def col(s,c):s.l(c,s.b.inputs['Base Color'])
    def attr(s,n):
        a=s.a('ShaderNodeAttribute');a.attribute_name=n;return a
    def scale(s,v,x,y,z):
        m=s.a('ShaderNodeMapping');m.inputs['Scale'].default_value=(x,y,z);s.l(v,m.inputs[0]);return m.outputs[0]
def simple(name,c1,c2,sc=6,rough=.8,bs=.3,bd=.02,metal=0,sub=0):
    n=N(name);P=n.geo.outputs['Position'];f=n.noise(P,sc);n.col(n.ramp(f,[(.3,c1),(.7,c2)]));n.bump(n.noise(P,sc*5),bs,bd);n.set(Roughness=rough,Metallic=metal)
    if sub:n.set(Subsurface_Weight=sub)
    return n.m
def mats():
    M={}
    # ground
    n=N('ground');P=n.geo.outputs['Position'];pa=n.attr('path').outputs[2]
    warp=n.a('ShaderNodeVectorMath',operation='ADD');nw=n.a('ShaderNodeTexNoise');nw.inputs['Scale'].default_value=1.3;n.l(P,nw.inputs['Vector']);sc=n.a('ShaderNodeVectorMath',operation='SCALE');n.l(nw.outputs[1],sc.inputs[0]);sc.inputs['Scale'].default_value=.45;n.l(P,warp.inputs[0]);n.l(sc.outputs[0],warp.inputs[1])
    W=n.scale(warp.outputs[0],1,1,0)
    def vor(feat):
        v=n.a('ShaderNodeTexVoronoi',feature=feat);v.inputs['Scale'].default_value=1.75;n.l(W,v.inputs['Vector']);return v
    ed=vor('DISTANCE_TO_EDGE').outputs[0];cell=vor('F1').outputs[1]
    sep=n.a('ShaderNodeSeparateColor');n.l(cell,sep.inputs[0])
    st=n.ramp(sep.outputs[0],[(0,(.17,.155,.13)),(.5,(.27,.245,.2)),(1,(.36,.335,.285))])
    fine=n.noise(P,9,8,.7);st=n.mix(.55,st,n.ramp(fine,[(.3,(.35,.33,.3)),(.7,(.95,.92,.86))]),'MULTIPLY')
    moss=n.smooth(n.noise(P,1.1),.5,.68);st=n.mix(n.mth('MULTIPLY',moss,.55),st,(.075,.1,.03))
    mask=n.smooth(ed,.025,.085)
    dirt=n.ramp(n.noise(P,5,8),[(.3,(.055,.04,.024)),(.7,(.13,.1,.06))]);gap=n.mix(n.smooth(n.noise(P,2.6),.42,.6),dirt,(.05,.085,.018))
    pathc=n.mix(mask,gap,st)
    gr=n.ramp(n.noise(P,1.7,8,.7),[(.3,(.035,.06,.012)),(.55,(.07,.11,.022)),(.75,(.12,.13,.04))])
    edge=n.smooth(n.mth('ADD',pa,n.mth('MULTIPLY',n.mth('SUBTRACT',n.noise(P,1.4),.5),1.5)),.35,.65)
    n.col(n.mix(edge,gr,pathc))
    h=n.mth('ADD',n.mth('MULTIPLY',n.mth('MULTIPLY',mask,edge),1.0),n.mth('MULTIPLY',fine,.25));n.bump(h,.9,.05);n.l(n.ramp(fine,[(.3,(.6,)*3),(.8,(.92,)*3)]),n.b.inputs['Roughness']);M['ground']=n.m
    # plaster
    n=N('plaster');P=n.geo.outputs['Position'];O=n.tc.outputs['Object'];z=n.a('ShaderNodeSeparateXYZ');n.l(O,z.inputs[0])
    c=n.ramp(n.noise(P,1.2,8,.7),[(.3,(.42,.35,.25)),(.5,(.6,.53,.41)),(.75,(.7,.64,.52))]);d=n.smooth(n.mth('ADD',z.outputs[2],n.mth('MULTIPLY',n.noise(n.scale(P,3,3,.5),1),1.8)),2.6,1.2)
    n.col(n.mix(n.mth('MULTIPLY',d,.55),c,(.2,.16,.1)));n.bump(n.noise(P,14,8,.7),.5,.02);n.set(Roughness=.92);M['plaster']=n.m
    # timber
    n=N('timber');O=n.geo.outputs['Position'];g=n.noise(n.scale(O,9,9,1.3),2.2,8,.7);n.col(n.ramp(g,[(.3,(.035,.02,.011)),(.7,(.13,.08,.045))]));n.bump(g,.7,.02);n.set(Roughness=.8);M['timber']=n.m
    n=N('plank');O=n.geo.outputs['Position'];g=n.noise(n.scale(O,7,7,1),2.4,8,.7);n.col(n.ramp(g,[(.3,(.09,.052,.026)),(.7,(.24,.15,.08))]));n.bump(g,.6,.015);n.set(Roughness=.75);M['plank']=n.m
    # stone wall
    n=N('stone');P=n.geo.outputs['Position'];S=n.scale(P,1,1,1.7)
    v=n.a('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');v.inputs['Scale'].default_value=2.3;n.l(S,v.inputs['Vector']);u=n.a('ShaderNodeTexVoronoi');u.inputs['Scale'].default_value=2.3;n.l(S,u.inputs['Vector']);sp=n.a('ShaderNodeSeparateColor');n.l(u.outputs[1],sp.inputs[0])
    m=n.smooth(v.outputs[0],.02,.09);c=n.ramp(sp.outputs[0],[(0,(.14,.13,.115)),(1,(.34,.315,.27))]);f=n.noise(P,8,8,.7);c=n.mix(.6,c,n.ramp(f,[(.3,(.4,.4,.38)),(.7,(1,1,.95))]),'MULTIPLY');c=n.mix(n.mth('MULTIPLY',n.smooth(n.noise(P,1.6),.52,.7),.6),c,(.07,.1,.03))
    n.col(n.mix(m,(.08,.07,.055),c));n.bump(n.mth('ADD',m,n.mth('MULTIPLY',f,.35)),.9,.05);n.set(Roughness=.9);M['stone']=n.m
    # roof
    n=N('roof');P=n.geo.outputs['Position'];a=n.attr('tint').outputs[2];c=n.ramp(a,[(0,(.13,.045,.025)),(.5,(.25,.085,.042)),(1,(.36,.15,.08))]);f=n.noise(P,7,8,.7);c=n.mix(.6,c,n.ramp(f,[(.3,(.4,.38,.35)),(.7,(1,.96,.9))]),'MULTIPLY');c=n.mix(n.mth('MULTIPLY',n.smooth(n.noise(P,1.0),.54,.72),.65),c,(.07,.085,.03));n.col(c);n.bump(f,.5,.02);n.set(Roughness=.85);M['roof']=n.m
    # rock / oath stone
    n=N('rock');P=n.geo.outputs['Position'];f=n.noise(P,2.4,10,.68);c=n.ramp(f,[(.3,(.075,.08,.08)),(.55,(.19,.195,.185)),(.75,(.32,.315,.29))]);nz=n.a('ShaderNodeSeparateXYZ');n.l(n.geo.outputs['Normal'],nz.inputs[0]);n.col(n.mix(n.mth('MULTIPLY',n.smooth(n.mth('ADD',nz.outputs[2],n.noise(P,3)),.75,1.15),.8),c,(.06,.09,.022)));n.bump(n.noise(P,6,10,.7),.9,.06);n.set(Roughness=.88);M['rock']=n.m
    n=N('rune');n.set(Base_Color=(.1,.5,.38,1),Emission_Color=(.12,.85,.58,1),Emission_Strength=3.2);M['rune']=n.m
    n=N('glass');n.set(Base_Color=(.03,.045,.055,1),Roughness=.12,Emission_Color=(1,.55,.2,1),Emission_Strength=.1);M['glass']=n.m
    n=N('lamp');n.set(Base_Color=(1,.7,.35,1),Emission_Color=(1,.6,.22,1),Emission_Strength=1.6);M['lamp']=n.m
    for k,cs in {'leaf':((.045,.085,.012),(.13,.19,.03)),'grass':((.04,.075,.012),(.16,.2,.045))}.items():
        n=N(k);a=n.attr('tint').outputs[2];c=n.ramp(a,[(0,cs[0]),(.8,cs[1]),(1,(.24,.22,.06))]);n.col(c);n.set(Roughness=.6);tr=n.a('ShaderNodeBsdfTranslucent');n.l(n.mix(1.0,c,(1.6,1.7,.7),'MULTIPLY'),tr.inputs[0]);ad=n.a('ShaderNodeMixShader');ad.inputs[0].default_value=.4;n.l(n.b.outputs[0],ad.inputs[1]);n.l(tr.outputs[0],ad.inputs[2]);n.l(ad.outputs[0],n.o.inputs[0]);M[k]=n.m
    M['bark']=simple('bark',(.05,.036,.024),(.17,.13,.09),5,.95,.9,.05)
    M['steel']=simple('steel',(.32,.33,.34),(.58,.59,.6),7,.34,.25,.004,.95);M['darksteel']=simple('darksteel',(.1,.11,.12),(.24,.25,.26),7,.42,.3,.004,.9)
    M['gold']=simple('gold',(.45,.26,.07),(.75,.48,.16),9,.35,.2,.003,1);M['leather']=simple('leather',(.05,.028,.015),(.13,.075,.04),9,.6,.5,.006)
    for k,a,b in(('green',(.018,.07,.045),(.04,.13,.085)),('blue',(.018,.035,.09),(.04,.08,.18)),('wine',(.09,.014,.025),(.2,.035,.05)),('cream',(.38,.33,.24),(.55,.49,.37)),('ochre',(.2,.11,.03),(.35,.2,.06))):M[k]=simple('cloth_'+k,a,b,5,.88,.35,.006)
    M['skin']=simple('skin',(.42,.23,.15),(.52,.3,.2),4,.5,.1,.002,0,.15)
    for k,a,b in(('hair',(.05,.02,.008),(.17,.075,.03)),('hairb',(.008,.007,.007),(.03,.026,.025)),('hairr',(.14,.025,.012),(.3,.07,.03))):
        n=N(k);O=n.tc.outputs['Object'];g=n.noise(n.scale(O,45,45,5),1,4);n.col(n.ramp(g,[(.3,a),(.7,b)]));n.bump(g,.9,.02);n.set(Roughness=.42);M[k]=n.m
    M['flower']=simple('flower',(.5,.05,.07),(.75,.2,.25),9,.7);M['flowery']=simple('flowery',(.7,.5,.08),(.85,.75,.5),9,.7)
    n=N('water');P=n.geo.outputs['Position'];n.set(Base_Color=(.025,.075,.085,1),Roughness=.06);n.bump(n.noise(n.scale(P,1,.35,1),1.2,5),.25,.12);M['water']=n.m
    n=N('mount');P=n.geo.outputs['Position'];z=n.a('ShaderNodeSeparateXYZ');n.l(P,z.inputs[0]);nn=n.a('ShaderNodeSeparateXYZ');n.l(n.geo.outputs['Normal'],nn.inputs[0]);f=n.noise(P,.05,10,.65)
    rk=n.ramp(f,[(.3,(.13,.15,.17)),(.7,(.27,.28,.29))]);fo=n.mix(n.smooth(z.outputs[2],46,16),rk,(.055,.095,.06));sn=n.smooth(n.mth('ADD',z.outputs[2],n.mth('MULTIPLY',f,40)),76,92);c=n.mix(sn,fo,(.8,.84,.9));hz=n.mix(.3,c,(.36,.5,.66));n.col(hz);n.bump(f,.8,3);n.set(Roughness=1);M['mount']=n.m
    return M
class B:
    "mesh accumulator"
    def __init__(s,M,keys):s.v=[];s.f=[];s.mi=[];s.t=[];s.sm=[];s.M=M;s.k=keys;s.X=Matrix()
    def add(s,vs,fs,mat,tint=None,smooth=False):
        o=len(s.v);s.v+=[tuple(s.X@Vector(p)) for p in vs];i=s.k.index(mat)
        for f in fs:s.f.append([a+o for a in f]);s.mi.append(i);s.sm.append(smooth)
        s.t+=[R.random() if tint is None else tint]*len(vs)
    def box(s,c,d,mat,rot=None,taper=1,tint=None):
        x,y,z=(a/2 for a in d);vs=[]
        for k,q in((-z,1),(z,taper)):
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):vs.append(Vector((i*x*q,j*y*q,k)))
        if rot:vs=[rot@v for v in vs]
        c=Vector(c);s.add([v+c for v in vs],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,tint)
    def beam(s,a,b,w,mat,t=None):
        a,b=Vector(a),Vector(b);d=b-a;s.box((a+b)/2,(w,t or w,d.length),mat,d.to_track_quat('Z','Y').to_matrix() if abs(d.normalized().z)<.999 else None)
    def loft(s,rings,mat,n=16,cap=True,tint=None,smooth=True):
        vs=[];fs=[]
        for r in rings:
            c,rx,ry=r[0],r[1],r[2];p=r[3] if len(r)>3 else 2.0
            for i in range(n):
                a=2*math.pi*i/n;ca,sa=math.cos(a),math.sin(a);vs.append((c[0]+rx*math.copysign(abs(ca)**(2/p),ca),c[1]+ry*math.copysign(abs(sa)**(2/p),sa),c[2]))
        for k in range(len(rings)-1):
            for i in range(n):
                j=(i+1)%n;fs.append((k*n+i,k*n+j,k*n+n+j,k*n+n+i))
        if cap:fs+=[tuple(range(n))[::-1],tuple(range((len(rings)-1)*n,len(rings)*n))]
        s.add(vs,fs,mat,tint,smooth)
    def tube(s,pts,rad,mat,n=8,tint=None):
        "tube along path with parallel frames"
        vs=[];fs=[];pts=[Vector(p) for p in pts]
        for k,p in enumerate(pts):
            d=(pts[min(k+1,len(pts)-1)]-pts[max(k-1,0)]).normalized();u=d.orthogonal().normalized() if k==0 else (u-d*u.dot(d)).normalized();w=d.cross(u)
            for i in range(n):a=2*math.pi*i/n;vs.append(p+(u*math.cos(a)+w*math.sin(a))*rad[k])
        for k in range(len(pts)-1):
            for i in range(n):j=(i+1)%n;fs.append((k*n+i,k*n+j,k*n+n+j,k*n+n+i))
        fs+=[tuple(range(n))[::-1],tuple(range((len(pts)-1)*n,len(pts)*n))];s.add(vs,fs,mat,tint,True)
    def obj(s,name,bevel=0,sub=0):
        m=bpy.data.meshes.new(name);m.from_pydata(s.v,[],s.f);m.update()
        for k in s.k:m.materials.append(s.M[k])
        m.polygons.foreach_set('material_index',s.mi);m.polygons.foreach_set('use_smooth',s.sm)
        a=m.attributes.new('tint','FLOAT','POINT');a.data.foreach_set('value',s.t)
        o=link(bpy.data.objects.new(name,m))
        if bevel:b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=2;b.limit_method='ANGLE'
        if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
        return o
def rawmesh(name,v,f,mat,tint=None,smooth=False):
    m=bpy.data.meshes.new(name);v=np.asarray(v,np.float32);f=np.asarray(f,np.int32)
    m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel());k=f.shape[1];m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32));m.update(calc_edges=True)
    if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    m.materials.append(mat)
    if tint is not None:a=m.attributes.new('tint','FLOAT','POINT');a.data.foreach_set('value',np.asarray(tint,np.float32))
    return link(bpy.data.objects.new(name,m))
