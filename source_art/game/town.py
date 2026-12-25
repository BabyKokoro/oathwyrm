import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
from zone import *
W_,S_,N_=40.,-36.,42.            # inner side of the walls, and the quay
px=lambda y:1.1*math.sin(y*.13)*max(0,min(1,(y+34)/8))
PIER=(1.4,42.,57.)               # half width, start, end
def pathd(x,y):
    d=[abs(x-px(y))-2.5 if y>-37 else 9,math.hypot(x-px(22),y-23)-7.2,abs(y-13.2-.05*x)-1.6 if 0<x<29 else 99,abs(y-24)-1.5 if -29<x<-4 else 99,abs(y+14)-1.8 if abs(x)<29 else 99,abs(x-27)-1.6 if -15<y<31 else 99,abs(x+27)-1.6 if -15<y<25 else 99,math.hypot(x+27,y-2.5)-5.6,math.hypot(x-27,y-2)-5.2,abs(y-39.6)-1.9 if abs(x)<36 else 99]
    return min(d)
def gh(x,y):
    h=.35*noise.noise((x*.07,y*.07,0))+.04*noise.noise((x*.4,y*.4,3));h*=min(1,max(0,pathd(x,y))/3);e=max(0,min(1,(42.5-max(abs(x),-y))/3));h*=e
    if y>40:h*=max(0,(42-y)/2)
    return h if y<42.05 else -2.2
def walk(x,y):return .06 if y>41.5 and abs(x-px(42))<PIER[0]+1.2 else gh(x,min(y,42))
path=lambda x,y:max(0,min(1,.5-pathd(x,y)*.45+.12*noise.noise((x*1.3,y*1.3,5)))) if y<42 else 0
Z=Zone('town',gh,path,(-46,46,-42,58));Z.walk=walk;m=Z.m;r90=math.pi/2;pi=math.pi
def far(x,y):
    d=max(abs(x)-46,-42-y,0);n=noise.noise((x*.018,y*.018,4))*5+noise.noise((x*.05,y*.05,9))*1.2;k=min(1,d/22)
    lake=max(0,min(1,(y-34)/16))*max(0,1-max(0,abs(x)-70)/45)
    return (n*k+(d*.075)*k)*(1-lake)-2.4*lake*(1 if y>=58 or d>0 else 0)
Z.far=dict(step=8,reach=136,h=far,tint=lambda x,y:.92+.14*noise.noise((x*.03,y*.03,1)))
H=[(-9.6,2.2,r90+.06,dict(w=7.4,seed=1,door=1,sign='bed')),(-10.2,11.8,r90-.08,dict(w=6.6,d=6.2,storeys=1,h1=2.9,seed=2,door=2,sign='anvil')),(-10.8,31.0,r90-.55,dict(w=7.2,d=6.4,seed=3,door=1)),(10.2,6.0,-r90+.05,dict(w=7,seed=4,door=2,sign='flask')),(11.6,20.2,-r90+.3,dict(w=7.6,d=6.2,seed=5,door=1)),(17.6,31,-.6,dict(w=7,seed=8,door=1)),(-19.6,12,-r90,dict(w=7,seed=9,door=1)),(19.6,7.4,r90,dict(w=6.6,storeys=1,h1=2.8,seed=12,door=1)),(-18.8,-4.2,-r90,dict(w=7,seed=13,door=1)),(18.8,-4.5,r90+.05,dict(w=7,seed=14,door=1)),
 (-9.7,-7.4,r90,dict(w=6.8,seed=15,door=1)),(9.6,-6.2,-r90,dict(w=6.6,storeys=1,h1=2.9,seed=16,door=1)),(-9.6,-21.6,r90+.04,dict(w=7.4,seed=17,door=2)),(9.8,-21.4,-r90-.04,dict(w=7.2,seed=18,door=1)),(-10,-30.4,r90,dict(w=6.4,storeys=1,h1=2.8,seed=19,door=1)),(10,-30.2,-r90,dict(w=6.4,storeys=1,h1=2.8,seed=20,door=1)),
 (-20.4,-20.6,pi,dict(w=7.2,seed=21,door=1)),(20.6,-20.8,pi,dict(w=7.2,seed=22,door=1)),(-34.3,14.6,r90,dict(w=7.2,seed=23,door=1)),(-34.3,-9.6,r90,dict(w=6.8,seed=24,door=1)),(-35.0,2.5,r90,dict(w=10.6,d=7.2,h1=3.2,h2=2.7,seed=25,door=3)),(-20.6,31.2,0,dict(w=7.4,seed=26,door=1)),(-32.4,31.4,.12,dict(w=6.6,storeys=1,h1=2.9,seed=27,door=1)),
 (34.3,13.8,-r90,dict(w=7,seed=28,door=1)),(34.3,-9.4,-r90,dict(w=6.8,storeys=1,h1=2.9,seed=29,door=1)),(34.3,24,-r90,dict(w=7.2,seed=30,door=1)),(20.2,20.4,r90,dict(w=6.8,seed=31,door=1))]
