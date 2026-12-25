import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
import numpy as np,math
from PIL import Image
from scipy.spatial import cKDTree
OUT=(ROOT+'/game/out/');g=np.random.default_rng(11)
def fbm(S,lo=2,beta=1.6,seed=0,ax=1.,ay=1.):
    r=np.random.default_rng(seed);f=np.fft.fftfreq(S)*S;kx,ky=np.meshgrid(f*ax,f*ay);k=np.hypot(kx,ky);a=np.where(k>=lo,1/np.maximum(k,1e-3)**beta,0);n=np.fft.ifft2(np.fft.fft2(r.normal(size=(S,S)))*a).real;n-=n.min();return n/n.max()
def norm(x):return (x-x.mean())/x.std()
def ramp(t,st):
    t=np.clip(t,0,1);p=[a for a,_ in st];return np.stack([np.interp(t,p,[c[i] for _,c in st]) for i in range(3)],-1)
def ss(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def emboss(h,k):return 1+k*((np.roll(h,1,1)-np.roll(h,-1,1))*.7+(np.roll(h,1,0)-np.roll(h,-1,0))*-.9)
def cavity(h,s):
    f=np.fft.fftfreq(len(h));k=np.hypot(*np.meshgrid(f,f));b=np.fft.ifft2(np.fft.fft2(h)*np.exp(-(k*s)**2*20)).real;return h-b
def save(c,n,q=86):Image.fromarray((np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)).save(OUT+n+'.jpg',quality=q)
def vor(S,n,warp=0,sx=1.,sy=1.,seed=1,relax=2):
    r=np.random.default_rng(seed);p=r.random((n,2));y,x=np.mgrid[0:S,0:S]/S;q=np.stack([x,y],-1).reshape(-1,2)
    tr=lambda P:np.concatenate([(P+np.array([i,j]))*np.array([sx,sy]) for i in(-1,0,1) for j in(-1,0,1)])
    for _ in range(relax):
        i=cKDTree(tr(p)).query(q[::7]*np.array([sx,sy]))[1];sh=np.repeat(np.array([[a,b] for a in(-1,0,1) for b in(-1,0,1)]),n,0);full=np.concatenate([p+np.array([a,b]) for a in(-1,0,1) for b in(-1,0,1)]);c=np.zeros((n,2));m=np.zeros(n);d=q[::7]-sh[i];np.add.at(c,i%n,d);np.add.at(m,i%n,1);p=(c/np.maximum(m,1)[:,None])%1
    if warp:q=q+warp*np.stack([fbm(S,3,1.8,seed+5)-.5,fbm(S,3,1.8,seed+6)-.5],-1).reshape(-1,2)
    P=tr(p);d,i=cKDTree(P).query(q*np.array([sx,sy]),k=3);a,b=P[i[:,0]],P[i[:,1]];w=q*np.array([sx,sy]);e=lambda b:np.abs(((a+b)/2-w)*(b-a)).sum(1) if 0 else (((a+b)/2-w)*(b-a)).sum(1)/np.linalg.norm(b-a,axis=1)
    ed=np.minimum(e(b),e(P[i[:,2]]));return ed.reshape(S,S),(i[:,0]%n).reshape(S,S)
def main():
    S=1024
    ed,c=vor(S,34,.05,seed=3);m=ss(ed,.006,.020);f=fbm(S,8,1.1,1);l=fbm(S,2,1.7,2);hv=g.random(34)[c];h=m*(.75+.12*hv)+.10*f
    st=ramp(hv,[(0,(.20,.185,.155)),(.5,(.30,.275,.23)),(1,(.40,.37,.315))])*(.62+.72*f)[...,None];mo=ss(l,.52,.72)[...,None]*.5;st=st*(1-mo)+np.array((.10,.135,.045))*mo
    gap=ramp(f,[(.3,(.06,.05,.03)),(.6,(.085,.10,.035)),(.8,(.10,.135,.04))]);col=gap*(1-m[...,None])+st*m[...,None];save(col*np.clip(emboss(h,2.6),.45,1.7)[...,None]*1.12,'flag')
    f=fbm(S,14,.75,5);l=fbm(S,2,1.5,6);s2=fbm(S,30,.35,7,1,.25);col=ramp(.55*norm(s2)*.18+.5+.12*norm(f)+.10*norm(l),[(.1,(.035,.055,.012)),(.45,(.085,.125,.027)),(.7,(.14,.175,.042)),(1,(.22,.22,.075))]);save(col*np.clip(emboss(s2,1.2),.6,1.5)[...,None],'grass')
    S=512
    ed,c=vor(S,30,.03,1,1.6,seed=8);m=ss(ed,.008,.028);f=fbm(S,8,1.1,9);hv=g.random(30)[c];l=fbm(S,2,1.7,10);st=ramp(hv,[(0,(.19,.175,.15)),(1,(.42,.39,.33))])*(.62+.7*f)[...,None];mo=ss(l,.55,.75)[...,None]*.45;st=st*(1-mo)+np.array((.095,.13,.045))*mo;col=np.array((.105,.095,.075))*(1-m[...,None])+st*m[...,None];save(col*np.clip(emboss(m*.8+.12*f,2.2),.45,1.7)[...,None],'stone')
    # roof: 8 columns x 6 rows, staggered
    y,x=np.mgrid[0:S,0:S]/S;R,C=6,8;ro=np.floor(y*R);fy=y*R-ro;cx=x*C+(ro%2)*.5;co=np.floor(cx)%C;fx=cx-np.floor(cx);t=g.random((R,C))[ro.astype(int),co.astype(int)];f=fbm(S,7,1.2,12);l=fbm(S,2,1.7,13);gx=ss(np.minimum(fx,1-fx),.0,.05);rnd=ss(fy,.0,.06);h=(1-fy)*0+fy*.55+gx*.25
    col=ramp(t,[(0,(.20,.070,.042)),(.5,(.33,.120,.066)),(1,(.44,.19,.105))])*(.62+.7*f)[...,None];mo=ss(l,.58,.78)[...,None]*.45;col=col*(1-mo)+np.array((.10,.115,.045))*mo;sh=(.42+.58*ss(fy,.0,.22))*(.5+.5*gx);save(col*(sh*np.clip(1+.35*(fy-.5),.7,1.3))[...,None],'roof')
    f=fbm(S,4,1.5,14);f2=fbm(S,20,.8,15);l=fbm(S,2,1.8,16);col=ramp(.5+.13*norm(f)+.06*norm(l),[(.1,(.46,.39,.28)),(.5,(.64,.57,.45)),(.9,(.74,.68,.56))]);save(col*np.clip(emboss(f2,1.3),.75,1.25)[...,None],'plaster')
    for n,a,b,pl in(('timber',(.055,.033,.019),(.17,.108,.062),0),('plank',(.12,.072,.038),(.31,.205,.115),4)):
        q=fbm(S,3,1.15,17+pl,*((1,1/9) if not pl else (1/9,1)));q2=fbm(S,10,.7,18+pl,*((1,1/14) if not pl else (1/14,1)));v=.5+.14*norm(q)+.10*norm(q2);col=ramp(v,[(.1,a),(.9,b)])
        if pl:
            fx=(x*pl)%1;gx=ss(np.minimum(fx,1-fx),.0,.035);tn=g.uniform(.78,1.16,pl)[np.floor(x*pl).astype(int)%pl];col*=(tn*(.35+.65*gx))[...,None]
        save(col*np.clip(emboss(q2,1.6),.6,1.4)[...,None],n)
    f=fbm(S,3,1.35,20);f2=fbm(S,12,.9,21);l=fbm(S,2,1.8,22);col=ramp(.5+.15*norm(f)+.07*norm(f2),[(.1,(.10,.105,.105)),(.5,(.225,.23,.22)),(.9,(.37,.365,.335))]);mo=ss(l,.55,.8)[...,None]*.4;col=col*(1-mo)+np.array((.09,.125,.04))*mo;save(col*np.clip(emboss(f*.7+f2*.5,3.2),.5,1.6)[...,None],'rock')
    # leaves: cluster of leaf shapes with alpha
    S=256;K=4;im=Image.new('RGBA',(S*K,S*K),(60,90,25,0));from PIL import ImageDraw;d=ImageDraw.Draw(im);r=g
    for i in range(230):
        t=r.uniform(0,6.283);q=r.random()**.6*.41;cx,cy=S*K*(.5+q*math.cos(t)),S*K*(.5+q*math.sin(t));a=t+r.normal(0,.9);L=S*K*r.uniform(.055,.085);w=L*.46;k=.55+.75*(i/230)*r.uniform(.75,1.1);c=tuple(int(255*min(1,v*k)**(1/2.2)) for v in((.135,.20,.035) if r.random()<.8 else (.21,.235,.05)));p=[]
        for s in np.linspace(0,1,9):p.append((s,math.sin(s*math.pi)**.8*(1-.25*s)))
        pts=[(cx+math.cos(a)*L*(s-.5)*2-math.sin(a)*w*b,cy+math.sin(a)*L*(s-.5)*2+math.cos(a)*w*b) for s,b in p]+[(cx+math.cos(a)*L*(s-.5)*2+math.sin(a)*w*b,cy+math.sin(a)*L*(s-.5)*2-math.cos(a)*w*b) for s,b in p[::-1]];d.polygon(pts,fill=c+(255,));d.line([(cx-math.cos(a)*L,cy-math.sin(a)*L),(cx+math.cos(a)*L,cy+math.sin(a)*L)],fill=tuple(int(v*.8) for v in c)+(255,),width=3)
    im.resize((S,S),Image.LANCZOS).save(OUT+'leaves.png')
    im=Image.new('RGBA',(S*K,S*K),(70,95,28,0));d=ImageDraw.Draw(im)
    for i in range(80):
        x0=S*K*r.uniform(.18,.82);H=S*K*r.uniform(.45,.97)*(1-abs(x0/(S*K)-.5)*.8);b=r.normal(0,.16)*S*K;w=S*K*r.uniform(.006,.011);k=r.uniform(.6,1.15);col=(.14,.19,.04) if r.random()<.8 else (.27,.26,.09)
        for s in range(14):
            a,e=s/14,(s+1.15)/14;f=lambda u:(x0+b*u*u,S*K*(1-u*H/(S*K)));c=tuple(int(255*min(1,v*k*(.38+.95*a))**(1/2.2)) for v in col);x1,y1=f(a);x2,y2=f(e);d.polygon([(x1-w*(1-a),y1),(x1+w*(1-a),y1),(x2+w*(1-e)*.98,y2),(x2-w*(1-e)*.98,y2)],fill=c+(255,))
    im.resize((S,S),Image.LANCZOS).save(OUT+'tuft.png')
    # striped awning, water ripples
    S=512;w=fbm(S,4,1.1,30);w2=fbm(S,9,1.0,31);Image.fromarray((np.clip(.5+.16*norm(cavity(w+.6*w2,8)),0,1)*255).astype(np.uint8)).save(OUT+'water.jpg',quality=82)
main();print('textures ok')
