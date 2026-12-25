import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/hero',ROOT+'/town']
import sys,time;0
from lib import *
T0=time.time();reset();M=mats()
px=lambda y:1.1*math.sin(y*.13)
def gh(x,y):
    h=.35*noise.noise((x*.07,y*.07,0))+.05*noise.noise((x*.5,y*.5,3));d=pathd(x,y);h*=min(1,max(0,d)/3);
    s=max(0,min(1,(y-37)/7));return h*(1-s)-2.2*s*s*(3-2*s)
def pathd(x,y):
    return min(abs(x-px(y))-2.5,math.hypot(x-px(22),y-23)-7.2,abs(y-13.2-.05*x)-1.3 if x>0 else 99)
xs=np.concatenate([np.arange(-45,-14,.8),np.arange(-14,14,.22),np.arange(14,46,.8)]);ys=np.concatenate([np.arange(-14,30,.22),np.arange(30,46,.6)])
v=[(x,y,gh(x,y)) for y in ys for x in xs];w=len(xs);f=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(len(ys)-1) for i in range(w-1)]
g=rawmesh('ground',v,f,M['ground'],smooth=True);a=g.data.attributes.new('path','FLOAT','POINT');a.data.foreach_set('value',np.array([max(0,min(1,.5-pathd(p[0],p[1])*.45)) for p in v],np.float32))
rawmesh('water',[(-400,38,-.75),(400,38,-.75),(400,420,-.75),(-400,420,-.75)],[(0,1,2,3)],M['water'])
# mountains
gx=np.linspace(-420,420,170);gy=np.linspace(170,460,70);mv=[]
for y in gy:
    for x in gx:
        r=0;am=1;fr=.0075
        for o in range(6):r+=am*(1-abs(noise.noise((x*fr+5,y*fr+2,o*7))))**2;am*=.47;fr*=2.05
        e=min(1,(y-170)/110);c=.55+.45*min(1,abs(x-25)/150);mv.append((x,y,-4+(r-.75)*96*e*c))
