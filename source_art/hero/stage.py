import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/hero',ROOT+'/town']
import sys,time,os;0
from warrior import *
def stage():
    import warrior;warrior.FS=.55
    M=mats();hmats(M)
    for n in M['stone'].node_tree.nodes:
        if n.type=='TEX_VORONOI':n.inputs['Scale'].default_value=3.9
    n=N('flame');n.set(Base_Color=(0,0,0,1),Emission_Color=(1,.3,.05,1),Emission_Strength=1.9);M['flame']=n.m
    sc=bpy.context.scene
    xs=np.arange(-6,9,.25);ys=np.arange(-4,7,.25);w=len(xs);g=rawmesh('floor',[(x,y,-.014) for y in ys for x in xs],[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(len(ys)-1) for i in range(w-1)],M['ground']);a=g.data.attributes.new('path','FLOAT','POINT');a.data.foreach_set('value',np.ones(w*len(ys),np.float32))
    b=B(M,['stone','rock','timber','darksteel','brass','lamp','plank'])
    # wall with arches
    for x0 in np.arange(-5.4,9,2.4):
        b.box((x0,4.2,2.2),(.62,.7,4.5),'stone');b.box((x0,4.0,.25),(.8,.9,.5),'stone');b.box((x0,4.0,3.0),(.8,.9,.2),'stone')
        n=11
        for i in range(n):
            a0=math.pi*i/n;a1=math.pi*(i+1)/n;am=(a0+a1)/2;c=Vector((x0+1.2+math.cos(am)*1.03,4.05,3.1+math.sin(am)*1.03));b.box(c,(.34,.8,.33),'stone',Matrix.Rotation(-(am-0),3,'Y'))
        b.box((x0+1.2,4.45,4.9),(2.4,.5,1.7),'stone')
    b.obj('wall',.02)
    b=B(M,['stone']);b.box((1.5,6.2,1.0),(16,.3,2.0),'stone');b.obj('par',.02)
    # view outside
    mv=[];n1,n2=90,20
    for y in np.linspace(60,110,n2):
        for x in np.linspace(-90,110,n1):
            r_=0;am=1;fr=.028
            for o in range(5):r_+=am*(1-abs(noise.noise((x*fr+3,y*fr+1,o*7))))**2;am*=.47;fr*=2.05
            mv.append((x,y,-14+r_*22))
    rawmesh('mt',mv,[(j*n1+i,j*n1+i+1,(j+1)*n1+i+1,(j+1)*n1+i) for j in range(n2-1) for i in range(n1-1)],M['mount'],smooth=True)
    # banners
    for x in(-1.8,.6,3.0):
        vs=[];nu,nv=30,40
        for j in range(nv+1):
            for i in range(nu+1):u=2*i/nu-1;t=j/nv;vs.append((x+u*.34,3.52+.03*math.sin(u*6+x)*t,3.0-1.75*t-(.16*(1-abs(u)))*t))
        o=rawmesh('ban',vs,[(j*(nu+1)+i,(j+1)*(nu+1)+i,(j+1)*(nu+1)+i+1,j*(nu+1)+i+1) for j in range(nv) for i in range(nu)],M['bcloth'],smooth=True);emblem(M['brass'],.5,Matrix.Translation((x,3.44,2.15))@Matrix.Rotation(math.pi/2,4,'X'),.002)
        c=B(M,['timber']);c.beam((x-.45,3.5,3.02),(x+.45,3.5,3.02),.045,'timber');c.obj('rod')
    for x in(-1.55,1.75):
        c=B(M,['darksteel','flame','timber']);c.tube([(x,2.4,0),(x,2.4,1.05)],[.035,.028],'darksteel',10);c.loft([((x,2.4,1.02),.05,.05),((x,2.4,1.1),.17,.17),((x,2.4,1.24),.21,.21)],'darksteel',20)
        for k in range(3):a=k*2.1;c.beam((x,2.4,.3),(x+.28*math.cos(a),2.4+.28*math.sin(a),0),.03,'darksteel')
        for k in range(26):a=R.uniform(0,6.28);q=R.uniform(0,.15);c.box((x+q*math.cos(a),2.4+q*math.sin(a),1.25+R.uniform(-.02,.05)),(.07,.05,.05),'flame',Matrix.Rotation(a,3,'Z'),taper=.7)
        c.obj('brz')
        for k in range(7):
            a=R.uniform(0,6.28);q=R.uniform(0,.09);hh=R.uniform(.16,.36);p=Vector((x+q*math.cos(a),2.4+q*math.sin(a),1.24));c=B(M,['flame']);c.tube([p,p+Vector((.01,0,hh*.35)),p+Vector((R.uniform(-.03,.03),0,hh*.7)),p+Vector((R.uniform(-.05,.05),0,hh))],[.045,.055,.03,.002],'flame',10);c.obj('fl')
        L=bpy.data.lights.new('f','POINT');L.energy=70;L.color=(1,.5,.18);L.shadow_soft_size=.15;o=link(bpy.data.objects.new('f',L));o.location=(x,2.4,1.6)
    w=bpy.data.worlds.new('w');sc.world=w
    try:w.use_nodes=True
    except:pass
    w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.55,.72,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
    # block sky light a bit with a ceiling
    rawmesh('ceil',[(-9,-7,4.7),(12,-7,4.7),(12,4.6,4.7),(-9,4.6,4.7)],[(0,1,2,3)],M['stone'])
    light((1.9,-2.6,2.9),(0,0,1.25),185,1.2,(1,.86,.7));light((-2.6,-1.6,1.9),(0,0,1.2),48,1.8,(.62,.8,1));light((-1.3,1.7,2.7),(0,0,1.45),26,.8,(1,.72,.45));light((1.2,1.6,2.4),(0,0,1.45),22,.8,(.62,.85,1))
    return M
SH=.262
def full(out,spp,sc=1):cam((0.35,-5.6,1.25),(0,0,.965),51,int(1280*sc),int(720*sc),out,spp,SH)
def port(out,spp,sc=1):cam((0.22,-3.6,1.45),(0,0,1.33),57,int(1280*sc),int(720*sc),out,spp,SH)
if __name__=='__main__':
    t=time.time();reset();M=stage();h=stand(MALE);k=Knight(M,h);k.head(0);k.armour();k.weapon('longsword',Matrix.Translation(grip(h,'r')));print('built',time.time()-t)
    port(ROOT+'/hero/s1.png',40)
