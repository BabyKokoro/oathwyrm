import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
import sys,time;sys.path[:0]=[(ROOT+'/hero'),(ROOT+'/game')]
from lib import *
import json,math
from mathutils.bvhtree import BVHTree
from PIL import Image
from export import GLB
OUT=(ROOT+'/game/out/')
SUN=Vector((.62,-.52,.80)).normalized();SUNC=np.array((1.0,.80,.58))*2.35;SKY=np.array((.50,.66,.92))*.95;GND=np.array((.34,.33,.22))*.55
MAT=['plaster','timber','plank','stone','roof','rock','flag','paint','glow','glass']
SC=dict(plaster=3,timber=1.2,plank=.9,stone=1.9,roof=2.1,rock=2.2,flag=3.2,paint=1,glow=1,glass=1)
class Mesh:
    def __init__(s):s.q=[];s.X=Matrix();s.r=random.Random(5)
    def quad(s,p,mat,tint=(1,1,1),uv=None,sub=0,nocast=False):
        p=[s.X@Vector(a) for a in p];n=(p[1]-p[0]).cross(p[-1]-p[0]);n=n.normalized() if n.length>1e-9 else Vector((0,0,1))
        if uv is None:
            u=(p[1]-p[0]);L=u.length or 1;u=u/L;w=n.cross(u);o=s.r.random()*3;k=SC[mat];uv=[(((a-p[0]).dot(u))/k+o,((a-p[0]).dot(w))/k+o*.7) for a in p]
        if sub and len(p)==4:
            a=max(1,math.ceil((p[1]-p[0]).length/sub));b=max(1,math.ceil((p[3]-p[0]).length/sub));bl=lambda c,i,j:(c[0]*(1-i)+c[1]*i)*(1-j)+(c[3]*(1-i)+c[2]*i)*j;U=[Vector(t) for t in uv]
            for i in range(a):
                for j in range(b):
                    c=[(i/a,j/b),((i+1)/a,j/b),((i+1)/a,(j+1)/b),(i/a,(j+1)/b)];s.q.append(([bl(p,*t) for t in c],[tuple(bl(U,*t)) for t in c],n,mat,tint,nocast))
        else:s.q.append((p,uv,n,mat,tint,nocast))
    def box(s,c,d,mat,rot=None,tint=(1,1,1),taper=1,sub=0,skip='',long=None):
        x,y,z=(a/2 for a in d);c=Vector(c);V=[]
        for k,q in((-z,1),(z,taper)):
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):v=Vector((i*x*q,j*y*q,k));V.append(c+(rot@v if rot else v))
        F=dict(b=(3,2,1,0),t=(4,5,6,7),f=(0,1,5,4),r=(1,2,6,5),k=(2,3,7,6),l=(3,0,4,7));up=long or ('z' if d[2]>=max(d[0],d[1]) else 'h')
        for k,q in F.items():
            if k in skip:continue
            p=[V[i] for i in q]
            if mat=='timber' and k in 'frkl' and up=='z':p=p[1:]+p[:1]   # grain along the length
            if mat=='timber' and k in 'bt' and d[1]>d[0]:p=p[1:]+p[:1]
            s.quad(p,mat,tint,sub=sub)
    def beam(s,a,b,w,mat='timber',t=None,tint=(1,1,1)):
        a,b=Vector(a),Vector(b);d=b-a;s.box((a+b)/2,(w,t or w,d.length),mat,d.to_track_quat('Z','Y').to_matrix() if abs(d.normalized().z)<.999 else None,tint,long='z')
    def cyl(s,rings,mat,n=10,tint=(1,1,1),cap=True):
        P=[[Vector((c[0]+r*math.cos(2*math.pi*i/n),c[1]+r*math.sin(2*math.pi*i/n),c[2])) for i in range(n)] for c,r in rings];k=SC[mat];v=0
        for a in range(len(P)-1):
            h=(P[a+1][0]-P[a][0]).length;cr=2*math.pi*max(rings[a][1],rings[a+1][1]);rep=max(1,round(cr/k))
            for i in range(n):
                j=(i+1)%n;s.quad([P[a][i],P[a][j],P[a+1][j],P[a+1][i]],mat,tint,[(i/n*rep,v),((i+1)/n*rep,v),((i+1)/n*rep,v+h/k),(i/n*rep,v+h/k)])
            v+=h/k
        if cap:s.quad(P[-1],mat,tint,[(p.x/k,p.y/k) for p in P[-1]])