rawmesh('mount',mv,[(j*170+i,j*170+i+1,(j+1)*170+i+1,(j+1)*170+i) for j in range(69) for i in range(169)],M['mount'],smooth=True)
KH=['plaster','timber','plank','stone','roof','glass','flower','flowery','leaf','darksteel','lamp']
def house(x,y,rz,w=7,d=6,h1=2.7,h2=2.3,storeys=2,ov=.3,seed=1,door=0,lx=0):
    r=random.Random(seed);b=B(M,KH);t=.2
    b.box((0,0,.25),(w+.2,d+.2,1.3),'stone');b.box((0,0,.9+(h1-.9)/2),(w,d,h1-.9),'plaster')
    W,D=w,d;z=h1;walls=[(w,d,.9,h1)]
    if storeys==2:W,D=w+2*ov,d+2*ov;b.box((0,0,h1+h2/2),(W,D,h2),'plaster');z=h1+h2;walls.append((W,D,h1,z))
    def win(cx,cz,fy,s,sc=1,sh=True):
        # s: transform (axis) 0 front/back sign fy ; 1 side
        ww,wh=.85*sc,1.15*sc
        def q(px_,py_,pz_,dx,dy,dz,m):
            b.box((px_,fy+py_*s[1],pz_) if s[0]==0 else (fy+py_*s[1],px_,pz_),(dx,dy,dz) if s[0]==0 else (dy,dx,dz),m)
        q(cx,.03,cz,ww,.06,wh,'glass')
        for i in(-1,1):q(cx+i*ww/2,.07,cz,.09,.16,wh+.16,'timber');q(cx,.07,cz+i*wh/2,ww+.16,.17,.1,'timber')
        q(cx,.07,cz,.045,.06,wh,'timber')
        for k in(-1,1):q(cx,.07,cz+k*wh*.17,ww,.06,.035,'timber')
        if sh:
            for i in(-1,1):
                for k in range(4):q(cx+i*(ww/2+.3-.17+k*.115),.06,cz,.108,.05,wh+.05,'plank')
                for k in(-1,1):q(cx+i*(ww/2+.3),.1,cz+k*wh*.32,.46,.03,.07,'timber')
        if sc>=1 and sh and r.random()<.75:
            q(cx,.24,cz-wh/2-.16,ww+.1,.26,.2,'plank')
            for k in range(70):
                p=(cx+r.uniform(-.48,.48)*ww,.24+r.uniform(-.13,.15),cz-wh/2-.04+r.uniform(0,.2));m=r.choice(['leaf','leaf','flower','flowery'] if seed%2 else ['leaf','leaf','flower']);q(*p,.07,.07,.06,m)
    for li,(a,c,z0,z1) in enumerate(walls):
        for sx in(-1,1):
            for sy in(-1,1):b.box((sx*a/2,sy*c/2,(z0+z1)/2),(.24,.24,z1-z0),'timber')
        for sy in(-1,1):
            for zz in(z0+.08,z1-.1):b.box((0,sy*c/2,zz),(a+.2,.2,.2),'timber')
            n=max(2,round(a/1.75))
            for i in range(1,n):b.box((-a/2+a*i/n,sy*c/2,(z0+z1)/2),(.16,.15,z1-z0),'timber')
            for i in(0,n-1):
                x0=-a/2+a*i/n;x1=x0+a/n;q=(x0,x1) if i==0 else (x1,x0)
                if li==storeys-1:b.beam((q[0],sy*(c/2+.02),z0+.1),(q[1],sy*(c/2+.02),z1-.15),.13,'timber')
        for sx in(-1,1):
            for zz in(z0+.08,z1-.1):b.box((sx*a/2,0,zz),(.2,c+.2,.2),'timber')
            n=max(2,round(c/1.75))
            for i in range(1,n):b.box((sx*a/2,-c/2+c*i/n,(z0+z1)/2),(.15,.16,z1-z0),'timber')
            for i in(0,n-1):
                y0=-c/2+c*i/n;y1=y0+c/n;q=(y0,y1) if i==0 else (y1,y0);b.beam((sx*(a/2+.02),q[0],z0+.1),(sx*(a/2+.02),q[1],z1-.15),.12,'timber')
        n=max(2,round(a/1.75));mid=(z0+z1)/2+.05
        for i in range(n):
            cx=-a/2+a*(i+.5)/n
            if li==0 and i==door:continue
            if storeys==2 and li==1 and i in(0,n-1):continue
            win(cx,mid if li else 1.75,-c/2,(0,-1),1 if a/n>1.6 else .85)
        for sx in(-1,1):
            nn=max(2,round(c/1.75))
            for i in range(1,nn-1):win(-c/2+c*(i+.5)/nn,mid if li else 1.75,sx*a/2,(1,sx),.9,sh=False)
    if storeys==2:
        n=round(w/.8)
        for i in range(n+1):b.box((-w/2+w*i/n,0,h1-.08),(.14,D+.12,.16),'timber')
    # door
    n=max(2,round(w/1.75));dx=-w/2+w*(door+.5)/n
    for k in range(6):b.box((dx-.45+k*.18,-d/2-.1,1.35),(.17,.08,2.1),'plank')
    for k in(-1,1):b.box((dx+k*.62,-d/2-.12,1.4),(.17,.24,2.3),'timber');b.box((dx,-d/2-.16,1.35+k*.65),(1.05,.03,.09),'darksteel')
    b.box((dx,-d/2-.12,2.53),(1.6,.28,.2),'timber');b.box((dx,-d/2-.45,.14),(1.5,.8,.3),'stone');b.box((dx,-d/2-.85,.03),(1.8,.6,.2),'stone')
    b.box((dx+1.0,-d/2-.25,2.25),(.05,.4,.05),'darksteel');b.box((dx+1.0,-d/2-.42,2.0),(.18,.18,.28),'lamp');b.box((dx+1.0,-d/2-.42,2.18),(.26,.26,.06),'darksteel',taper=.4)
    # gable walls + roof ; ridge along X
    pitch=1.12;rh=D/2*pitch+.0
    for sx in(-1,1):
        X=sx*W/2;b.add([(X-.08,-D/2,z),(X-.08,D/2,z),(X-.08,0,z+rh),(X+.08,-D/2,z),(X+.08,D/2,z),(X+.08,0,z+rh)],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'plaster')
        X=sx*(W/2+.09);b.beam((X,0,z),(X,0,z+rh-.1),.16,'timber')
        for k in(.33,):b.beam((X,-D/2*(1-k),z+rh*k),(X,D/2*(1-k),z+rh*k),.15,'timber');b.beam((X,-D/2*.66,z+.05),(X,-.1,z+rh*.6),.12,'timber');b.beam((X,D/2*.66,z+.05),(X,.1,z+rh*.6),.12,'timber')
        win(0,z+rh*.17+.25,sx*W/2+sx*.08,(1,sx),.6,sh=False)
        X=sx*(W/2+.55)
        for sy in(-1,1):b.beam((X,sy*(D/2+.5),z-.5*pitch-.02),(X,0,z+rh+.02),.12,'timber',.26)
    L=math.hypot(D/2+.55,(D/2+.55)*pitch);ang=math.atan(pitch);tw,tl=.27,.34;nr=int(L/tl)+1;nc=int((W+1.2)/tw)
    for sy in(-1,1):
        rot=Matrix.Rotation(-sy*ang,3,'X');dn=Vector((0,sy*math.cos(ang),-math.sin(ang)));up=Vector((0,sy*math.sin(ang),math.cos(ang)))
        mid=Vector((0,0,z+rh))+dn*L/2;b.box(mid+up*.0,(W+1.1,L,.08),'timber',rot)
        for i in range(nr):
            for j in range(nc):
                if r.random()<.006:continue
                p=Vector((-W/2-.6+tw*(j+.5+(i%2)*.5-.25),0,z+rh))+dn*(tl*(i+.5))+up*(.085+r.uniform(-.006,.012));rr=Matrix.Rotation(-sy*(ang-.075)+r.uniform(-.015,.015),3,'X')@Matrix.Rotation(r.uniform(-.03,.03),3,'Z')
                b.box(p,(tw*.95,tl*1.22,.035),'roof',rr,tint=min(1,max(0,r.gauss(.5,.22))))
    for j in range(int((W+1.2)/.36)):b.box((-W/2-.55+.36*(j+.5),0,z+rh+.12),(.38,.3,.12),'roof',taper=.75,tint=r.random())
    cx=W*.27;b.box((cx,D*.16,z+rh*.85),(.8,.8,rh*1.1+.7),'stone');b.box((cx,D*.16,z+rh*1.4+.42),(1.0,1.0,.16),'stone')
    for k in(-.2,.2):b.box((cx+k,D*.16,z+rh*1.4+.62),(.26,.26,.3),'roof',taper=.8)
    o=b.obj('house',.012);o.matrix_world=Matrix.Translation((x,y,gh(x,y)-.1))@Matrix.Rotation(rz,4,'Z');return o
