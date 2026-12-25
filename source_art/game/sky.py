import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
import sys;sys.path[:0]=[(ROOT+'/hero'),(ROOT+'/game')]
from zone import *
reset();M=mats();rg=random.Random(2)
def ring(r0,r1,nr,na,f,mat):
    v=[];
    for i in range(nr):
        r=r0*(r1/r0)**(i/(nr-1))
        for k in range(na):a=2*math.pi*k/na;x,y=r*math.cos(a),r*math.sin(a);v.append((x,y,f(x,y,r,a)))
    fs=[(i*na+k,i*na+(k+1)%na,(i+1)*na+(k+1)%na,(i+1)*na+k) for i in range(nr-1) for k in range(na)];return rawmesh('r',v,[q[::-1] for q in fs],mat,smooth=True)
def mt(x,y,r,a):
    s=0;am=1;fr=.0075
    for o in range(6):s+=am*(1-abs(noise.noise((x*fr+5,y*fr+2,o*7))))**2;am*=.47;fr*=2.05
    e=min(1,(r-170)/110);n=.62+.38*noise.noise((math.cos(a)*1.3+3,math.sin(a)*1.3,1));return -8+(s-.72)*104*max(0,e)*n
ring(170,520,90,620,mt,M['mount'])
def hill(x,y,r,a):
    nth=max(0,math.sin(a));lake=ss_(nth,.18,.45);h=(8+9*noise.noise((x*.018,y*.018,2))+3*noise.noise((x*.06,y*.06,4)))*min(1,(r-46)/50);return (max(.35,h*.8))*(1-lake)-6*lake
def ss_(x,a,b):t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
n=N('hill');P=n.geo.outputs['Position'];c=n.ramp(n.noise(P,.35,8,.7),[(.35,(.045,.075,.022)),(.65,(.10,.14,.045))]);d=n.a('ShaderNodeVectorMath',operation='LENGTH');n.l(P,d.inputs[0]);n.col(n.mix(n.mth('MULTIPLY',n.smooth(d.outputs[1],60,260),.42),c,(.36,.48,.58)));n.bump(n.noise(P,.8,8,.7),1,1.5);n.set(Roughness=1)
ring(44,172,44,360,hill,n.m)
# woods: simple tree shapes
v=[];f=[];t=[]
for i in range(9000):
    a=rg.uniform(0,2*math.pi);r=rg.uniform(78,168);x,y=r*math.cos(a),r*math.sin(a);z=hill(x,y,r,a)
    if z<-.5 or noise.noise((x*.03,y*.03,9))<-.12:continue
    H=rg.uniform(4,8);w=H*rg.uniform(.26,.42);tt=rg.random()
    for k in range(2):
        o=len(v);n_=9;ph=rg.random()*6
        for q,(hh,rr) in enumerate(((.0,.45),(.2,.9),(.42,1.0),(.66,.86),(.86,.55),(1,.12))):
            for b in range(n_):u=ph+2*math.pi*b/n_;j=1+rg.uniform(-.17,.17);v.append((x+math.cos(u)*w*rr*j,y+math.sin(u)*w*rr*j,z+H*hh));t.append(min(1,max(0,tt*.6+hh*.35+rg.uniform(-.1,.1))))
        f+=[(o+q*n_+b,o+q*n_+(b+1)%n_,o+(q+1)*n_+(b+1)%n_,o+(q+1)*n_+b) for q in range(5) for b in range(n_)];break
n=N('wood');a_=n.attr('tint').outputs[2];c=n.ramp(a_,[(0,(.05,.085,.028)),(1,(.19,.25,.075))]);P=n.geo.outputs['Position'];d=n.a('ShaderNodeVectorMath',operation='LENGTH');n.l(P,d.inputs[0]);n.col(n.mix(n.mth('MULTIPLY',n.smooth(d.outputs[1],60,220),.62),c,(.36,.48,.56)));n.bump(n.noise(P,1.6,6,.8),1,.8);n.set(Roughness=1);rawmesh('w',v,f,n.m,t,smooth=True)
rawmesh('lake',[(-600,-600,-.75),(600,-600,-.75),(600,600,-.75),(-600,600,-.75)],[(0,1,2,3)],M['water'])
sc=bpy.context.scene;L=bpy.data.lights.new('sun','SUN');L.energy=5.2;L.angle=.012;L.color=(1,.83,.62);o=link(bpy.data.objects.new('sun',L));o.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler()
src=open((ROOT+'/town/scene.py')).read();i=src.index("w=bpy.data.worlds.new('w')");j=src.index("c=bpy.data.cameras.new('c')");exec(src[i:j])
c=bpy.data.cameras.new('c');c.type='PANO';c.clip_end=2000
for q in(c,getattr(c,'cycles',c)):
    try:q.panorama_type='EQUIRECTANGULAR';q.latitude_min=math.radians(-12);q.latitude_max=math.radians(60);print('pano',q);break
    except Exception as e:print(e)
co=link(bpy.data.objects.new('c',c));co.location=(0,14,3.0);co.rotation_euler=(math.pi/2,0,0);sc.camera=co;sc.render.engine='CYCLES';y=sc.cycles;y.samples=28;y.use_denoising=True;y.max_bounces=4;y.caustics_reflective=y.caustics_refractive=False;sc.render.resolution_x,sc.render.resolution_y=4096,820;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=88;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.75;sc.render.filepath=OUT+'sky.jpg';bpy.ops.render.render(write_still=True)
