import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
"""The far view: mountains with ridges and snow, pine woods and clouds. python3 horizon.py [width]  -> out/horizon.jpg, out/clouds.jpg, out/trees.png"""
import sys;sys.path[:0]=[(ROOT+'/hero'),(ROOT+'/game')]
from zone import *
from scipy.ndimage import gaussian_filter as gf
import cv2
WID=int(sys.argv[1]) if len(sys.argv)>1 else 8192;LAT0,LAT1=-4,24
# ---------- noise with slopes, so ridges look worn by water
P_=np.random.default_rng(7).permutation(256);P_=np.concatenate([P_,P_]);A_=np.random.default_rng(8).uniform(0,2*np.pi,256);GX,GY=np.cos(A_),np.sin(A_)
def gn(x,y):
    i,j=np.floor(x).astype(int),np.floor(y).astype(int);u,v=x-i,y-j;i&=255;j&=255;h=lambda a,b:P_[P_[(i+a)&255]+((j+b)&255)]
    f=lambda t:t*t*t*(t*(t*6-15)+10);d=lambda t:30*t*t*(t*(t-2)+1);g=lambda a,b:(GX[h(a,b)],GY[h(a,b)])
    ga,gb,gc,gd=g(0,0),g(1,0),g(0,1),g(1,1);va=ga[0]*u+ga[1]*v;vb=gb[0]*(u-1)+gb[1]*v;vc=gc[0]*u+gc[1]*(v-1);vd=gd[0]*(u-1)+gd[1]*(v-1);U,V,dU,dV=f(u),f(v),d(u),d(v);k=va-vb-vc+vd
    return va+U*(vb-va)+V*(vc-va)+U*V*k,ga[0]+U*(gb[0]-ga[0])+V*(gc[0]-ga[0])+U*V*(ga[0]-gb[0]-gc[0]+gd[0])+dU*(V*k+vb-va),ga[1]+U*(gb[1]-ga[1])+V*(gc[1]-ga[1])+U*V*(ga[1]-gb[1]-gc[1]+gd[1])+dV*(U*k+vc-va)
def ridged(x,y,oc=9):
    s=0;am=1.;dx=dy=0;c,sn=.8,.6
    for o in range(oc):
        n,gx,gy=gn(x,y);r=1-np.abs(n)*2.;sg=-np.sign(n)*2.;dx=dx+gx*sg*.42;dy=dy+gy*sg*.42;s=s+am*r*np.maximum(r,0)/(1+.24*(dx*dx+dy*dy));am*=.47;x,y=(c*x-sn*y)*2.03+7.1,(sn*x+c*y)*2.03+3.7
    return s
def fbm(x,y,oc=5):
    s=0;a=.5
    for o in range(oc):s=s+a*gn(x+o*17,y-o*9)[0];a*=.5;x,y=x*2.02,y*2.02
    return s
def grid(name,v,mat,nr,na):
    me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel());i=np.arange(nr-1)[:,None]*na+np.arange(na)[None];j=np.arange(nr-1)[:,None]*na+(np.arange(na)[None]+1)%na;q=np.stack([i,i+na,j+na,j],-1).reshape(-1,4)
    me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel().astype(np.int32));me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(q),bool));me.materials.append(mat);return link(bpy.data.objects.new(name,me))
def sm(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def polar(r0,r1,nr,na):r=r0*(r1/r0)**(np.arange(nr)/(nr-1));a=2*np.pi*np.arange(na)/na;R,A=np.meshgrid(r,a,indexing='ij');return R,A,R*np.cos(A),R*np.sin(A)
HAZE=(.40,.55,.72)
def hazed(n,c,f0,f1,k,emit=HAZE):
    "diffuse colour that dissolves into blue air with distance"
    d=n.a('ShaderNodeVectorMath',operation='LENGTH');n.l(n.geo.outputs['Position'],d.inputs[0]);n.col(c);n.set(Roughness=1,Specular_IOR_Level=0);e=n.a('ShaderNodeEmission');e.inputs[0].default_value=(*emit,1);e.inputs[1].default_value=1.35;m=n.a('ShaderNodeMixShader');n.l(n.mth('MULTIPLY',n.smooth(d.outputs[1],f0,f1),k),m.inputs[0]);n.l(n.b.outputs[0],m.inputs[1]);n.l(e.outputs[0],m.inputs[2]);n.l(m.outputs[0],n.o.inputs[0])
def sunlight():
    sc=bpy.context.scene;L=bpy.data.lights.new('sun','SUN');L.energy=5.6;L.angle=.012;L.color=(1,.84,.64);o=link(bpy.data.objects.new('sun',L));o.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler();w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.36,.52,.82,1);b.inputs[1].default_value=1.05
    sc.render.engine='CYCLES';y=sc.cycles;y.use_denoising=True;y.max_bounces=2;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.72;return sc