def house(m,x,y,rz,z0,w=7,d=6,h1=2.7,h2=2.3,storeys=2,ov=.3,seed=1,door=0,sign=None):
    r=random.Random(seed);m.X=Matrix.Translation((x,y,z0))@Matrix.Rotation(rz,4,'Z');wt=(r.uniform(.92,1.05),r.uniform(.92,1.0),r.uniform(.86,.98));rt=(r.uniform(.9,1.08),)*3
    m.box((0,0,.25),(w+.2,d+.2,1.3),'stone',sub=.7,skip='b');m.box((0,0,.9+(h1-.9)/2),(w,d,h1-.9),'plaster',tint=wt,sub=.6,skip='bt');W,D=w,d;z=h1;walls=[(w,d,.9,h1)]
    if storeys==2:W,D=w+2*ov,d+2*ov;m.box((0,0,h1+h2/2),(W,D,h2),'plaster',tint=wt,sub=.6,skip='t');z=h1+h2;walls.append((W,D,h1,z))
    def win(cx,cz,fy,ax,sg,sc=1,sh=True):
        ww,wh=.85*sc,1.12*sc;q=lambda px,py,pz,dx,dy,dz,mt,**k:m.box((px,fy+py*sg,pz) if ax==0 else (fy+py*sg,px,pz),(dx,dy,dz) if ax==0 else (dy,dx,dz),mt,**k)
        lit=r.random()<.45;q(cx,.02,cz,ww,.05,wh,'glow' if lit else 'glass',tint=(.55,.33,.13) if lit else (.10,.14,.17))
        for i in(-1,1):q(cx+i*ww/2,.06,cz,.09,.14,wh+.14,'timber');q(cx,.06,cz+i*wh/2,ww+.14,.15,.09,'timber')
        q(cx,.06,cz,.04,.05,wh,'timber');q(cx,.06,cz+.1,ww,.05,.035,'timber')
        if sh:
            for i in(-1,1):q(cx+i*(ww/2+.26),.06,cz,.44,.06,wh+.05,'plank')
            if r.random()<.65:
                q(cx,.24,cz-wh/2-.16,ww+.05,.24,.18,'plank')
                for k in range(5):
                    u=(k-2)/2*.42*ww+r.uniform(-.03,.03);P0=m.X@(Vector((cx+u,fy+(.24+r.uniform(-.03,.05))*sg,cz-wh/2+.02)) if ax==0 else Vector((fy+(.24+r.uniform(-.03,.05))*sg,cx+u,cz-wh/2+.02)));nn=(m.X.to_3x3()@(Vector((0,sg,.6)) if ax==0 else Vector((sg,0,.6)))+Vector((r.gauss(0,.35),r.gauss(0,.35),0))).normalized();uu=nn.cross(Vector((0,0,1))).normalized();vv=uu.cross(nn);kk=r.uniform(.15,.2);m.leaf.append(([P0-uu*kk-vv*kk,P0+uu*kk-vv*kk,P0+uu*kk+vv*kk,P0-uu*kk+vv*kk],nn,'lit'))
                for k in range(11):
                    c=r.choice([(.60,.08,.11),(.62,.10,.14),(.80,.60,.15),(.82,.74,.68)]);q(cx+r.uniform(-.46,.46)*ww,.31+r.uniform(-.07,.09),cz-wh/2+r.uniform(-.02,.17),.05,.05,.05,'paint',tint=c,rot=Matrix.Rotation(r.random()*3,3,(1,1,.4)))
    for li,(a,c,za,zb) in enumerate(walls):
        for sx in(-1,1):
            for sy in(-1,1):m.box((sx*a/2,sy*c/2,(za+zb)/2),(.24,.24,zb-za),'timber')
        for ax,(ln,off) in enumerate(((a,c/2),(c,a/2))):
            for sg in(-1,1):
                P=lambda u,v,q:(u,sg*(off+q),v) if ax==0 else (sg*(off+q),u,v)
                for zz in(za+.08,zb-.1):m.beam(P(-ln/2,zz,0),P(ln/2,zz,0),.19)
                n=max(2,round(ln/1.75))
                for i in range(1,n):m.beam(P(-ln/2+ln*i/n,za,0),P(-ln/2+ln*i/n,zb,0),.16)
                for i in((0,n-1) if li==storeys-1 or ax else ()):
                    x0=-ln/2+ln*i/n;x1=x0+ln/n;q=(x0,x1) if i==0 else (x1,x0);m.beam(P(q[0],za+.1,.01),P(q[1],zb-.15,.01),.13)
        n=max(2,round(a/1.75));mid=(za+zb)/2+.05
        for i in range(n):
            cx=-a/2+a*(i+.5)/n
            if (li==0 and i==door) or (storeys==2 and li==1 and i in(0,n-1)):continue
            win(cx,mid if li else 1.78,-c/2,0,-1,1 if a/n>1.6 else .85)
        for sg in(-1,1):
            nn=max(2,round(c/1.75))
            for i in range(1,nn-1):win(-c/2+c*(i+.5)/nn,mid if li else 1.78,sg*a/2,1,sg,.9,False)
    if storeys==2:
        for i in range(round(w/.9)+1):m.box((-w/2+w*i/round(w/.9),0,h1-.08),(.14,D+.12,.16),'timber',skip='t')
    n=max(2,round(w/1.75));dx=-w/2+w*(door+.5)/n;m.box((dx,-d/2-.08,1.35),(1.08,.1,2.12),'plank')
    for k in(-1,1):m.box((dx+k*.62,-d/2-.12,1.4),(.17,.24,2.3),'timber');m.box((dx,-d/2-.145,1.35+k*.65),(1.0,.03,.09),'paint',tint=(.07,.07,.075))
    m.box((dx,-d/2-.12,2.53),(1.6,.28,.2),'timber');m.box((dx,-d/2-.45,.14),(1.5,.8,.3),'stone',skip='b');m.box((dx,-d/2-.85,.03),(1.8,.6,.2),'stone',skip='b')
    m.box((dx+1.0,-d/2-.25,2.25),(.05,.4,.05),'paint',tint=(.06,.06,.065));m.box((dx+1.0,-d/2-.42,2.0),(.18,.18,.28),'glow',tint=(1.0,.62,.28));m.box((dx+1.0,-d/2-.42,2.18),(.28,.28,.07),'paint',tint=(.06,.06,.065),taper=.4)
    if sign:
        sx_=dx-1.05;m.box((sx_,-d/2-.45,2.62),(.07,.9,.07),'timber');m.box((sx_,-d/2-.62,2.28),(.06,.62,.5),'plank');sign_shape(m,sign,sx_,-d/2-.62,2.28)
    pitch=1.12;rh=D/2*pitch
    for sx in(-1,1):
        X=sx*W/2;p=[(X,-D/2*sx,z),(X,D/2*sx,z),(X,0,z+rh)];m.quad(p,'plaster',wt);X=sx*(W/2+.05);m.beam((X,0,z),(X,0,z+rh-.1),.16);k=.33;m.beam((X,-D/2*(1-k),z+rh*k),(X,D/2*(1-k),z+rh*k),.15);m.beam((X,-D/2*.66,z+.05),(X,-.1,z+rh*.6),.12);m.beam((X,D/2*.66,z+.05),(X,.1,z+rh*.6),.12);win(0,z+rh*.17+.25,sx*W/2+sx*.05,1,sx,.6,False);X=sx*(W/2+.55)
        for sy in(-1,1):m.beam((X,sy*(D/2+.5),z-.5*pitch-.02),(X,0,z+rh+.02),.12,'timber',.26)
    e=.55;L=math.hypot(D/2+e,(D/2+e)*pitch);hx=W/2+.62
    for sy in(-1,1):
        a=[(-hx*sy*-1*-1,0,0)];top=z+rh+.12;bot=z-e*pitch+.12;yb=sy*(D/2+e);o=r.random();k=SC['roof']
        P=[(-hx,yb,bot),(hx,yb,bot),(hx,0,top),(-hx,0,top)] if sy<0 else [(hx,yb,bot),(-hx,yb,bot),(-hx,0,top),(hx,0,top)]
        uv=[(o,0),(o+2*hx/k,0),(o+2*hx/k,L/k),(o,L/k)];m.quad(P,'roof',rt,uv,sub=.75);Q=[(p[0],p[1],p[2]-.16) for p in P];m.quad([Q[1],Q[0],Q[3],Q[2]],'timber');m.quad([Q[0],Q[1],P[1],P[0]],'timber')
    for j in range(int(2*hx/.7)):m.box((-hx+.35+.7*j,0,z+rh+.16),(.68,.3,.13),'roof',taper=.8,skip='b',tint=(rt[0]*r.uniform(.8,1.1),)*3)
    cx=W*.27;m.box((cx,D*.16,z+rh*.85),(.8,.8,rh*1.1+.7),'stone',skip='b');m.box((cx,D*.16,z+rh*1.4+.42),(1.0,1.0,.16),'stone')
    for k in(-.2,.2):m.box((cx+k,D*.16,z+rh*1.4+.62),(.26,.26,.3),'roof',taper=.8)
    m.X=Matrix();return dict(t='box',x=x,y=y,hx=w/2+.32,hy=d/2+.32,r=rz)