r90=math.pi/2
house(-9.6,2.2,r90+.06,7.4,6,seed=1,door=1);house(-10.2,11.8,r90-.08,6.6,6.2,storeys=1,h1=2.9,seed=2,door=2)
house(-10.8,21.5,r90-.35,7.2,6.4,seed=3,door=1);house(10.2,6.0,-r90+.05,7,6,seed=4,door=2,storeys=2)
house(11.6,19,-r90+.3,7.6,6.2,seed=5,door=1);house(-6.2,33.0,.45,6.8,5.4,storeys=1,h1=2.8,seed=6,door=1)
house(19,28,-.7,7,6,seed=8,door=1);house(-19.5,14,r90,7,6,seed=9,door=1)
print('houses',time.time()-T0)
# oath stone
b=B(M,['rock','rune','stone'])
cx,cy=px(22),23.5;G=gh(cx,cy)
for i,(rad,z) in enumerate(((3.3,.18),(2.7,.42),(2.1,.66))):b.loft([((cx,cy,G+z-.3),rad,rad),((cx,cy,G+z-.02),rad,rad),((cx,cy,G+z),rad-.04,rad-.04)],'stone',28,smooth=False)
b.obj('steps',.03)
n=22;m=60;vs=[]
for k in range(m):
    t=k/(m-1);z=G+.6+6.6*t;rx=(1.15-.42*t)*(1-max(0,t-.86)**1.3*5.5);ry=.62*(1-.4*t)*(1-max(0,t-.86)**1.3*5.5)
    for i in range(n*2):
        a=math.pi*i/n;p=Vector((math.copysign(abs(math.cos(a))**.62,math.cos(a))*rx,math.copysign(abs(math.sin(a))**.62,math.sin(a))*ry,z));q=.16*noise.noise(p*1.1)+.07*noise.noise(p*3)
        vs.append((cx+p.x*(1+q)+.25*t,cy+p.y*(1+q*1.2),z+.12*noise.noise(p*2)))