def pine(R,k=0,rings=9,n=11):
    "one pine: drooping ragged skirts"
    v=[];f=[];t=[]
    for q in range(rings):
        u=q/(rings-1);z0=.10+.84*u**.92;r0=.235*(1-u)**.82+.012;z1=z0+.17*(1-.45*u);o=len(v);ph=R.random()*6
        for b in range(n*2):
            a=ph+math.pi*b/n;j=R.uniform(.78,1.14)*(1 if b%2 else .62);v.append((math.cos(a)*r0*j,math.sin(a)*r0*j,z0-.035*(1 if b%2 else -.4)));t.append(.25+.5*u+R.uniform(-.1,.1)+(.18 if b%2 else 0))
        v.append((0,0,z1));t.append(.05+.4*u);f+=[(o+b,o+(b+1)%(2*n),o+2*n) for b in range(2*n)]
    o=len(v)
    for z,r in((-.02,.018),(.14,.013)):
        for b in range(5):a=b*2*math.pi/5;v.append((math.cos(a)*r,math.sin(a)*r,z));t.append(-1)
    f+=[(o+b,o+(b+1)%5,o+5+(b+1)%5,o+5+b) for b in range(5)];return v,f,t
def oak(R,leaf=70,size=.030):
    "round crown made of leaf tufts on many small balls"
    v=[];f=[];t=[];B=[]
    for k in range(46):
        a=R.uniform(0,6.28);h=R.uniform(.30,.90);w=.31*math.sin(min(1,(h-.18)/.76)*math.pi)**.55;q=R.uniform(.25,1);B.append(((math.cos(a)*w*q,math.sin(a)*w*q,h),R.uniform(.07,.125)))
    for c,r in B:
        for _ in range(leaf):
            n=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(.25,1))).normalized();p=Vector(c)+n*r*R.uniform(.72,1.12);d=(n+Vector((R.gauss(0,.5),R.gauss(0,.5),R.gauss(0,.4)))).normalized();u=d.orthogonal().normalized();u=Matrix.Rotation(R.random()*6.28,3,d)@u;w=d.cross(u);s=size*R.uniform(.7,1.3);o=len(v);v+=[tuple(p-u*s-w*s*.6),tuple(p+u*s-w*s*.6),tuple(p+w*s*1.2)];t+=[max(0,min(1,.18+.75*(p.z-.28)+R.uniform(-.13,.13)+.22*n.z))]*3;f.append((o,o+1,o+2))
    o=len(v)
    for z,r in((-.02,.032),(.22,.020),(.55,.010)):
        for b in range(6):a=b*2*math.pi/6;v.append((math.cos(a)*r,math.sin(a)*r,z));t.append(-1)
    f+=[(o+q*6+b,o+q*6+(b+1)%6,o+q*6+6+(b+1)%6,o+q*6+6+b) for q in range(2) for b in range(6)];return v,f,t
tri=lambda F:[(q[0],q[k],q[k+1]) for q in F for k in range(1,len(q)-1)]
def treemat(name,lo,hi,haze=None):
    n=N(name);a=n.attr('tint').outputs[2];c=n.mix(n.mth('LESS_THAN',a,-.5),n.ramp(a,[(0,lo),(1,hi)]),(.10,.065,.04));n.bump(n.noise(n.geo.outputs['Position'],1.2 if haze else 26,6,.8),1,.5 if haze else .03)
    if haze:hazed(n,c,*haze)
    else:n.col(c);n.set(Roughness=1,Specular_IOR_Level=0)
    return n.m