for a in H:Z.col.append(house(m,a[0],a[1],a[2],gh(a[0],a[1])-.1,**a[3]))
# ---- town wall
def wall(p,q,h=4.6,th=1.3):
    p,q=Vector((*p,0)),Vector((*q,0));d=q-p;L=d.length;n=max(1,round(L/4.2));R=Matrix.Rotation(math.atan2(d.y,d.x),3,'Z')
    for i in range(n):
        c=p.lerp(q,(i+.5)/n);z=min(gh(c.x,c.y),0)-.4;m.box((c.x,c.y,z+h/2+.2),(L/n+.02,th,h+.4),'stone',R,sub=1.5,skip='b');m.box((c.x,c.y,h+.02),(L/n+.02,th+.3,.18),'stone',R)
        for k in(-.25,.25):o=c+R@Vector((k*L/n,-th/2+.16,0));m.box((o.x,o.y,h+.5),(L/n*.27,.32,.85),'stone',R);o=c+R@Vector((k*L/n,th/2-.16,0));m.box((o.x,o.y,h+.5),(L/n*.27,.32,.85),'stone',R)
        if i%2==0:
            for s in(-1,1):o=c+R@Vector((L/n/2,s*(th/2+.2),0));m.box((o.x,o.y,1.5),(.7,.5,3.4),'stone',R,taper=.72,skip='b')
    c=(p+q)/2;Z.col.append(dict(t='box',x=c.x,y=c.y,hx=L/2,hy=th/2+.45,r=math.atan2(d.y,d.x)))
def tower(x,y,r=2.7,h=7.4):
    m.cyl([((x,y,-2.6),r+.35),((x,y,.6),r+.1),((x,y,h*.55),r),((x,y,h),r),((x,y,h+.25),r+.35),((x,y,h+.6),r+.35)],'stone',14);m.cyl([((x,y,h+.55),r+.75),((x,y,h+2.3),r*.55),((x,y,h+4.2),.06)],'roof',14)
    for k in range(4):a=k*r90+.4;m.box((x+math.cos(a)*(r+.02),y+math.sin(a)*(r+.02),h*.66),(.12,.34,1.1),'glass',Matrix.Rotation(a,3,'Z'),(.05,.06,.07))
    Z.circ(x,y,r+.3)
for p,q in(((-W_,S_),(-6,S_)),((6,S_),(W_,S_)),((-W_,S_),(-W_,3)),((-W_,3),(-W_,N_)),((W_,S_),(W_,3)),((W_,3),(W_,N_))):wall(p,q)
for x,y in((-W_,S_),(W_,S_),(-W_,3.),(W_,3.),(-W_,N_),(W_,N_)):tower(x,y)
# ---- gatehouse with the portal arch
for s in(-1,1):
    m.box((s*4.7,S_,4.1),(3.6,3.8,8.6),'stone',sub=1.4,skip='b');m.box((s*4.7,S_,8.5),(4.1,4.3,.35),'stone');Z.col.append(dict(t='box',x=s*4.7,y=S_,hx=1.8,hy=1.9,r=0))
    for i in range(4):
        for a,b in(((i-1.5)*1.1,-1.9),((i-1.5)*1.1,1.9)):m.box((s*4.7+a,S_+b,9.0),(.62,.36,.8),'stone')
    e=2.55;P=[(s*4.7-e,S_-e,9.4),(s*4.7+e,S_-e,9.4),(s*4.7+e,S_+e,9.4),(s*4.7-e,S_+e,9.4)];t=(s*4.7,S_,13)
    for i in range(4):m.quad([P[i],P[(i+1)%4],t],'roof',uv=[(0,0),(2.4,0),(1.2,2)])
    m.quad(P[::-1],'timber');m.box((s*4.7,S_+1.93,6.4),(.5,.1,1.5),'glow',tint=(.55,.33,.13));m.box((s*4.7,S_+2.0,6.4),(.08,.1,1.5),'timber')