N2=2*n;rawmesh('oath',vs,[(k*N2+i,k*N2+(i+1)%N2,(k+1)*N2+(i+1)%N2,(k+1)*N2+i) for k in range(m-1) for i in range(N2)],M['rock'],smooth=True)
b=B(M,['rune']);fy=cy-.8
S=[((0,.0),(.17,.3)),((.17,.3),(0,.6)),((0,.6),(-.17,.3)),((-.17,.3),(0,0)),((0,.75),(0,1.2))]+[((.34*math.sin(k*.44+.5),1.62-.34*math.cos(k*.44+.5)),(.34*math.sin(k*.44+.95),1.62-.34*math.cos(k*.44+.95))) for k in range(12)]+[((0,1.45),(0,1.8)),((-.2,2.25),(0,2.5)),((0,2.5),(.2,2.25)),((-.2,2.6),(0,2.85)),((0,2.85),(.2,2.6)),((0,3.05),(0,3.55))]
for p,q in S:
    f=lambda u:(cx+u[0]*.95+.06*u[1],fy+.055*u[1],G+1.55+u[1]);b.beam(f(p),f(q),.055,'rune',.12)
b.obj('runes')
# trees
def tree(x,y,H,seed,leaves=22000,spread=1.0):
    r=random.Random(seed);b=B(M,['bark']);tips=[]
    def grow(p,d,L,rad,lv):
        pts=[p];rs=[rad];n=5
        for i in range(n):
            d=(d+Vector((r.gauss(0,.16),r.gauss(0,.16),.05+r.gauss(0,.06)))).normalized();p=p+d*L/n;pts.append(p);rs.append(rad*(1-.42*(i+1)/n))
        if lv==0:pts.insert(0,pts[0]-Vector((0,0,.4)));rs.insert(0,rad*1.7);rs[1]*=1.15
        b.tube(pts,rs,'bark',10 if lv<2 else 6)
        if lv>=2:tips.extend(pts[2:])
        if lv<4:
            for k in range(3 if lv else 5):
                a=r.uniform(0,2*math.pi) if lv else k*2*math.pi/5+r.uniform(-.4,.4);o=d.orthogonal().normalized();o=Matrix.Rotation(a,3,d)@o;nd=(d*r.uniform(.5,.9)+o*r.uniform(.6,1.0)*spread).normalized();grow(pts[-1] if k<2 or lv==0 else pts[-3],nd,L*r.uniform(.58,.76),rs[-1]*.72,lv+1)
    grow(Vector((x,y,gh(x,y))),Vector((r.uniform(-.1,.1),0,1)),H*.33,H*.045,0);b.obj('trunk')
    t=np.array([tuple(p) for p in tips]);c=t[NP.integers(0,len(t),leaves)]+NP.normal(0,.3,(leaves,3))*H/9
    n=NP.normal(0,1,(leaves,3));n[:,2]+=.9;n/=np.linalg.norm(n,axis=1)[:,None];u=np.cross(n,NP.normal(0,1,(leaves,3)));u/=np.linalg.norm(u,axis=1)[:,None];w=np.cross(n,u);s=NP.uniform(.042,.075,(leaves,1))*H/8.5
    V=np.stack([c-u*s*1.4,c+w*s*.7-u*s*.2,c+u*s*1.4,c-w*s*.7-u*s*.2],1).reshape(-1,3);rawmesh('leaves',V,np.arange(leaves*4).reshape(-1,4),M['leaf'],np.repeat(np.clip(NP.normal(.42,.22,leaves),0,1),4))
