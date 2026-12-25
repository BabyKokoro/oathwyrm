import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
from zone import *
px=lambda y:1.1*math.sin(y*.13)
def pathd(x,y):return min(abs(x-px(y))-2.5,math.hypot(x-px(22),y-23)-7.2,abs(y-13.2-.05*x)-1.3 if x>0 else 99,abs(y-24)-1.2 if x<-4 else 99)
def gh(x,y):
    h=.35*noise.noise((x*.07,y*.07,0))+.05*noise.noise((x*.5,y*.5,3));h*=min(1,max(0,pathd(x,y))/3);s=max(0,min(1,(y-37)/7));return h*(1-s)-2.2*s*s*(3-2*s)
path=lambda x,y:max(0,min(1,.5-pathd(x,y)*.45+.12*noise.noise((x*1.3,y*1.3,5))))
Z=Zone('town',gh,path,(-30,30,-16,46));m=Z.m;r90=math.pi/2
for a in((-9.6,2.2,r90+.06,dict(w=7.4,seed=1,door=1,sign='bed')),(-10.2,11.8,r90-.08,dict(w=6.6,d=6.2,storeys=1,h1=2.9,seed=2,door=2,sign='anvil')),(-10.8,21.0+9.2,r90-.55,dict(w=7.2,d=6.4,seed=3,door=1)),(10.2,6.0,-r90+.05,dict(w=7,seed=4,door=2,sign='flask')),(11.6,19.6,-r90+.3,dict(w=7.6,d=6.2,seed=5,door=1)),(18.5,29,-.7,dict(w=7,seed=8,door=1)),(-20.5,12,r90,dict(w=7,seed=9,door=1)),(21,9,-r90,dict(w=6.6,storeys=1,h1=2.8,seed=12,door=1)),(-20,-3,r90,dict(w=7,seed=13,door=1)),(20.5,-3.5,-r90+.1,dict(w=7,seed=14,door=1))):Z.col.append(house(m,a[0],a[1],a[2],gh(a[0],a[1])-.1,**a[3]))
# oath stone
cx,cy=px(22),23.5;G=gh(cx,cy)
for rad,zz in((3.3,.18),(2.7,.42),(2.1,.66)):m.cyl([((cx,cy,G+zz-.35),rad),((cx,cy,G+zz-.02),rad),((cx,cy,G+zz),rad-.04)],'stone',22)
n=16;K=22;P=[]
for k in range(K):
    t=k/(K-1);e=(1-max(0,t-.86)**1.3*5.5);rx=(1.15-.42*t)*e;ry=.62*(1-.4*t)*e;row=[]
    for i in range(n):
        a=2*math.pi*i/n;p=Vector((math.copysign(abs(math.cos(a))**.62,math.cos(a))*rx,math.copysign(abs(math.sin(a))**.62,math.sin(a))*ry,G+.6+6.6*t));q=.16*noise.noise(p*1.1)+.07*noise.noise(p*3);row.append(Vector((cx+p.x*(1+q)+.25*t,cy+p.y*(1+q*1.2),p.z)))
    P.append(row)
for k in range(K-1):
    for i in range(n):j=(i+1)%n;m.quad([P[k][i],P[k][j],P[k+1][j],P[k+1][i]],'rock',(1.05,1.05,1.05),[(i/n*3,k*.15),((i+1)/n*3,k*.15),((i+1)/n*3,k*.15+.15),(i/n*3,k*.15+.15)])
m.quad(P[-1],'rock')
S=[((0,.0),(.17,.3)),((.17,.3),(0,.6)),((0,.6),(-.17,.3)),((-.17,.3),(0,0)),((0,.75),(0,1.2))]+[((.34*math.sin(k*.55+.5),1.62-.34*math.cos(k*.55+.5)),(.34*math.sin(k*.55+1.07),1.62-.34*math.cos(k*.55+1.07))) for k in range(10)]+[((0,1.45),(0,1.8)),((-.2,2.25),(0,2.5)),((0,2.5),(.2,2.25)),((-.2,2.6),(0,2.85)),((0,2.85),(.2,2.6)),((0,3.05),(0,3.55))]
for p,q in S:
    f=lambda u:(cx+u[0]*.95+.06*u[1],cy-.78+.055*u[1],G+1.55+u[1]);m.beam(f(p),f(q),.055,'glow',.14,(.20,1.0,.70))