m.box((0,S_-.5,6.9),(6.2,2.4,3.0),'stone',sub=1.4);m.box((0,S_-1.4,2.7),(5.9,.3,5.6),'plank',sub=1.4)
for i in range(5):m.box(((i-2)*1.22,S_-.5,8.7),(.66,2.4,.75),'stone')
AW,AH=4.6,5.1;a_=AW/2+.22
for s in(-1,1):m.box((s*a_,S_+.25,1.35),(.55,1.0,2.9),'stone',skip='b');m.box((s*a_,S_+.78,1.2),(.09,.06,1.7),'glow',tint=(.20,1.0,.70))
for k in range(9):
    t0,t1=pi*k/9,pi*(k+1)/9;tm=(t0+t1)/2;m.box((math.cos(tm)*a_,S_+.25,AH-AW/2+math.sin(tm)*a_),(.60,1.0,a_*pi/9+.12),'stone',Matrix.Rotation(-tm,3,'Y'))
    if k%2==0:m.box((math.cos(tm)*a_,S_+.78,AH-AW/2+math.sin(tm)*a_),(.09,.06,.4),'glow',Matrix.Rotation(-tm,3,'Y'),(.20,1.0,.70))
m.box((0,S_+1.3,.05),(5.4,2.2,.16),'stone');Z.col.append(dict(t='box',x=0,y=S_-.7,hx=3.2,hy=.9,r=0))
Z.extra['portal']=dict(x=0,z=-(S_+.2),w=AW,h=AH,r=pi);Z.extra['shore']=N_
# ---- quay and pier
x=-W_+1
while x<W_-1:
    if abs(x+1.5-px(42))>2.6:
        m.box((x+1.5,N_+.05,.28),(3.0,.5,.62),'stone',skip='b');m.box((x+1.5,N_+.05,.64),(3.02,.62,.12),'stone')
    m.box((x+1.5,N_+.35,-1.3),(3.02,.7,2.7),'stone',sub=1.5,skip='b');x+=3
for s in(-1,1):Z.col.append(dict(t='box',x=s*(W_/2+1),y=N_+.6,hx=W_/2-1.2,hy=.8,r=0))
pw,p0,p1=PIER;cx_=px(42)
for i in range(38):m.box((cx_,p0+.1+i*.4,.0),(2*pw+.2,.37,.09),'plank',tint=(1+.1*math.sin(i*2.1),)*3)
for i in range(6):
    for s in(-1,1):
        y=p0+.6+i*2.8;m.box((cx_+s*pw,y,-.6),(.2,.2,3.2),'timber');
        if i<5:m.beam((cx_+s*pw,y,.62),(cx_+s*pw,y+2.8,.62),.06,'timber',.1);m.beam((cx_+s*pw,y,.95),(cx_+s*pw,y+2.8,.95),.07,'timber',.12)
for s in(-1,1):Z.col.append(dict(t='box',x=cx_+s*(pw+.45),y=(p0+p1)/2+.6,hx=.5,hy=(p1-p0)/2+.4,r=0))
m.beam((cx_-pw,p1-.4,.95),(cx_+pw,p1-.4,.95),.07,'timber',.12);Z.col.append(dict(t='box',x=cx_,y=p1+.1,hx=2.4,hy=.6,r=0))
def boat(x,y,a):
    q=Matrix.Rotation(a,3,'Z');N=7;L=[];R=[]
    for i in range(N):
        t=i/(N-1)*2-1;w=.62*(1-abs(t)**2.6)+.04;L.append(((-w,t*1.9),.42+.18*t*t));R.append(((w,t*1.9),.42+.18*t*t))
    f=lambda u,z:(lambda v:(x+v.x,y+v.y,-.82+z))(q@Vector((u[0],u[1],0)))
    for i in range(N-1):
        for A,B in((L,R),):
            m.quad([f(A[i+1][0],A[i+1][1]),f(A[i][0],A[i][1]),f((A[i][0][0]*.55,A[i][0][1]*.92),0),f((A[i+1][0][0]*.55,A[i+1][0][1]*.92),0)],'plank');m.quad([f(B[i][0],B[i][1]),f(B[i+1][0],B[i+1][1]),f((B[i+1][0][0]*.55,B[i+1][0][1]*.92),0),f((B[i][0][0]*.55,B[i][0][1]*.92),0)],'plank')
            m.quad([f((A[i][0][0]*.8,A[i][0][1]*.92),.12),f((B[i][0][0]*.8,B[i][0][1]*.92),.12),f((B[i+1][0][0]*.8,B[i+1][0][1]*.92),.12),f((A[i+1][0][0]*.8,A[i+1][0][1]*.92),.12)],'plank');
            for C in(L,R):m.beam(f(C[i][0],C[i][1]),f(C[i+1][0],C[i+1][1]),.07)
    for t in(-.7,.5):m.beam(f((-.5,t),.34),f((.5,t),.34),.2,'plank',.05)