tree(6.9,1.4,8.6,3,95000,1.15);tree(-16,25,9,5,45000);tree(9.5,29.5,8,9,50000);tree(16,10.5,9.5,12,45000);tree(-14.5,6.8,9,14);tree(-14,-6,9,15,16000);tree(27,20,10,21,14000);tree(-27,24,11,22,14000)
# far shore forest
for i in range(16):tree(-95+i*12.5+R.uniform(-4,4),165+R.uniform(-6,14),R.uniform(17,25),40+i%4,2600) if False else None
print('trees',time.time()-T0)
# grass
def grass(n,xr,yr,h0,h1,wid,lim=.25):
    x=NP.uniform(*xr,n);y=NP.uniform(*yr,n);d=np.array([pathd(a,b) for a,b in zip(x,y)]);k=(d>lim-NP.random(n)**3*1.1)&(y<38);x,y=x[k],y[k]
    cl=np.array([noise.noise((a*.6,b*.6,9)) for a,b in zip(x,y)]);z=np.array([gh(a,b) for a,b in zip(x,y)]);n=len(x);h=NP.uniform(h0,h1,n)*(1+.7*cl);a=NP.uniform(0,6.283,n);l=NP.uniform(.1,.55,n)*h;w=wid*NP.uniform(.6,1.2,n)
    dx,dy=np.cos(a),np.sin(a);sx,sy=-dy*w,dx*w;P=np.stack([x,y,z-.02],1);U=np.stack([sx,sy,0*sx],1);D=np.stack([dx*l,dy*l,0*l],1);Z=np.stack([0*h,0*h,h],1)
    V=np.stack([P-U,P+U,P+D*.35+Z*.55-U*.75,P+D*.35+Z*.55+U*.75,P+D+Z*.95],1).reshape(-1,3);b=np.arange(n)[:,None]*5
    F=np.concatenate([b+[0,1,3],b+[0,3,2],b+[2,3,4]]);t=np.repeat(np.clip(NP.normal(.42,.2,n)+cl*.3,0,1),5);t[2::5]+=.1;t[4::5]+=.25;rawmesh('grass',V,F,M['grass'],t)
grass(170000,(-9,9),(-9,8),.09,.27,.006);grass(120000,(-14,14),(6,36),.12,.3,.011);grass(50000,(-34,34),(0,38),.15,.36,.02)
# flowers
b=B(M,['flower','flowery','leaf'])
for i in range(420):
    x,y=R.uniform(-8,8),R.uniform(-6,18)
    if .3<pathd(x,y)<2.6 and noise.noise((x*.5,y*.5,1))>.05:
        z=gh(x,y);h=R.uniform(.16,.3);b.beam((x,y,z),(x+.02,y,z+h),.008,'leaf');b.box((x+.02,y,z+h),(.055,.055,.03),R.choice(['flower','flowery']),taper=.5)
b.obj('flowers')
# props
b=B(M,['plank','darksteel','timber','stone','lamp','ochre','cream','flower','flowery','rock'])
def barrel(x,y,s=1):
    z=gh(x,y);b.loft([((x,y,z+h*s),r_*s,r_*s) for h,r_ in((0,.27),(.12,.31),(.42,.35),(.72,.31),(.84,.27))],'plank',18)
    for h,r_ in((.14,.325),(.3,.35),(.55,.35),(.7,.325)):b.loft([((x,y,z+(h-.02)*s),r_*s+.004,r_*s+.004),((x,y,z+(h+.02)*s),r_*s+.004,r_*s+.004)],'darksteel',18)
def crate(x,y,s,rot,z=0,fr=None):
    q=Matrix.Rotation(rot,3,'Z');c=Vector((x,y,gh(x,y)+z+s/2));b.box(c,(s*.94,s*.94,s*(.94 if not fr else .8)),'plank',q)
    for i in(-1,1):
        for j in(-1,1):
            b.box(c+q@Vector((i*s/2,j*s/2,0)),(.07,.07,s),'timber',q);b.box(c+q@Vector((0,i*s/2,j*s*.46)),(s,.06,.08),'timber',q);b.box(c+q@Vector((i*s/2,0,j*s*.46)),(.06,s,.08),'timber',q)
    if fr:
        for k in range(38):b.box(c+q@Vector((R.uniform(-.4,.4)*s,R.uniform(-.4,.4)*s,s*.42+R.uniform(0,.08))),(.1,.1,.09),fr,Matrix.Rotation(R.random()*3,3,'Z'),taper=.7)