def sign_shape(m,s,x,y,z):
    for sg in(-1,1):
        X=x+sg*.045;c=(.80,.66,.36)
        if s=='anvil':m.box((X,y,z+.05),(.02,.34,.10),'paint',tint=c);m.box((X,y,z-.07),(.02,.12,.14),'paint',tint=c);m.box((X,y,z-.15),(.02,.24,.05),'paint',tint=c)
        if s=='flask':m.box((X,y,z-.05),(.02,.24,.22),'paint',tint=(.30,.65,.50));m.box((X,y,z+.12),(.02,.08,.14),'paint',tint=c)
        if s=='bed':m.box((X,y,z-.05),(.02,.42,.10),'paint',tint=c);m.box((X,y+.18,z+.03),(.02,.06,.24),'paint',tint=c);m.box((X,y+.08,z+.04),(.02,.12,.08),'paint',tint=(.85,.82,.76))
class Zone:
    def __init__(s,name,h,path,b,seed=1):s.name=name;s.h=h;s.path=path;s.b=b;s.m=Mesh();s.col=[];s.trees=[];s.poi={};s.R=random.Random(seed);s.leaf=[];s.m.leaf=s.leaf;s.extra={};s.walk=None;s.far=None
    def barrel(s,x,y,k=1):
        z=s.h(x,y);s.m.cyl([((x,y,z+a*k),r*k) for a,r in((0,.27),(.14,.32),(.42,.35),(.70,.32),(.84,.27))],'plank',10)
        for a,r in((.16,.328),(.68,.328)):s.m.cyl([((x,y,z+(a-.025)*k),r*k+.006),((x,y,z+(a+.025)*k),r*k+.006)],'paint',10,(.09,.09,.095),False)
        s.circ(x,y,.38*k)
    def circ(s,x,y,r):s.col.append(dict(t='circle',x=x,y=y,r=r))
    def crate(s,x,y,k,rot,z=0,fr=None):
        q=Matrix.Rotation(rot,3,'Z');c=Vector((x,y,s.h(x,y)+z+k/2));s.m.box(c,(k*.95,k*.95,k*(.94 if not fr else .8)),'plank',q)
        for i in(-1,1):
            for j in(-1,1):s.m.box(c+q@Vector((i*k/2,j*k/2,0)),(.07,.07,k),'timber',q);s.m.box(c+q@Vector((0,i*k/2,j*k*.46)),(k,.06,.08),'timber',q);s.m.box(c+q@Vector((i*k/2,0,j*k*.46)),(.06,k,.08),'timber',q)
        if fr:
            for _ in range(22):s.m.box(c+q@Vector((s.R.uniform(-.4,.4)*k,s.R.uniform(-.4,.4)*k,k*.42+s.R.uniform(0,.06))),(.12,.12,.11),'paint',Matrix.Rotation(s.R.random()*3,3,'Z'),s.R.choice(fr),.7)
        if z==0:s.circ(x,y,k*.62)
    def lamp(s,x,y,sg):
        z=s.h(x,y);m=s.m;m.box((x,y,z+.15),(.4,.4,.5),'stone',taper=.8);m.box((x,y,z+1.5),(.13,.13,2.8),'timber');m.beam((x,y,z+2.75),(x+sg*.62,y,z+2.75),.09);m.beam((x,y,z+2.3),(x+sg*.42,y,z+2.72),.06);X=x+sg*.55;m.box((X,y,z+2.28),(.19,.19,.28),'glow',tint=(1.0,.64,.30));m.box((X,y,z+2.47),(.34,.34,.12),'paint',tint=(.06,.06,.065),taper=.3);m.box((X,y,z+2.12),(.25,.25,.05),'paint',tint=(.06,.06,.065));m.box((X,y,z+2.62),(.03,.03,.24),'paint',tint=(.06,.06,.065));s.circ(x,y,.28)
    def fence(s,p,q,rails=2):
        p,q=Vector(p),Vector(q);n=max(1,int((q-p).length/1.45))
        for i in range(n+1):c=p.lerp(q,i/n);s.m.box((c.x,c.y,s.h(c.x,c.y)+.45),(.12,.12,1.15+s.R.uniform(-.06,.06)),'timber',Matrix.Rotation(s.R.uniform(-.05,.05),3,'X'),skip='b')
        for h in(.4,.8)[:rails]:
            for i in range(n):a,c=p.lerp(q,i/n),p.lerp(q,(i+1)/n);s.m.beam((a.x,a.y,s.h(a.x,a.y)+h+s.R.uniform(-.03,.03)),(c.x,c.y,s.h(c.x,c.y)+h+s.R.uniform(-.03,.03)),.05,'timber',.11,(1.25,1.2,1.1))
        d=q-p;s.col.append(dict(t='box',x=(p.x+q.x)/2,y=(p.y+q.y)/2,hx=d.length/2+.1,hy=.14,r=math.atan2(d.y,d.x)))
    def rock(s,x,y,k):
        r=s.R;z=s.h(x,y)-.05;n=7;a0=r.random()*6;s.m.cyl([((x+r.gauss(0,.08)*k,y+r.gauss(0,.08)*k,z+k*a),k*b) for a,b in((0,1),(.38,1.02),(.72,.72),(.92,.32))],'rock',n)
        if k>.3:s.circ(x,y,k*.9)
    def tree(s,x,y,H,seed,cards=230,rcol=.42):
        r=random.Random(seed);z=s.h(x,y);tips=[]
        def grow(p,d,L,rad,lv):
            pts=[(p,rad)];n=4 if lv<2 else 3
            for i in range(n):d=(d+Vector((r.gauss(0,.16),r.gauss(0,.16),.05+r.gauss(0,.06)))).normalized();p=p+d*L/n;pts.append((p,rad*(1-.42*(i+1)/n)))
            if lv==0:pts.insert(0,(pts[0][0]-Vector((0,0,.3)),rad*1.7))
            if lv<3:s.limb(pts,9 if lv==0 else 6 if lv==1 else 4)
            if lv>=2:tips.extend(q for q,_ in pts[1:])
            if lv<3:
                for k in range(3 if lv else 5):
                    a=r.uniform(0,2*math.pi) if lv else k*2*math.pi/5+r.uniform(-.4,.4);o=d.orthogonal().normalized();o=Matrix.Rotation(a,3,d)@o;nd=(d*r.uniform(.5,.9)+o*r.uniform(.6,1.0)).normalized();grow(pts[-1][0] if k<2 or lv==0 else pts[-2][0],nd,L*r.uniform(.58,.76),pts[-1][1]*.72,lv+1)
        grow(Vector((x,y,z)),Vector((r.uniform(-.1,.1),0,1)),H*.34,H*.043,0);c=sum(tips,Vector())/len(tips);R0=max((q-c).length for q in tips)
        for i in range(cards):
            t=r.choice(tips)+Vector((r.gauss(0,.35),r.gauss(0,.35),r.gauss(0,.3)))*H/8.5;o=(t-c);n=(o.normalized()*1.1+Vector((r.gauss(0,.5),r.gauss(0,.5),r.gauss(.25,.4)))).normalized();u=n.cross(Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))).normalized();w=n.cross(u);k=r.uniform(.52,.82)*H/8.5;dep=min(1,o.length/(R0*.8));nn=(o.normalized()+Vector((0,0,.35))).normalized();l=max(0,nn.dot(SUN));col=(SUNC*(.10+.62*l*dep**1.5)+SKY*(.25+.45*dep*max(0,.5+.5*nn.z)))*(.55+.5*dep)*r.uniform(.85,1.1)*.62
            s.leaf.append(([t-u*k-w*k,t+u*k-w*k,t+u*k+w*k,t-u*k+w*k],nn,col))
        L=s.leaf[-cards:];C=[sum(q[0],Vector())/4 for q in L] # drop cards that float alone, away from the crown
        s.leaf[-cards:]=[q for q,a in zip(L,C) if sorted((a-b).length for b in C)[3]<.15*H]
        s.circ(x,y,rcol);s.trees.append((x,y,H))
    def limb(s,pts,n):
        P=[];u=None
        for k,(p,rad) in enumerate(pts):
            d=(pts[min(k+1,len(pts)-1)][0]-pts[max(k-1,0)][0]).normalized();u=d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized();w=d.cross(u);P.append([p+(u*math.cos(2*math.pi*i/n)+w*math.sin(2*math.pi*i/n))*rad for i in range(n)])
        for a in range(len(P)-1):
            for i in range(n):j=(i+1)%n;s.m.quad([P[a][i],P[a][j],P[a+1][j],P[a+1][i]],'timber',(1.05,.98,.88))
    def bake(s,lm=2048,spp=48,grass=9000,gridstep=.5):
        t0=time.time();q=s.m.q;x0,x1,y0,y1=s.b
        xs=np.arange(x0,x1+1e-6,gridstep);ys=np.arange(y0,y1+1e-6,gridstep);Hg=np.array([[s.h(x,y) for x in xs] for y in ys]);Pg=np.array([[s.path(x,y) for x in xs] for y in ys]);nx=len(xs);gv=[(x,y,Hg[j,i]) for j,y in enumerate(ys) for i,x in enumerate(xs)];gf=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(len(ys)-1) for i in range(nx-1)]
        V=list(gv);F=list(gf)
        for p,uv,n,mt,tn,nc in q:
            if nc:continue
            o=len(V);V+=[tuple(a) for a in p];F.append(tuple(range(o,o+len(p))))
        for k,(p,n,c) in enumerate(s.leaf):
            if k%2 or isinstance(c,str):continue
            cc=sum(p,Vector())/4;o=len(V);V+=[tuple(cc+(a-cc)*.74) for a in p];F.append((o,o+1,o+2,o+3))
        bv=BVHTree.FromPolygons(V,F);g=np.random.default_rng(3);D=[]
        for i in range(26):
            u=(i+.5)/26;ph=i*2.39996;ct=math.sqrt(1-u*.97);D.append((math.sqrt(1-ct*ct)*math.cos(ph),math.sqrt(1-ct*ct)*math.sin(ph),ct))
        def irr(P,n):
            t=n.orthogonal().normalized();b=n.cross(t);P=P+n*.02;c=np.zeros(3);l=n.dot(SUN)
            if l>0 and bv.ray_cast(P,SUN,60)[0] is None:c+=SUNC*l
            a=np.zeros(3)
            for x,y,z in D:
                d=t*x+b*y+n*z;h=bv.ray_cast(P,d,7)
                if h[0] is None:a+=SKY*(.55+.45*max(0,d.z)) if d.z>-.02 else GND*1.1
                else:a+=GND*.55+(SUNC*.10 if h[1].dot(SUN)>0 else 0)
            return (c+a/len(D))
        cache={};by={};CH=34.
        for p,uv,n,mt,tn,nc in q:
            cc=sum(p,Vector())/len(p);B=by.setdefault((mt,int((cc.x-x0)//CH),int((cc.y-y0)//CH)),dict(p=[],n=[],uv=[],c=[],i=[]));o=len(B['p'])
            for a,u in zip(p,uv):
                if mt=='glow':col=np.array(tn)*1.0
                else:
                    sp=a.lerp(cc,min(.45,.05/max(.06,(a-cc).length)));k=(round(sp.x,2),round(sp.y,2),round(sp.z,2),round(n.x,1),round(n.y,1),round(n.z,1))
                    if k not in cache:cache[k]=irr(sp,n)
                    col=cache[k]*np.array(tn)
                B['p'].append(tuple(a));B['n'].append(tuple(n));B['uv'].append((u[0],-u[1]));B['c'].append(col)
            for k in range(1,len(p)-1):B['i']+=[o,o+k,o+k+1]
        print(s.name,'verts',sum(len(b['p']) for b in by.values()),'tris',sum(len(b['i'])//3 for b in by.values())+len(s.leaf)*2,round(time.time()-t0,1),flush=True)
        # ground lightmap in Cycles
        reset();gm=rawmesh('g',gv,gf,simple('w',(1,1,1),(1,1,1),1,1,0,0),smooth=True);gm.data.materials.clear();n_=N('white');n_.set(Base_Color=(.8,.8,.8,1),Roughness=1,Specular_IOR_Level=0);gm.data.materials.append(n_.m);uvl=gm.data.uv_layers.new(name='uv');lu=np.zeros(len(gm.data.loops),int);gm.data.loops.foreach_get('vertex_index',lu);G=np.array(gv);UV=np.stack([(G[lu,0]-x0)/(x1-x0),(G[lu,1]-y0)/(y1-y0)],1);uvl.data.foreach_set('uv',UV.astype(np.float32).ravel())
        ng=len(gv);ov=[tuple(v) for v in V[ng:]];of=[[i-ng for i in f] for f in F[len(gf):]];me=bpy.data.meshes.new('o');me.from_pydata(ov,[],of);o_=link(bpy.data.objects.new('o',me));z_=N('grey');z_.set(Base_Color=(.35,.33,.27,1),Roughness=1);me.materials.append(z_.m)
        sc=bpy.context.scene;L=bpy.data.lights.new('s','SUN');L.angle=.02;L.energy=1;L.color=tuple(SUNC/SUNC.max());L.energy=float(SUNC.max())*1.0;lo=link(bpy.data.objects.new('s',L));lo.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler();w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*SKY/SKY.max(),1);w.node_tree.nodes['Background'].inputs[1].default_value=float(SKY.max())/math.pi*.95
        im=bpy.data.images.new('lm',lm,lm,float_buffer=True);im.colorspace_settings.name='Non-Color';tn=n_.a('ShaderNodeTexImage');tn.image=im;n_.t.nodes.active=tn;sc.render.engine='CYCLES';sc.cycles.samples=spp;sc.cycles.max_bounces=3;bpy.context.view_layer.objects.active=gm;gm.select_set(True);b_=sc.render.bake;b_.use_pass_color=False;b_.use_pass_direct=b_.use_pass_indirect=True;bpy.ops.object.bake(type='DIFFUSE',margin=4)
        a=np.array(im.pixels[:]).reshape(lm,lm,4)[::-1,:,:3];import cv2
        a=cv2.bilateralFilter(a.astype(np.float32),5,.12,2.0);ref=np.percentile(a[...,0],93);full=float((SUNC*SUN.z+SKY*.8)[0]);a=a*(full/ref);MX=3.2;enc=np.clip(a/MX,0,1)**(1/2.2);Image.fromarray((enc*255).astype(np.uint8)).save(OUT+f'light_{s.name}.jpg',quality=88);print('light',round(time.time()-t0,1),flush=True)
        # grass placement
        rg=np.random.default_rng(9);gr=[];tries=0
        while len(gr)<grass and tries<grass*12:
            tries+=1;x,y=rg.uniform(x0+1,x1-1),rg.uniform(y0+1,y1-1);pm=s.path(x,y)
            if pm>.30-.18*rg.random() or s.h(x,y)<-.5 or rg.random()<s.sparse(x,y):continue
            if any((c['t']=='circle' and c.get('r',0)<9 and (x-c['x'])**2+(y-c['y'])**2<(c['r']*.7)**2) or (c['t']=='box' and c['hy']>.5 and abs((x-c['x'])*math.cos(c['r'])+(y-c['y'])*math.sin(c['r']))<c['hx']-.1 and abs(-(x-c['x'])*math.sin(c['r'])+(y-c['y'])*math.cos(c['r']))<c['hy']-.1) for c in s.col):continue
            px=a[min(lm-1,int((1-(y-y0)/(y1-y0))*lm)),min(lm-1,int((x-x0)/(x1-x0)*lm))];gr.append((x,s.h(x,y)-.02,-y,rg.uniform(0,6.283),rg.uniform(.65,1.15)*(1-.35*max(0,pm)/.3),*(px*rg.uniform(.85,1.1))))
        np.array(gr,np.float32).tofile(OUT+f'grass_{s.name}.bin')
        # files
        E=GLB();j=E.j;top=[]
        def put(nm,B,k):
            c=np.array(B['c'])/MX;d=dict(p=np.array(B['p'],float),uv=np.stack([np.array(B['uv'])[:,0],1-np.array(B['uv'])[:,1]],1),c=np.clip(c,0,1)**(1/2),i=np.array(B['i']));j['materials'].append(dict(name=nm));top.append(len(j['nodes']));j['nodes'].append(dict(name=nm,mesh=E.mesh(nm,d,len(j['materials'])-1)))
        for k,(key,B) in enumerate(sorted(by.items())):put(f'{key[0]}_c{k}',B,0)
        LB={}
        if s.leaf:
            for p,n,c in s.leaf:
                cc=sum(p,Vector())/4;B=LB.setdefault((int((cc.x-x0)//CH),int((cc.y-y0)//CH)),dict(p=[],n=[],uv=[],c=[],i=[]))
                if isinstance(c,str):c=irr(sum(p,Vector())/4+n*.12,(n+Vector((0,0,.5))).normalized())*1.0
                o=len(B['p']);B['p']+=[tuple(x) for x in p];B['n']+=[tuple(n)]*4;B['uv']+=[(0,0),(1,0),(1,1),(0,1)];B['c']+=[c]*4;B['i']+=[o,o+1,o+2,o,o+2,o+3]
            for k,(_,B) in enumerate(sorted(LB.items())):put(f'leaves_c{k}',B,0)
        G=np.array(gv);gn=np.zeros_like(G);gn[:,2]=1;pc=np.repeat(Pg.ravel()[:,None],3,1)*MX
        put('ground',dict(p=G,n=gn,uv=np.stack([(G[:,0]-x0)/(x1-x0),1-(G[:,1]-y0)/(y1-y0)],1),c=np.full((len(G),3),MX),i=[k for f in gf for k in(f[0],f[1],f[2],f[0],f[2],f[3])]),0)
        M_=1024;mask=np.array([[s.path(x0+(i+.5)/M_*(x1-x0),y1-(j_+.5)/M_*(y1-y0)) for i in range(M_)] for j_ in range(M_)]);Image.fromarray((np.clip(mask,0,1)*255).astype(np.uint8)).save(OUT+f'path_{s.name}.jpg',quality=90)
        if s.far: # rough land outside the walls, so the view never ends in a hole
            st,R0=s.far['step'],s.far['reach'];xa=sorted(set(np.arange(x0-R0,x1+R0+1e-6,st).round(3))|{x0,x1});ya=sorted(set(np.arange(y0-R0,y1+R0+1e-6,st).round(3))|{y0,y1});B=dict(p=[],n=[],uv=[],c=[],i=[]);idx={};lit=(SUNC*SUN.z+SKY*.8)
            for q_,y in enumerate(ya):
                for r_,x in enumerate(xa):
                    idx[(r_,q_)]=len(B['p']);z=s.far['h'](x,y);e=st*.5;nn=Vector((s.far['h'](x-e,y)-s.far['h'](x+e,y),s.far['h'](x,y-e)-s.far['h'](x,y+e),2*e)).normalized();B['p'].append((x,y,z));B['uv'].append((x/3.7,y/3.7));B['c'].append((SUNC*max(0,nn.dot(SUN))+SKY*.8)*s.far['tint'](x,y))
            for q_ in range(len(ya)-1):
                for r_ in range(len(xa)-1):
                    if xa[r_]>=x0-1e-6 and xa[r_+1]<=x1+1e-6 and ya[q_]>=y0-1e-6 and ya[q_+1]<=y1+1e-6:continue
                    a_,b_,c_,d_=idx[(r_,q_)],idx[(r_+1,q_)],idx[(r_+1,q_+1)],idx[(r_,q_+1)];B['i']+=[a_,b_,c_,a_,c_,d_]
            put('meadow',B,0)
        j['scenes'][0]['nodes']=top;E.save(OUT+f'zone_{s.name}.glb')
        cl=[{k:(round(v,3) if isinstance(v,float) else v) for k,v in dict(c,z=-c['y'],r=(c['r'] if c['t']=='circle' else -c['r'])).items() if k!='y'} for c in s.col]
        Hw=Hg if s.walk is None else np.array([[s.walk(x,y) for x in xs] for y in ys])
        json.dump(dict(**s.extra,bounds=[x0,x1,-y1,-y0],step=gridstep,nx=nx,nz=len(ys),heights=[round(float(v),3) for v in Hw[::-1].ravel()],colliders=cl,poi={k:[round(v[0],2),round(-v[1],2)]+[float(x) for x in v[2:]] for k,v in s.poi.items()}),open(OUT+f'zone_{s.name}.json','w'),separators=(',',':'))
        print('grass',len(gr),round(time.time()-t0,1),flush=True)
    def sparse(s,x,y):return 0