Z.circ(cx,cy,2.75)
for a in((-5.9,-.6),(-6.1,.3,.95),(6.3,8.9),(6.2,2.7,.9),(-6.6,14.9),(-5.9,15.3,.9),(8.0,15.4)):Z.barrel(*a)
Z.crate(-5.6,6.0,.75,.2);Z.crate(-5.75,6.9,.62,-.3);Z.crate(-5.65,6.05,.5,.6,.75);FR=[(.60,.09,.07),(.75,.42,.08),(.45,.55,.10)];Z.crate(6.2,3.6,.7,.15,fr=[(.6,.08,.12),(.8,.6,.2)]);Z.crate(6.35,4.45,.7,-.05,fr=FR)
for a in((-3.5,3.4,1),(4.4,10.4,-1),(-2.6,16.0,1),(5.9,27.5,-1),(-6.2,28.2,1),(3.9,-7,-1)):Z.lamp(*a)
Z.fence((4.5,-7.5),(4.4,-1.0));Z.fence((-4.8,-8),(-4.6,-2.4));Z.fence((-27,36),(-3.2,36.8));Z.fence((5.2,36.8),(27,35.5));Z.fence((-3.2,36.8),(5.2,36.8))
# blacksmith yard: anvil, forge
fx,fy=-6.4,11.2;z=gh(fx,fy);m.cyl([((fx,fy,z),.28),((fx,fy,z+.55),.26)],'timber',9);m.box((fx,fy,z+.64),(.22,.62,.16),'paint',tint=(.13,.135,.15));m.box((fx,fy+.38,z+.66),(.12,.22,.10),'paint',tint=(.13,.135,.15),taper=.5);Z.circ(fx,fy,.45)
m.box((-6.6,13.0,gh(-6.6,13)+.45),(1.1,1.2,.95),'stone',skip='b');m.box((-6.6,13.0,gh(-6.6,13)+.96),(.8,.9,.08),'glow',tint=(1.0,.30,.05));Z.col.append(dict(t='box',x=-6.6,y=13.0,hx=.7,hy=.75,r=0))
# notice board
nx_,ny=-4.2,19.4;z=gh(nx_,ny)
for d in(-.8,.8):m.box((nx_+d*.55,ny+d*.83,z+1.1),(.12,.12,2.2),'timber')
q=Matrix.Rotation(math.atan2(.83,.55),3,'Z');m.box((nx_,ny,z+1.35),(1.8,.08,1.1),'plank',q);m.box((nx_,ny,z+2.05),(2.1,.5,.08),'roof',q);rr=random.Random(4)
for i in range(7):o=q@Vector((rr.uniform(-.7,.7),-.055,rr.uniform(-.35,.35)));m.box(Vector((nx_,ny,z+1.35))+o,(.28,.012,.34),'paint',q@Matrix.Rotation(rr.uniform(-.1,.1),3,'Y'),(.78,.70,.52))
Z.col.append(dict(t='box',x=nx_,y=ny,hx=1.0,hy=.25,r=math.atan2(.83,.55)))
# market stall
for X,Y,cl in((6.4,15.6,(.62,.36,.11)),(6.9,24.2,(.16,.30,.42))):
    zz=gh(X,Y)
    for i in(-1,1):
        for j in(-1,1):m.box((X+i*.8,Y+j*1.3,zz+1.15+(.2 if i>0 else 0)),(.1,.1,2.3+(.4 if i>0 else 0)),'timber')
    m.box((X-.2,Y,zz+.82),(1.3,2.7,.1),'plank')
    for k in range(9):m.box((X,Y-1.4+k*.35,zz+2.5),(2.1,.35,.03),'paint',Matrix.Rotation(-.2,3,'Y'),(.80,.73,.60) if k%2 else cl)
    for k in range(70):m.box((X-.3+rr.uniform(-.4,.4),Y+rr.uniform(-1.2,1.2),zz+.92+rr.uniform(0,.04)),(.12,.12,.1),'paint',None,rr.choice(FR),.7)
    Z.col.append(dict(t='box',x=X,y=Y,hx=1.0,hy=1.5,r=0))
# benches
for X,Y,a in((-1.9,28.6,.3),(3.8,28.9,-.35),(-5.7,-2.0,r90)):
    q=Matrix.Rotation(a,3,'Z');c=Vector((X,Y,gh(X,Y)));m.box(c+Vector((0,0,.45)),(1.7,.42,.07),'plank',q)
    for d in(-.65,.65):m.box(c+q@Vector((d,0,.22)),(.1,.36,.44),'timber',q)
    Z.col.append(dict(t='box',x=X,y=Y,hx=.9,hy=.28,r=a))
for a in((6.6,-1.2,8.6,3),(-16,26,9,5),(9.8,31.5,8,9),(15.6,13.4,9.5,12),(-14.8,7.2,9,14),(-13.5,-7,9,15),(26,22,10,21),(-25,21,11,22),(14.8,-8,9.5,31),(-7.6,-12.5,8.5,33),(8.6,-12.8,9,35),(-26,3,10,37),(26.5,1.5,10,38)):Z.tree(*a,cards=230 if abs(a[0])<17 else 150)
R_=random.Random(8)
for i in range(60):
    x,y=R_.uniform(-10,10),R_.uniform(-13,35)
    if .15<pathd(x,y)<1.6:Z.rock(x,y,R_.uniform(.07,.24))
for x,y,k in((-3.9,33,.7),(4.6,33.8,.55),(5.4,33.2,.35)):Z.rock(x,y,k)
Z.sparse=lambda x,y:.0 if abs(x)<15 else .62
Z.poi=dict(spawn=(px(-12),-12,0),gate=(px(-14.5),-14.5),stone=(.3,18.9),oathkeeper=(2.6,20.2,2.7),smith=(-5.7,10.6,1.2),alchemist=(6.6,6.6,-1.4),innkeeper=(-5.6,2.6,1.4),board=(-3.3,18.6),stall1=(5.0,15.6),stall2=(5.5,24.2),lake=(1.0,35.4),bench1=(-1.6,27.6),bench2=(3.4,27.9),lane_e=(15,14.0),lane_w=(-14,24.0),yard=(-3.4,9.3),mid=(.9,8.0),south=(-.4,-5),square_w=(-4.6,24.6),square_e=(5.2,20.6))
if __name__=='__main__':Z.bake(2048,int(sys.argv[1]) if len(sys.argv)>1 else 40,8500)