barrel(-5.9,-.3);barrel(-6.1,.5,.95);crate(-5.6,5.9,.75,.2);crate(-5.75,6.75,.62,-.3);crate(-5.65,6.0,.5,.6,.75);barrel(6.3,8.6);crate(6.2,3.6,.7,.15,fr='flower');crate(6.35,4.45,.7,-.05,fr='flowery');barrel(6.2,2.7,.9)
def lamp(x,y,s):
    z=gh(x,y);b.box((x,y,z+.15),(.4,.4,.5),'stone',taper=.8);b.box((x,y,z+1.5),(.13,.13,2.8),'timber');b.beam((x,y,z+2.75),(x+s*.62,y,z+2.75),.09,'timber');b.beam((x,y,z+2.3),(x+s*.42,y,z+2.72),.06,'timber');X=x+s*.55;b.box((X,y,z+2.58),(.02,.02,.3),'darksteel');b.box((X,y,z+2.28),(.19,.19,.28),'lamp');b.box((X,y,z+2.47),(.32,.32,.12),'darksteel',taper=.3);b.box((X,y,z+2.12),(.25,.25,.05),'darksteel')
    for i in(-1,1):
        for j in(-1,1):b.box((X+i*.1,y+j*.1,z+2.28),(.02,.02,.32),'darksteel')
lamp(-3.5,3.4,1);lamp(4.4,10.4,-1);lamp(-2.2,16.2,1)
def fence(p,q):
    p,q=Vector(p),Vector(q);n=int((q-p).length/1.35)
    for i in range(n+1):
        c=p.lerp(q,i/n);z=gh(c.x,c.y);b.box((c.x,c.y,z+.45),(.12,.12,1.15+R.uniform(-.06,.06)),'timber',Matrix.Rotation(R.uniform(-.05,.05),3,'X'))
    for h in(.4,.8):
        for i in range(n):a,c=p.lerp(q,i/n),p.lerp(q,(i+1)/n);b.beam((a.x,a.y,gh(a.x,a.y)+h+R.uniform(-.03,.03)),(c.x,c.y,gh(c.x,c.y)+h+R.uniform(-.03,.03)),.06,'plank',.11)
fence((4.3,-6.5),(4.2,-.5));fence((-4.6,-7),(-4.4,-3.2));fence((-22,36),(-2,36.6));fence((4,36.6),(24,35.5))
# low wall
for i in range(9):
    for k in range(3):b.box((5.0+i*.52+(k%2)*.2,10.95+R.uniform(-.03,.03),gh(6,11)+.12+k*.25),(.5,.42,.24),'stone',Matrix.Rotation(R.uniform(-.06,.06),3,'Z'))
# market stall
X,Y=6.0,16.0;Z=gh(X,Y)
for i in(-1,1):
    for j in(-1,1):b.box((X+i*.8,Y+j*1.3,Z+1.15+(.2 if i>0 else 0)),(.1,.1,2.3+(.4 if i>0 else 0)),'timber')
b.box((X-.2,Y,Z+.85),(1.3,2.7,.1),'plank')
for k in range(9):b.box((X,Y-1.4+k*.35,Z+2.5),(2.1,.35,.03),'cream' if k%2 else 'ochre',Matrix.Rotation(-.2,3,'Y'))
for k in range(120):b.box((X-.3+R.uniform(-.4,.4),Y+R.uniform(-1.2,1.2),Z+.95+R.uniform(0,.05)),(.12,.12,.1),R.choice(['flower','flowery','ochre']),taper=.7)
b.obj('props',.008)
b=B(M,['rock'])
for i in range(70):
    x,y=R.uniform(-9,9),R.uniform(-8,34)
    if .1<pathd(x,y)<1.2:
        s=R.uniform(.06,.24);b.loft([((x+R.gauss(0,.1)*s,y,gh(x,y)-.05+s*h),s*q*R.uniform(.85,1.15),s*q*R.uniform(.7,1.1),2.6) for h,q in((0,1),(.4,1.05),(.8,.75),(1,.3))],'rock',9,smooth=False)