def far_view():
    reset();R,A,x,y=polar(230,1150,300,2600);e=sm(R,240,470);side=.60+.55*fbm(np.cos(A)*1.5+3,np.sin(A)*1.5+1,3)+.10;h=ridged(x*.0030+5,y*.0030+2,7);big=ridged(x*.00115+1,y*.00115+9,3);h=gf(h,(1.0,1.4),mode=('nearest','wrap'));z=-10+e*(h*.50+big*.75-.42)*330*np.clip(side,.35,1.3)*(1+.55*sm(R,420,900));z=np.maximum(z,-10)
    v=np.stack([x,y,z],-1).reshape(-1,3);n=N('rock');Po=n.geo.outputs['Position'];sep=n.a('ShaderNodeSeparateXYZ');n.l(n.geo.outputs['Normal'],sep.inputs[0]);nz_=sep.outputs[2];sp=n.a('ShaderNodeSeparateXYZ');n.l(Po,sp.inputs[0]);hz=sp.outputs[2]
    rk=n.ramp(n.noise(Po,.045,10,.72),[(.32,(.085,.088,.10)),(.52,(.19,.188,.195)),(.70,(.36,.345,.33))]);jt=n.mth('MULTIPLY',n.mth('SUBTRACT',n.noise(Po,.03,8,.7),.5),60)
    gr=n.mth('MULTIPLY',n.smooth(nz_,.55,.80),n.mth('SUBTRACT',1,n.smooth(n.mth('ADD',hz,jt),46,120)));c=n.mix(gr,rk,n.ramp(n.noise(Po,.06,8,.7),[(.35,(.035,.070,.028)),(.7,(.085,.125,.045))]))
    sn=n.mth('MULTIPLY',n.smooth(n.mth('ADD',hz,jt),135,215),n.smooth(nz_,.34,.62));c=n.mix(sn,c,(.80,.85,.93));n.bump(n.noise(Po,.09,12,.80),1,14);hazed(n,c,250,1500,.86);grid('m',v,n.m,300,2600)
    # low land in front of the mountains; open water to the north
    R,A,x,y=polar(46,330,170,1400);nth=np.maximum(0,np.sin(A));lake=sm(nth,.22,.50)*(1-sm(R,225,262));z=(5.5+16*fbm(x*.011,y*.011,5)+sm(R,120,320)*13)*np.clip((R-46)/50,0,1);z=np.maximum(.25,z)*(1-lake)-6*lake;H=z;v=np.stack([x,y,z],-1).reshape(-1,3)
    n=N('land');Po=n.geo.outputs['Position'];sp=n.a('ShaderNodeSeparateXYZ');n.l(Po,sp.inputs[0]);c=n.ramp(n.noise(Po,.05,10,.75),[(.30,(.055,.095,.026)),(.55,(.13,.175,.050)),(.75,(.235,.235,.085))]);c=n.mix(n.mth('SUBTRACT',1,n.smooth(sp.outputs[2],-.75,.35)),c,(.30,.255,.17));n.bump(n.noise(Po,.7,8,.75),1,.8);hazed(n,c,60,640,.60);grid('l',v,n.m,170,1400)
    w_=N('lk');w_.t.nodes.remove(w_.b);e_=w_.a('ShaderNodeEmission');e_.inputs[0].default_value=(.13,.25,.33,1);e_.inputs[1].default_value=1.2;w_.l(e_.outputs[0],w_.o.inputs[0]);rawmesh('lake',[(-900,-900,-.75),(900,-900,-.75),(900,900,-.75),(-900,900,-.75)],[(0,1,2,3)],w_.m)
    rg=random.Random(4);kinds=[]
    for k in range(5):
        V,F,T=pine(rg) if k<3 else oak(rg);o=rawmesh('t%d'%k,V,tri(F),treemat('tm%d'%k,(.018,.040,.020) if k<3 else (.035,.062,.018),(.080,.125,.045) if k<3 else (.17,.215,.060),(60,760,.66)),T,smooth=False);o.location=(0,0,-900);kinds.append(o.data)
    cnt=0
    for i in range(26000):
        a=rg.uniform(0,2*math.pi);r=math.sqrt(rg.uniform(74**2,325**2));px,py=r*math.cos(a),r*math.sin(a);ri=int(round(math.log(r/46)/math.log(330/46)*169));ai=int(round(a/(2*math.pi)*1400))%1400;z=H[ri,ai]
        if z<.1:continue
        d=float(fbm(np.array([px*.017+4]),np.array([py*.017+8]),4)[0])+.10*(r/325)
        if d<.02 or rg.random()>.25+d*5:continue
        o=bpy.data.objects.new('i',kinds[rg.choice((0,1,2,0,1,2,3,4)) if z>6 else rg.choice((0,1,3,4,3,4))]);s=rg.uniform(7,14)*(1 if rg.random()>.1 else 1.4);o.location=(px,py,z-.1);o.scale=(s*rg.uniform(.9,1.25),s*rg.uniform(.9,1.25),s);o.rotation_euler=(0,0,rg.random()*6.28);bpy.context.scene.collection.objects.link(o);cnt+=1
    print('trees',cnt,flush=True);sc=sunlight();c=bpy.data.cameras.new('c');c.type='PANO';c.clip_end=4000
    for q in(c,getattr(c,'cycles',c)):
        try:q.panorama_type='EQUIRECTANGULAR';q.latitude_min=math.radians(LAT0);q.latitude_max=math.radians(LAT1);break
        except Exception as e_:print(e_)
    co=link(bpy.data.objects.new('c',c));co.location=(0,14,3.0);co.rotation_euler=(math.pi/2,0,0);sc.camera=co;sc.cycles.samples=14;sc.render.resolution_x,sc.render.resolution_y=WID,round(WID*(LAT1-LAT0)/360);sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.filepath='/tmp/far.png';bpy.ops.render.render(write_still=True)