for b in((4.4,47.2,.2),(-3.4,51.5,-.15),(-14,45.0,1.3),(17,45.3,1.75)):boat(*b)
# ---- oath stone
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
# ---- small things
for a in((-5.9,-.6),(-6.1,.3,.95),(6.3,8.9),(6.2,2.7,.9),(-6.6,14.9),(-5.9,15.3,.9),(8.0,15.4),(-6.2,-24.8),(-6.0,-24.0,.9),(6.4,-27.0),(23.2,9.6),(23.4,10.4,.9),(-23.0,8.6),(30.8,-5.6),(31.2,-4.8,.9),(-30.6,-6.2),(12.2,40.6),(12.9,40.9,.9),(-9.0,40.8),(-30.5,26.9)):Z.barrel(*a)
FR=[(.60,.09,.07),(.75,.42,.08),(.45,.55,.10)]
for a in((-5.6,6.0,.75,.2),(-5.75,6.9,.62,-.3),(-6.2,-19.0,.75,.3),(6.3,-24.6,.7,-.2),(23.2,-1.6,.75,.2),(-23.3,-7.4,.7,.1),(10.8,40.4,.8,.1),(10.0,40.7,.65,.5),(-10.2,40.5,.75,-.2),(31.0,17.8,.7,.3)):Z.crate(*a)
Z.crate(-5.65,6.05,.5,.6,.75);Z.crate(6.2,3.6,.7,.15,fr=[(.6,.08,.12),(.8,.6,.2)]);Z.crate(6.35,4.45,.7,-.05,fr=FR)
for a in((-3.5,3.4,1),(4.4,10.4,-1),(-2.6,16.0,1),(5.9,27.5,-1),(-6.2,28.2,1),(3.9,-7,-1),(-3.6,-11.4,1),(3.8,-17,-1),(-3.7,-26,1),(3.7,-31,-1),(24.6,-10,1),(-24.6,-10,-1),(24.9,17,1),(-24.8,19,-1),(-20,37.2,1),(20,37.2,-1),(7.5,37.4,-1),(-7,37.4,1)):Z.lamp(*a)
Z.fence((-14.5,-10.6),(-22.4,-10.6));Z.fence((14.5,-10.8),(22.5,-10.8));Z.fence((13.6,1.2),(23.4,1.2))
# blacksmith yard
fx,fy=-6.4,11.2;z=gh(fx,fy);m.cyl([((fx,fy,z),.28),((fx,fy,z+.55),.26)],'timber',9);m.box((fx,fy,z+.64),(.22,.62,.16),'paint',tint=(.13,.135,.15));m.box((fx,fy+.38,z+.66),(.12,.22,.10),'paint',tint=(.13,.135,.15),taper=.5);Z.circ(fx,fy,.45)
m.box((-6.6,13.0,gh(-6.6,13)+.45),(1.1,1.2,.95),'stone',skip='b');m.box((-6.6,13.0,gh(-6.6,13)+.96),(.8,.9,.08),'glow',tint=(1.0,.30,.05));Z.col.append(dict(t='box',x=-6.6,y=13.0,hx=.7,hy=.75,r=0))
# notice boards: daily work in the square, party board in front of the hall
rr=random.Random(4)
def board(x,y,a):
    z=gh(x,y);q=Matrix.Rotation(a,3,'Z')
    for d in(-.8,.8):o=q@Vector((d,0,0));m.box((x+o.x,y+o.y,z+1.1),(.12,.12,2.2),'timber')
    m.box((x,y,z+1.35),(1.8,.08,1.1),'plank',q);m.box((x,y,z+2.05),(2.1,.5,.08),'roof',q)
    for i in range(7):o=q@Vector((rr.uniform(-.7,.7),-.055,rr.uniform(-.35,.35)));m.box(Vector((x,y,z+1.35))+o,(.28,.012,.34),'paint',q@Matrix.Rotation(rr.uniform(-.1,.1),3,'Y'),(.78,.70,.52))
    Z.col.append(dict(t='box',x=x,y=y,hx=1.0,hy=.25,r=a))