b.obj('rocks',0,1)
import os
from knights import *
G_=(.03,.105,.07);B_=(.028,.055,.15);W_=(.16,.022,.04)
def trio(a,b,c):
    knight(M,a[:2],a[2],gh(*a[:2]),MALE,G_,'tan','chestnut',0,'longsword',.8,'A');knight(M,b[:2],b[2],gh(*b[:2]),MALE,B_,'brown','black',2,'hammer',-.8,'B',beard=.03,bulk=1.1);knight(M,c[:2],c[2],gh(*c[:2]),FEMALE,W_,'light','crimson',1,'longsword',.7,'C',bulk=.92)
if os.environ.get('CAM')=='2':
    trio((-1.7,14.2,-.22),(3.3,18.6,.75),(-4.6,18.6,-.75));CP=(-.95,8.4,2.6);CT=(.75,24,2.0)
else:
    trio((px(-2.6)-.15,-2.7,.02),(px(1.8)-2.5,2.2,-.12),(px(1.6)+1.7,1.6,.1));CP=(px(-2.6)+.6,-7.4,2.5);CT=(px(3)+.2,4,1.5)
print('built',time.time()-T0,'tris',sum(len(o.data.polygons)*(2 if o.name[:5]!='grass' else 1) for o in bpy.data.objects if o.type=='MESH'))
# light/world/camera
sc=bpy.context.scene;L=bpy.data.lights.new('sun','SUN');L.energy=5.2;L.angle=.012;L.color=(1,.83,.62);o=link(bpy.data.objects.new('sun',L));o.rotation_euler=(math.radians(53),0,math.radians(47))
w=bpy.data.worlds.new('w');sc.world=w
try:w.use_nodes=True
except:pass
t=w.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputWorld');bg=t.nodes.new('ShaderNodeBackground');t.links.new(bg.outputs[0],out.inputs[0]);bg.inputs[1].default_value=1.0
tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sp.inputs[0]);r=t.nodes.new('ShaderNodeValToRGB');t.links.new(sp.outputs[2],r.inputs[0])
e=r.color_ramp.elements;e[0].position=0;e[0].color=(.78,.8,.78,1);e[1].position=.55;e[1].color=(.13,.3,.62,1);q=e.new(.14);q.color=(.42,.6,.8,1)
mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.5,1.5,5.2);t.links.new(tc.outputs['Generated'],mp.inputs[0]);nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.1;nz.inputs['Detail'].default_value=10;nz.inputs['Roughness'].default_value=.6;t.links.new(mp.outputs[0],nz.inputs['Vector'])
cr=t.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.5;cr.color_ramp.elements[1].position=.68;t.links.new(nz.outputs[0],cr.inputs[0]);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';t.links.new(cr.outputs[0],mx.inputs[0]);t.links.new(r.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(1.05,1.0,.93,1);t.links.new(mx.outputs[2],bg.inputs[0])
c=bpy.data.cameras.new('c');c.lens=25;c.clip_end=1500;co=link(bpy.data.objects.new('c',c));co.location=CP;co.rotation_euler=(Vector(CT)-co.location).to_track_quat('-Z','Y').to_euler();sc.camera=co
s=int(os.environ.get('SPP','12'));pc=int(os.environ.get('PC','50'))
sc.render.engine='CYCLES';cy_=sc.cycles;cy_.device='CPU';cy_.samples=s;cy_.use_adaptive_sampling=True;cy_.adaptive_threshold=.03;cy_.use_denoising=True;cy_.max_bounces=5;cy_.diffuse_bounces=3;cy_.transmission_bounces=2;cy_.caustics_reflective=False;cy_.caustics_refractive=False
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1280,720,pc
sc.view_settings.view_transform='AgX'
try:sc.view_settings.look='AgX - Medium High Contrast'
except Exception as x:print(x)
sc.view_settings.exposure=float(os.environ.get('EXP','.35'));sc.render.filepath=os.environ.get('OUT',ROOT+'/town/t.png');bpy.ops.render.render(write_still=True);print('done',time.time()-T0)