def sky(w,h,lat0,lat1):
    "clouds lie on a flat layer overhead and are lit from the side of the sun"
    lon=(np.arange(w)+.5)/w*2*np.pi-np.pi;lat=np.radians(np.linspace(lat1,lat0,h));LO,LA=np.meshgrid(lon,lat);el=np.maximum(np.sin(LA),.0);t=np.clip(np.sin(np.maximum(LA,0)),0,1)[...,None];c=np.array((.70,.80,.90))*(1-t**.42)+np.array((.115,.27,.60))*t**.42
    dx,dy=np.sin(LO)*np.cos(LA),np.cos(LO)*np.cos(LA);s0=np.array(SUN)
    def layer(hgt,fr,cov,soft,seed,oc):
        k=hgt/np.maximum(el+.035,.02);X=dx*k*fr+seed;Y=dy*k*fr-seed*.7;wx=fbm(X*.7+9,Y*.7+2,3)*.55;f=lambda ox,oy:fbm(X+wx+ox,Y+wx*.8+oy,oc);d=f(0,0);dens=sm(d,cov,cov+soft);lit=np.clip(.62+(d-f(s0[0]*.22,s0[1]*.22))*2.5-.42*sm(d,cov+soft*.4,cov+soft*2.6),0,1);return dens,lit
    for args in((1.,.62,.06,.30,3.3,8),(1.6,.34,.20,.55,11.,6)):
        d,l=layer(*args);fade=sm(el,.02,.13)*(1. if args[1]>.5 else .45);col=np.array((.56,.63,.75))*(1-l[...,None])+np.array((1.06,1.02,.96))*l[...,None];a=(d*fade)[...,None];c=c*(1-a)+col*a
    gl=np.clip(np.stack([dx,dy,np.sin(LA)],-1)@s0,0,1);c=c+(gl**26*.22+gl**400*.8)[...,None]*np.array((1,.88,.68));return np.clip(c,0,1)
enc=lambda c:(np.clip(c,0,1)**(1/2.2)*255+.5).astype(np.uint8)
def trees():
    "four trees seen from the side, for the land just beyond the walls"
    reset();rg=random.Random(9);
    for k in range(4):
        V,F,T=pine(rg,rings=14,n=17) if k<2 else oak(rg,150,.020);o=rawmesh('t%d'%k,V,tri(F),treemat('m%d'%k,(.018,.040,.018) if k<2 else (.035,.065,.018),(.095,.15,.050) if k<2 else (.19,.245,.065)),T,smooth=False);o.location=(k*1.0,0,0)
    sc=sunlight();c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=4;co=link(bpy.data.objects.new('c',c));co.location=(1.5,-20,.5);co.rotation_euler=(math.pi/2,0,0);sc.camera=co;sc.cycles.samples=48;sc.render.resolution_x,sc.render.resolution_y=2048,512;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.filepath='/tmp/tr.png';bpy.ops.render.render(write_still=True)
    a=np.array(Image.open('/tmp/tr.png')).astype(np.uint8);rgb=a[...,:3].copy();mk=(a[...,3]<128).astype(np.uint8);bleed=cv2.inpaint(cv2.resize(rgb,(1024,256)),cv2.resize(mk,(1024,256),interpolation=cv2.INTER_NEAREST),3,cv2.INPAINT_TELEA);rgb=np.where(a[...,3:]<200,cv2.resize(bleed,(2048,512)),rgb);Image.fromarray(np.dstack([rgb,a[...,3]])).save(OUT+'trees.png');Image.open(OUT+'trees.png').save(OUT+'trees.webp',quality=88,method=6)
if __name__=='__main__':
    todo=sys.argv[2] if len(sys.argv)>2 else 'fst'
    if 't' in todo:trees()
    if 's' in todo:Image.fromarray(enc(sky(4096,1024,-6,84))).save(OUT+'clouds.jpg',quality=88)
    if 'f' in todo:far_view()
    if 'f' in todo or 'j' in todo:
        a=np.array(Image.open('/tmp/far.png')).astype(np.float32)/255;h,w=a.shape[:2];s=cv2.resize(sky(w//2,h//2,LAT0,LAT1).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);A=a[...,3:];lat=np.linspace(LAT1,LAT0,h)[:,None,None];m=a[...,:3]**2.2;m=m*1.75;hz_=np.clip((lat-1.5)/3,0,1)*.20;m=m*(1-hz_)+np.array((.42,.54,.70))*hz_;c=m*A+s*(1-A);c=enc(c);b=cv2.GaussianBlur(c,(0,0),1.1);c=cv2.addWeighted(c,1.45,b,-.45,0);Image.fromarray(c).save(OUT+'horizon.jpg',quality=88);print(w,h)