board(-4.2,19.4,math.atan2(.83,.55));board(-29.4,7.2,.5)
def stall(X,Y,cl,a=0):
    zz=gh(X,Y);q=Matrix.Rotation(a,3,'Z');f=lambda u,v,w:(X+(q@Vector((u,v,0))).x,Y+(q@Vector((u,v,0))).y,zz+w)
    for i in(-1,1):
        for j in(-1,1):m.box(f(i*.8,j*1.3,1.15+(.2 if i>0 else 0)),(.1,.1,2.3+(.4 if i>0 else 0)),'timber',q)
    m.box(f(-.2,0,.82),(1.3,2.7,.1),'plank',q)
    for k in range(9):m.box(f(0,-1.4+k*.35,2.5),(2.1,.35,.03),'paint',q@Matrix.Rotation(-.2,3,'Y'),(.80,.73,.60) if k%2 else cl)
    for k in range(56):m.box(f(-.3+rr.uniform(-.4,.4),rr.uniform(-1.2,1.2),.92+rr.uniform(0,.04)),(.12,.12,.1),'paint',q,rr.choice(FR),.7)
    Z.col.append(dict(t='box',x=X,y=Y,hx=1.0,hy=1.5,r=a))
stall(6.4,15.6,(.62,.36,.11));stall(6.9,24.2,(.16,.30,.42));stall(30.6,3.6,(.42,.12,.13));stall(30.2,-1.2,(.20,.38,.24),-.35);stall(25.2,6.0,(.62,.36,.11),1.9)
for X,Y,a in((-1.9,28.6,.3),(3.8,28.9,-.35),(-5.7,-2.0,r90),(-24.2,-1.4,.9),(-15,37.6,0),(14,37.6,0),(24,-2.6,2.4)):
    q=Matrix.Rotation(a,3,'Z');c=Vector((X,Y,gh(X,Y)));m.box(c+Vector((0,0,.45)),(1.7,.42,.07),'plank',q)
    for d in(-.65,.65):m.box(c+q@Vector((d,0,.22)),(.1,.36,.44),'timber',q)
    Z.col.append(dict(t='box',x=X,y=Y,hx=.9,hy=.28,r=a))
def well(x,y):
    z=gh(x,y);m.cyl([((x,y,z),1.0),((x,y,z+.8),.95),((x,y,z+.86),1.02),((x,y,z+.92),1.0)],'stone',14,cap=False);m.cyl([((x,y,z+.5),.72),((x,y,z+.92),.74)][::-1],'stone',14,cap=False);m.quad([(x+.75*math.cos(k*pi/6),y+.75*math.sin(k*pi/6),z+.55) for k in range(12)],'glass',tint=(.05,.09,.10))
    for s in(-1,1):m.box((x+s*.95,y,z+1.2),(.12,.12,2.4),'timber');m.quad([(x-1.25,y+s*.85*-1,z+2.2),(x+1.25,y+s*.85*-1,z+2.2),(x+1.25,y,z+2.85),(x-1.25,y,z+2.85)] if s>0 else [(x+1.25,y+.85,z+2.2),(x-1.25,y+.85,z+2.2),(x-1.25,y,z+2.85),(x+1.25,y,z+2.85)],'roof')
    m.beam((x-.95,y,z+1.75),(x+.95,y,z+1.75),.12);Z.circ(x,y,1.1)
well(27,-14.2);
def statue(x,y):
    z=gh(x,y);m.cyl([((x,y,z-.2),1.5),((x,y,z+.3),1.5),((x,y,z+.34),1.44)],'stone',16);m.box((x,y,z+.95),(1.1,1.1,1.3),'stone',taper=.86);m.box((x,y,z+1.65),(1.15,1.15,.12),'stone')
    m.box((x,y,z+3.0),(.24,.07,2.3),'rock',taper=.7);m.box((x,y,z+2.15),(.95,.14,.14),'rock');m.box((x,y,z+1.88),(.12,.12,.45),'rock');Z.circ(x,y,1.55)
