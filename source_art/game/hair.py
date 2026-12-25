import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
"""Hair styles made of long overlapping locks that follow the skull. Shapes only borrow general directions from the references."""
import numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
STYLES=['swept','curtain','fringe','sleek','layered','buns','bangs']
nz=lambda a:a/(np.linalg.norm(a)+1e-9)
def grow(ctx,style,R):
    r0,n,ids,ek,K,hb,body,zs,wsize=(ctx[k] for k in('r0','n','ids','ek','K','hb','body','zs','nj'));iH,iS=ctx['iH'],ctx['iS'];out=[]
    C=np.array([0,.0*K-.012,ek+.035*K])
    long=style in('sleek','layered','bangs')
    def lock(p,nn,Ln,d0,want,w=.016,kk=7,off=(.004,.012),hug=.5,hugto=.6,inert=2.2,stop=None,curl=0,shade=1.,taper=.5,z0=0,keep=False,card=None):
        N=26;st=Ln/N;cur=nz(d0);x=p+nn*off[0];P=[x.copy()];S=[nn.copy()];ph=R.uniform(0,6.28);sd=nn
        for i in range(1,N+1):
            s=i/N;q=(x-np.array([0,0,ek]))/K;cur=nz(cur*inert+np.array(want(q,s,x)));x=x+cur*st
            a=hb.find_nearest(Vector(x));o=off[0]+(off[1]-off[0])*min(1,s*1.6)
            if a[0] is not None:
                sn=np.array(a[1]);h=float((x-np.array(a[0]))@sn);dist=(Vector(x)-a[0]).length
                if dist<.07:
                    if h<o:x=np.array(a[0])+sn*o
                    elif s<hugto:x=x-sn*(h-o)*hug
                    k=max(0,1-dist/.07);sd=nz(sn*k+nz(x-C)*(1-k)+1e-6)
                else:sd=nz(nz((x-C)*np.array([1,1,.35]))+1e-6)
            if long and zs+.03<x[2]<ek-.06:
                rr=math.hypot(x[0],(x[1]+.018)*.92);mn=.081*K+.004*s
                if rr<mn and rr>1e-6:x[0]*=mn/rr;x[1]=(x[1]+.018)*mn/rr-.018
            low=min(1,max(0,(ek-.005-x[2])/.05))
            if low>0:sd=nz(sd*(1-low)+nz((x-C)*np.array([1,1,0])+np.array([0,0,.01]))*low+1e-6)  # beside and below the jaw, face away from the neck
            if x[2]<zs+.09:
                a=body.find_nearest(Vector(x))
                if a[0] is not None:
                    sn=np.array(a[1]);h=float((x-np.array(a[0]))@sn);m=.027+.010*s+z0
                    if h<m and (Vector(x)-a[0]).length<.10:
                        fl=nz(np.array([sn[0]*(.15 if abs(x[0])<.13 else 1),sn[1],sn[2]*.5])+1e-6);x=x+fl*(m-h)/max(.35,float(fl@sn));sd=nz(sd*.4+sn)
            P.append(x.copy());S.append(sd.copy())
            if stop and stop(x):break
        P=np.array(P);S=np.array(S);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
        if L[-1]<.012:return
        t=np.linspace(0,L[-1],kk);P=np.stack([np.interp(t,L,P[:,i]) for i in range(3)],1);S=np.stack([np.interp(t,L,S[:,i]) for i in range(3)],1)
        for _ in range(2):P[1:-1]=P[1:-1]*.5+(P[:-2]+P[2:])*.25
        vs=[];uv=[];nm=[];u0=(R.integers(0,4) if card is None else card)*.125+.5
        for i in range(kk):
            tn=nz(P[min(i+1,kk-1)]-P[max(i-1,0)]);sv=nz(np.cross(tn,S[i]));f=i/(kk-1);ww=w*(1-taper*f*f);c=P[i]+(sv*math.sin(ph+f*7.5)+S[i]*.5*math.cos(ph+f*7.5))*curl*f
            for a in(-1,1):vs.append(c+sv*a*ww-S[i]*.10*ww);uv.append((u0+.0625+a*.0605,1-f*.985));nm.append(nz(S[i]+sv*a*.55))
        vs=np.array(vs);wt=np.zeros((2*kk,wsize));k3=np.clip((zs+.04-vs[:,2])/.14,0,1);wt[:,iH]=1-k3;wt[:,iS]=k3
        g=ctx['rigid'](vs,[(2*q,2*q+1,2*q+3,2*q+2) for q in range(kk-1)],wt,(1,1,1),uv);g['n']=np.array(nm);tone=shade*R.uniform(.86,1.08);g['c'][:]=tone*np.linspace(.60,1.0,kk).repeat(2)[:,None]**.8;out.append(g)
    def roots(gap,mask=None):
        pk=[];o=R.permutation(len(ids))
        for i in o:
            p=r0[ids[i]];q=(p-np.array([0,0,ek]))/K
            if mask and not mask(q):continue
            if all(np.linalg.norm(p-r0[j])>gap for j in pk):pk.append(ids[i])
        return [(r0[i].copy(),n[i],(r0[i]-np.array([0,0,ek]))/K) for i in pk]
    G=lambda z:np.array([0,0,-z]);U=R.uniform;sg=lambda a:1. if a>0 else -1.
    face=lambda q:q[1]<-.062 and abs(q[0])<.062
    if style=='swept':
        for p,nn,q in roots(.0085,lambda q:q[2]<.062 and not(q[1]<-.08)):
            lock(p,nn,U(.032,.048),(0,.75,-.7),lambda q,s,x:(0,.55,-.55),w=.013,kk=4,off=(.002,.006),hug=.9,shade=.82,taper=.3)
        for p,nn,q in roots(.0088,lambda q:q[2]>=.05):
            fr=np.clip((-.045-q[1])/.05,0,1);side=.50-q[0]*3;Ln=(.082+.035*fr)*U(.85,1.15);j=R.normal(0,.13,3)
            lock(p,nn,Ln,np.array([side*.5,.10-.25*fr,.95])+j,lambda q,s,x,fr=fr,side=side,j=j:(side*.55+j[0],.62+.25*s-.20*fr*(1-s),.62-1.35*s),w=.0165,kk=8,off=(.004,.026+.012*fr),hug=.12,hugto=.3,inert=2.6,taper=.62)
        for _ in range(9):
            X=U(-.034,.030);c=min(roots(.03,lambda q:q[1]<-.075),key=lambda a:abs(a[2][0]-X));lock(c[0],c[1],U(.055,.085),(U(-.3,.5),-.7,.75),lambda q,s,x:(U(-.1,.3),-.25+.3*s,.35-1.6*s),w=.0075,kk=8,off=(.004,.012),hug=.1,hugto=.2,taper=.8)
    elif style in('curtain','fringe'):
        cur=style=='curtain'
        for p,nn,q in roots(.0092):
            fr=face(q) or(q[1]<-.045 and q[2]>.05);s0=sg(q[0]+.004) if cur else sg(q[0]);top=np.clip((q[2]-.04)/.07,0,1)
            if cur and fr:
                e=U(.9,1.1);lock(p,nn,.122*e,(s0*.5,-.85,.6),lambda q,s,x,s0=s0:(s0*(.72-.80*s),-.50+.62*s,.18-1.7*s),w=.0165,kk=9,off=(.006,.017),hug=.45,hugto=.75,inert=2.2,taper=.6)
            elif fr:
                fan=q[0]*4+R.normal(0,.10);lock(p,nn,.135*U(.9,1.1),(fan*.6+.12,-.9,.25),lambda q,s,x,fan=fan:(fan*.5+.12,-.65+.6*s,.05-1.35*s),w=.0165,kk=9,off=(.005,.015),hug=.55,hugto=.9,inert=2.3,taper=.6,stop=lambda x,z=ek+K*U(.006,.024):x[2]<z)
            else:
                bk=np.clip((q[1]+.02)/.08,0,1);lock(p,nn,(.055+.055*top+.012*bk)*U(.9,1.15),(s0*(.55*top+.1),.35-.6*(1-bk)*top,.25*top-.4),lambda q,s,x,s0=s0,bk=bk:(s0*.32*(1-s),.18*bk-.05-.35*(q[1]<-.02),-.95),w=.0175,kk=7,off=(.005,.016),hug=.45,hugto=.8,inert=1.8,taper=.55)
        for _ in range(3):
            c=roots(.04,lambda q:q[2]>.085);c=c[R.integers(len(c))];a=U(0,6.28);lock(c[0],c[1],U(.05,.075),(math.cos(a),math.sin(a),.8),lambda q,s,x,a=a:(math.cos(a)*.6,math.sin(a)*.6,.55-1.6*s),w=.009,kk=7,off=(.012,.022),hug=0,taper=.75)
    else:
        long_=dict(sleek=.60,layered=.44,buns=0,bangs=.58)[style];part=dict(sleek=-.001,layered=.020,buns=0.,bangs=0.)[style]
        if style=='buns':
            BN=[np.array([s*.052*K,.012*K,ek+.112*K]) for s in(1,-1)]
            for p,nn,q in roots(.0085,lambda q:not(q[1]<-.082 and abs(q[0])<.040)):
                b=BN[0 if q[0]>0 else 1];lock(p,nn,.2,nz(b-p),lambda q,s,x,b=b:nz(b-x)*1.5,w=.0145,kk=7,off=(.003,.007),hug=.9,hugto=1,inert=.5,taper=.1,stop=lambda x,b=b:np.linalg.norm(x-b)<.026)
            for b in BN:
                for k in range(26):
                    a=U(0,6.28);t=U(-1.1,1.25);rr=.0335*K;pts=[];ax=nz(np.array([sg(b[0])*.45,.05,1.]));u=nz(np.cross(ax,[0,1,0]));v=np.cross(ax,u)
                    for i in range(7):an=a+i*.42;zz=math.sin(t+i*.09)*.8;pts.append(ax*zz*rr+(u*math.cos(an)+v*math.sin(an))*rr*math.sqrt(max(.05,1-zz*zz)))
                    pts=np.array(pts);vs=[];uv=[];nm=[];u0=R.integers(0,4)*.125+.5
                    for i in range(7):
                        tn=nz(pts[min(i+1,6)]-pts[max(i-1,0)]);nn_=nz(pts[i]);sv=nz(np.cross(tn,nn_))
                        for s_ in(-1,1):vs.append(b+pts[i]*(1+.05*math.sin(k))+sv*s_*.0115);uv.append((u0+.0625+s_*.05,.98-i/6*.5));nm.append(nz(nn_+sv*s_*.4))
                    wt=np.zeros((14,wsize));wt[:,iH]=1;g=ctx['rigid'](np.array(vs),[(2*i,2*i+1,2*i+3,2*i+2) for i in range(6)],wt,(1,1,1),uv);g['n']=np.array(nm);g['c'][:]=U(.72,1.);out.append(g)
                for k in range(5):a=U(0,6.28);d=np.array([math.cos(a)*.6+sg(b[0])*.5,math.sin(a)*.6,.7]);lock(b+d*.022,nz(d),U(.05,.08),d,lambda q,s,x,d=d:(d[0]*.5,d[1]*.5,.4-1.8*s),w=.006,kk=6,off=(.0,.0),hug=0,taper=.8)
        else:
            for p,nn,q in roots(.0092,lambda q:not(q[1]<(-.072 if style!='sleek' else -.058) and abs(q[0]-part)<.056 and(style!='sleek' or q[2]<.062))):
                s0=sg(q[0]-part);top=np.clip((q[2]-.045)/.06,0,1);fw=np.clip((-.02-q[1])/.06,0,1);bk=np.clip((q[1]-.0)/.06,0,1)
                Ln=long_*U(.86,1.04);wav=0
                if style=='layered':Ln*=1-.42*top*U(.3,1);wav=.013
                az=math.atan2(q[0],q[1]+.012);back=abs(az)<1.95;tx=.155*az/1.95*(.9 if style!='layered' else 1.) if back else (p[0]*1.45 if style!='sleek' else s0*max(.092*K,abs(p[0])*1.5))
                fall=lambda q,s,x,s0=s0,bk=bk,top=top,fw=fw,tx=tx,back=back:(s0*.85*(1-bk)*max(0,1-s*5)+(np.clip((tx-x[0])*(11 if back or style!='sleek' else 26),-.7,.7)*(1 if back or style!='sleek' else 1.8) if s>(.14 if back or style!='sleek' else .03) else 0),(.22*bk*max(0,1-s*6)+((.26 if s<.55 else .05) if back else .10*fw if x[2]>ek-.1 else .02)),-1.25)
                lock(p,nn,Ln,(s0*(.9*(1-bk*.6)),.12+.35*bk-.12*fw,.38*top-.35),fall,w=.0185 if style!='layered' else .0195,kk=13 if style!='layered' else 12,off=(.004,.013 if style!='layered' else .021),hug=.5,hugto=.22,inert=2.0,curl=wav,taper=.35,z0=.004*top)
            if style=='sleek':
                for s0 in(1,-1):
                    for k in range(9):c=min(roots(.013,lambda q:q[1]<-.050 and q[2]>.058),key=lambda a:abs(a[2][0]-s0*(.004+.0035*k)));lock(c[0],c[1],U(.36,.48),(s0*1.1,-.55,.45),lambda q,s,x,s0=s0:(np.clip((s0*.090*K-x[0])*30,-1.6,1.6)*(s>.02)+s0*.5*max(0,1-s*6),-.16*max(0,1-s*5)+.05*(s<.3),.25*max(0,1-s*9)-1.05),w=.0125,kk=14,off=(.006,.020),hug=.35,hugto=.24,inert=2.2,taper=.5)
        if style in('bangs',):
            for p,nn,q in roots(.0072,lambda q:q[1]<-.045 and q[2]>.045 and abs(q[0])<.062):
                fan=q[0]*3.2+R.normal(0,.03);lock(p,nn,.16,(fan*.35,-.95,.12),lambda q,s,x,fan=fan:(fan*.25,-.55+.55*s,-.15-1.2*s),w=.0145,kk=8,off=(.006,.012),hug=.7,hugto=1,inert=2.,taper=.06,stop=lambda x,z=ek+K*(.017+R.normal(0,.0012)):x[2]<z,card=int(R.integers(0,4)))
            for s0 in(1,-1):
                for k in range(9):c=min(roots(.018,lambda q:q[1]<-.045 and q[2]<.07),key=lambda a:abs(a[2][0]-s0*.062)+abs(a[2][2]-.045-.003*k));lock(c[0],c[1],U(.25,.30),(s0*.3,-.35,-.9),lambda q,s,x,s0=s0:(-.02*s0,-.05*max(0,1-s*3),-1.2),w=.012,kk=10,off=(.006,.012),hug=.5,hugto=.25,inert=2,taper=.12)
        if style=='layered':
            for k in range(30):
                s0=1. if k%5<2 else -1.;c=min(roots(.013,lambda q:q[1]<-.055 and q[2]>.045),key=lambda a:abs(a[2][0]-(part+s0*U(.002,.03)))+U(0,.01));lock(c[0],c[1],U(.14,.24),(s0*.45,-.85,.62),lambda q,s,x,s0=s0:(s0*(.95*max(0,1-s*1.9)-.12*s),-.42*max(0,1-s*2.6)+.04,.20-1.9*min(1,s*1.6)),w=.0165,kk=11,off=(.007,.020),hug=.45,hugto=.62,inert=2.3,curl=.006,taper=.6)
        if style=='buns':
            for k in range(20):
                X=U(-.046,.046);c=min(roots(.013,lambda q:q[1]<-.07),key=lambda a:abs(a[2][0]-X));lock(c[0],c[1],.13,(X*5,-.95,.2),lambda q,s,x,X=X:(X*4,-.55+.5*s,-1.15*s),w=U(.006,.011),kk=8,off=(.005,.012),hug=.6,hugto=1,taper=.75,stop=lambda x,z=ek+K*U(.004,.024):x[2]<z)
            for s0 in(1,-1):
                for k in range(6):c=min(roots(.018,lambda q:q[1]<-.03 and q[2]<.06),key=lambda a:abs(a[2][0]-s0*.066)+U(0,.02));lock(c[0],c[1],U(.16,.27),(s0*.5,-.3,-.8),lambda q,s,x,s0=s0:(.05*s0,-.04,-1.2),w=U(.005,.009),kk=10,off=(.006,.016),hug=.3,hugto=.2,curl=.012,taper=.7)
    return out
