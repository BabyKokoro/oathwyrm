import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
from zone import *
def pathd(x,y):return min(math.hypot(x,y-4)-5.2,abs(x-.8*math.sin(y*.2))-1.5 if y<4 else 99,abs(x+.5*math.sin(y*.25))-1.5 if y>4 else 99)
def gh(x,y):
    r=math.hypot(x,y-4);h=.5*noise.noise((x*.06+3,y*.06,2))+.06*noise.noise((x*.5,y*.5,8));h*=min(1,max(0,pathd(x,y))/3);return h+min(2.6,max(0,(r-17)/9)**2*1.5)
path=lambda x,y:max(0,min(1,.5-pathd(x,y)*.45+.12*noise.noise((x*1.3,y*1.3,5))))
Z=Zone('train',gh,path,(-30,30,-26,34),4);m=Z.m;r90=math.pi/2;rr=random.Random(6)
Z.col.append(house(m,-11.5,8.5,r90-.35,gh(-11.5,8.5)-.1,w=6.4,d=5.6,storeys=1,h1=2.8,seed=21,door=1,sign='bed'))
ring=[(8.6*math.cos(a),4+8.6*math.sin(a)) for a in np.linspace(0,2*math.pi,25)]
for p,q in zip(ring,ring[1:]):
    a=math.atan2((p[1]+q[1])/2-4,(p[0]+q[0])/2)
    if abs(abs(a)-r90)<.24 or abs(abs(a)-math.pi)<.14:continue
    Z.fence(p,q)
# training posts live in the game; here are racks, targets and supplies
for X,Y,a in((7.0,9.6,-.6),(6.2,-1.6,.8)):
    q=Matrix.Rotation(a,3,'Z');c=Vector((X,Y,gh(X,Y)))
    for d in(-.9,.9):m.box(c+q@Vector((d,0,.6)),(.1,.1,1.2),'timber',q);m.box(c+q@Vector((d,0,.05)),(.1,.7,.1),'timber',q)
    for h in(.45,1.05):m.beam(c+q@Vector((-1,0,h)),c+q@Vector((1,0,h)),.07)
    for k in range(5):
        u=-.7+.35*k;m.beam(c+q@Vector((u,.22,.08)),c+q@Vector((u,-.02,1.35+.1*(k%2))),.035,'plank');m.box(c+q@Vector((u,.17,.32)),(.18,.03,.04),'plank',q)
    Z.col.append(dict(t='box',x=X,y=Y,hx=1.1,hy=.35,r=a))
for a in((-6.6,-.9),(-7.1,-.2,.9),(6.9,6.9),(-8.2,5.2,.95)):Z.barrel(*a)
Z.crate(-6.0,9.3,.75,.4);Z.crate(-6.7,8.6,.6,-.2);Z.crate(5.1,10.9,.7,.2,fr=[(.60,.09,.07),(.75,.42,.08),(.45,.55,.10)])
Z.lamp(2.6,-4.6,-1);Z.lamp(-2.4,12.6,1);Z.lamp(-7.4,3.0,1)
# stone arch with the portal back to town
PX,PY,PW,PH=-.3,17.2,2.5,3.5
def arch(x,y,w,h):
    z=gh(x,y);r=w/2;sp=h-r
    for s in(-1,1):
        m.box((x+s*(r+.42),y,z+.12),(1.02,1.05,.5),'stone')
        for k in range(5):m.box((x+s*(r+.38+rr.uniform(-.02,.02)),y+rr.uniform(-.02,.02),z+.35+(k+.5)*(sp-.3)/5),(.74+rr.uniform(-.04,.04),.80+rr.uniform(-.04,.04),(sp-.3)/5-.015),'stone',tint=(rr.uniform(.86,1.08),)*3)
        for k in range(3):m.box((x+s*(r+.38),y-.415,z+.9+k*.42),(.07,.03,.30),'glow',tint=(.25,.95,.68))
        Z.col.append(dict(t='box',x=x+s*(r+.40),y=y,hx=.46,hy=.5,r=0))
    n=9
    for k in range(n):
        t_=math.pi*(k+.5)/n;q=Matrix.Rotation(-(t_-math.pi/2),3,'Y');m.box((x+math.cos(t_)*(r+.36),y,z+sp+math.sin(t_)*(r+.36)),((r+.36)*math.pi/n*1.02,.84+(.10 if k==n//2 else 0),.72 if k!=n//2 else .92),'stone',q,tint=(rr.uniform(.86,1.08),)*3)
arch(PX,PY,PW,PH)
# signpost to town
c=Vector((2.3,14.2,gh(2.3,14.2)));m.box(c+Vector((0,0,1.1)),(.13,.13,2.2),'timber');m.box(c+Vector((-.3,-.08,1.85)),(1.1,.06,.28),'plank',Matrix.Rotation(-.06,3,'Y'));m.box(c+Vector((.25,-.08,1.45)),(.9,.06,.26),'plank',Matrix.Rotation(.05,3,'Y'));Z.circ(2.3,14.2,.25)
for i in range(46):
    a=rr.uniform(0,2*math.pi);r=rr.uniform(13.5,27);x,y=r*math.cos(a),4+r*math.sin(a)
    if pathd(x,y)<2.2 or math.hypot(x-PX,y-PY)<4.5 or not(-28<x<28 and -24<y<32) or math.hypot(x+11.5,y-8.5)<7 or any(math.hypot(x-t[0],y-t[1])<4.6 for t in Z.trees):continue
    Z.tree(x,y,rr.uniform(7.5,10.5),50+i,cards=150 if r<19 else 100)
for i in range(46):
    x,y=rr.uniform(-14,14),rr.uniform(-20,28)
    if .2<pathd(x,y)<6:Z.rock(x,y,rr.uniform(.07,.3))
Z.sparse=lambda x,y:.0 if math.hypot(x,y-4)<17 else .5
Z.poi=dict(spawn=(0,-9.5,3.14),trainer=(-2.4,1.6,.3),dummy1=(-2.6,6.6),dummy2=(0,7.8),dummy3=(2.6,6.6),exit=(-.3,15.6),portal=(-.3,16.0),centre=(0,3.4))
def far(x,y):
    d=max(abs(x)-30,-26-y,y-34,0);k=min(1,d/18);return gh(max(-34,min(34,x)),max(-30,min(38,y)))+k*(d*.05+noise.noise((x*.02,y*.02,4))*4)
Z.far=dict(step=4,reach=112,h=far,tint=lambda x,y:.92+.14*noise.noise((x*.03,y*.03,1)))
for i in range(60):
    a=rr.uniform(0,2*math.pi);r=rr.uniform(40,78);x,y=r*math.cos(a),4+r*math.sin(a)
    if any(math.hypot(x-t[0],y-t[1])<6 for t in Z.trees):continue
    h0=Z.h;Z.h=far;Z.tree(x,y,rr.uniform(8,12),200+i,cards=70);Z.h=h0
Z.extra['stroll']=[];Z.extra['portal']=dict(x=PX,z=-PY,w=PW,h=PH,r=0.)
if __name__=='__main__':Z.bake(2048,int(sys.argv[1]) if len(sys.argv)>1 else 40,8000)