statue(-27,2.5)
def cart(x,y,a):
    z=gh(x,y);q=Matrix.Rotation(a,3,'Z');f=lambda u,v,w:Vector((x,y,z+w))+q@Vector((u,v,0));m.box(f(0,0,.72),(1.2,2.2,.09),'plank',q)
    for s in(-1,1):
        m.box(f(s*.6,0,.98),(.06,2.2,.45),'plank',q);m.beam(f(s*.42,1.1,.7),f(s*.42,2.3,.5),.07)
        c=f(s*.72,-.1,.46)
        for k in range(12):t0,t1=k*pi/6,(k+1)*pi/6;m.beam(c+q@Vector((0,math.cos(t0)*.46,0))+Vector((0,0,math.sin(t0)*.46)),c+q@Vector((0,math.cos(t1)*.46,0))+Vector((0,0,math.sin(t1)*.46)),.07)
        for k in range(3):t0=k*pi/3;d=q@Vector((0,math.cos(t0)*.44,0))+Vector((0,0,math.sin(t0)*.44));m.beam(c-d,c+d,.05)
    m.box(f(0,-.1,1.05),(1.05,1.9,.6),'paint',q,(.62,.50,.22),.8);Z.col.append(dict(t='box',x=x,y=y,hx=.85,hy=1.3,r=a))
cart(5.6,-12.2,.3);cart(-22.6,16.8,1.4)
T=[(6.6,-1.2,8.6,3),(-15.4,24.9-3.4,8.4,5),(9.8,31.5,8,9),(14.8,14.8+1.6,8.6,12),(-14.8,6.0,8.6,14),(-14.4,-14-3.6,8.4,15),(14.9,-17.6,8.6,31),(27.2,24.6+8,9,21),(-26.4,31.5,8.6,22),(-31.6,-15.5,9.4,33),(31.8,-15.8,9.2,35),(-33,22.8,9,37),(-14.6,-28.4,9,38),(15.6,-28.6,9.2,39),(-28,-28,9.6,40),(28,-28.4,9.6,41),(33.4,33.6,9,42),(-34.4,37.6-2,8,43),(20.6,37.0-1.4,7.6,44),(22.8,-7.6,7.8,45)]
for a in T:Z.tree(*a,cards=190)
R_=random.Random(8)
for i in range(46):  # trees outside the walls, seen above them
    a=R_.uniform(0,2*pi);r=R_.uniform(56,96);x,y=r*math.cos(a)*1.02,r*math.sin(a)
    if (abs(x)<51 and -47<y<60) or y>44 or any(math.hypot(x-t[0],y-t[1])<7 for t in Z.trees):continue
    h0=Z.h;Z.h=far;Z.tree(x,y,R_.uniform(9,13),60+i,cards=70);Z.h=h0;Z.col.pop()
for i in range(110):
    x,y=R_.uniform(-36,36),R_.uniform(-33,40)
    if .15<pathd(x,y)<1.6 and not any(c['t']=='box' and abs(x-c['x'])<c['hx']+1 and abs(y-c['y'])<c['hx']+1 for c in Z.col):Z.rock(x,y,R_.uniform(.07,.22))
def sparse(x,y):
    if abs(x)>W_-.7 or y<S_+.7 or y>N_-.4:return 1
    return .0 if abs(x)<24 else .35
Z.sparse=sparse
Z.poi=dict(spawn=(0,-29.5,0),gate=(0,-33.6),portal=(0,-34.2),stone=(.3,18.9),oathkeeper=(2.6,20.2,2.7),smith=(-5.7,10.6,1.2),alchemist=(6.6,6.6,-1.4),innkeeper=(-5.6,2.6,1.4),board=(-3.3,18.6),stall1=(5.0,15.6),stall2=(5.5,24.2),stall3=(28.8,3.6),stall4=(28.6,-.8),lake=(-15,39.2),lake2=(14,39.2),pier=(px(42),54),bench1=(-1.6,27.6),bench2=(3.4,27.9),lane_e=(15,14.0),lane_w=(-14,24.0),yard=(-3.4,9.3),mid=(.9,8.0),south=(-.4,-5),gateway=(1,-22),square_w=(-4.6,24.6),square_e=(5.2,20.6),hall=(-28.4,6.0),guild=(-29.4,1.4),market=(26,2.6),east=(27,16),west=(-27,-10),well=(25.4,-13.4),cross=(-12,-14))
Z.extra['stroll']=['mid','south','square_w','square_e','lane_e','lane_w','lake','lake2','pier','market','guild','hall','east','west','well','cross','gateway']
if __name__=='__main__':Z.bake(int(sys.argv[2]) if len(sys.argv)>2 else 3072,int(sys.argv[1]) if len(sys.argv)>1 else 40,15000,1.0)
