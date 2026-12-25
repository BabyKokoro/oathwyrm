import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
"""Paints one 1024 px picture straight onto the front of the face: 5 pixels per millimetre, so lashes, brows and lips are sharp up close."""
import sys;sys.path[:0]=[(ROOT+'/hero'),(ROOT+'/game')]
from char import *
from scipy.ndimage import gaussian_filter as gf,map_coordinates
from PIL import Image
S=1024;HALF=.100;LOW=-.118  # metres: x from -HALF to HALF, height from ek+LOW to ek+LOW+2*HALF
class Face:
    def __init__(s,gender):
        s.g=gender;reset();h=s.h=Human(MALE if gender=='m' else FEMALE);v=s.v=h.rest[:NB];ec=s.ec=h.rest[grp('helper-l-eye')].mean(0);s.ek=ec[2];hd=wsum('neck_01','head')>.4;q=FB[hd[FB].all(1)];n=nrm(v)
        s.bv=BVHTree.FromPolygons([tuple(p) for p in v],[tuple(map(int,a)) for a in q]);G=s.G=341
        lip=(region('mouth/mouth-lowerlip-volume-incr')+region('mouth/mouth-upperlip-volume-incr'))[:NB].clip(0,1);sd=(region('mouth/mouth-upperlip-volume-incr')-region('mouth/mouth-lowerlip-volume-incr'))[:NB];Q=np.zeros((341,341));r=s.r=.0149*K_*max(1,np.ptp(h.rest[grp('helper-l-eye')][:,0])/EYE0)
        xs=np.linspace(-HALF,HALF,G);zs=np.linspace(s.ek+LOW+2*HALF,s.ek+LOW,G);D=np.full((G,G),np.nan);N_=np.zeros((G,G,3));L=np.zeros((G,G));E_=np.zeros((G,G))
        for j,z in enumerate(zs):
            for i,x in enumerate(xs):
                a=s.bv.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))
                if a[0] is None:continue
                f=q[a[2]];w=1/(np.linalg.norm(v[f]-np.array(a[0]),axis=1)+1e-5)**2;w/=w.sum();D[j,i]=a[0].y;N_[j,i]=(n[f]*w[:,None]).sum(0);L[j,i]=(lip[f]*w).sum();Q[j,i]=(sd[f]*w).sum()
                dx,dz=abs(x)-ec[0],z-ec[2];k=r*r-dx*dx-dz*dz
                if k>0 and ec[1]-math.sqrt(k)<a[0].y-1e-4:E_[j,i]=1
        c=(np.mgrid[0:S,0:S]+.5)/S*(G-1);up2=lambda a,o=1:map_coordinates(np.nan_to_num(a,nan=np.nanmax(a)),c,order=o,mode='nearest')
        s.D=gf(up2(D),2);s.N=np.stack([gf(up2(N_[...,k]),2) for k in range(3)],-1);s.L=gf(up2(L),1.5);s.E=gf(up2(E_),2.0);s.E=.5*(s.E+s.E[:,::-1]);s.L=.5*(s.L+s.L[:,::-1]);s.Q=gf(up2(Q),2.0);s.miss=gf(up2(np.isnan(D).astype(float)),3)
        s.x=np.linspace(-HALF,HALF,S)[None].repeat(S,0);s.z=np.linspace(LOW+2*HALF,LOW,S)[:,None].repeat(S,1)
        m=s.E>.5;half=m[:,S//2:];cols=np.nonzero(half.any(0))[0];s.ex=s.x[0,S//2:][cols];s.eu=np.array([s.z[np.nonzero(half[:,c_])[0][0],0] for c_ in cols]);s.el=np.array([s.z[np.nonzero(half[:,c_])[0][-1],0] for c_ in cols])
        sm=lambda a:np.convolve(np.pad(a,6,'edge'),np.ones(13)/13,'valid');s.eu,s.el=sm(s.eu),sm(s.el);print('eye open x',s.ex[0].round(4),s.ex[-1].round(4),'upper',s.eu.max().round(4),'lower',s.el.min().round(4))
        # where the lips meet: deepest point between them
        s.mx=[];s.mz=[];cen=np.abs(s.x[0])<.030;zz=s.z[:,0];band=(zz<-.045)&(zz>-.095);cp=np.nonzero((s.L[:,S//2]>.5)&band)[0];zc=zz[cp].mean();s.zc=zc
        for i in np.nonzero(cen)[0]:
            j=np.nonzero(np.abs(zz-zc)<.013)[0];q=s.Q[j,i];k=np.nonzero((q[:-1]>0)&(q[1:]<=0))[0]
            if len(k) and np.abs(q).max()>.25:s.mx.append(s.x[0,i]);s.mz.append(zz[j[k[0]]])
        a=np.abs(np.array(s.mx));co=np.polyfit(a,np.array(s.mz),2);s.mx=np.linspace(-.03,.03,200);s.mz=np.polyval(co,np.minimum(np.abs(s.mx),a.max()));print('slit',s.mz[100].round(4),s.mz[40].round(4));wide=np.abs(s.x[0])[(s.L[np.argmin(np.abs(zz-zc)),:]>.45)&cen].max();s.mw=wide;print('mouth z',zc.round(4),'half width',wide.round(4))
        nb=(np.abs(s.x[0])<.004);nz_=np.nonzero((zz<-.018)&(zz>-.062))[0];d=s.D[nz_][:,nb].mean(1);s.tip=zz[nz_[np.argmin(d)]];print('nose tip',s.tip.round(4))
    def paint(s,out):
        g=s.g;f=g=='f';x,z=s.x,s.z;X=np.abs(x);c=np.ones((S,S,3))*np.array((.965,.955,.95));rng=np.random.default_rng(5);mix=lambda k,col:c*(1-k[...,None])+c*np.array(col)*k[...,None];G=lambda cx,cz,sx,sz:np.exp(-((X-cx)/sx)**2-((z-cz)/sz)**2)
        ex0,ex1=s.ex[0],s.ex[-1];w=ex1-ex0;ecx=(ex0+ex1)/2;top=s.eu.max()
        U=np.interp(X,s.ex,s.eu);Lw=np.interp(X,s.ex,s.el);t=(X-ex0)/w
        # soft colour of living skin
        c=mix(G(.043,-.036,.020,.017)*(.42 if f else .24),(1.,.66,.60));c=mix(G(0,s.tip,.012,.010)*.28,(1.,.70,.64));c=mix(G(0,-.105,.02,.012)*.14,(1.,.72,.66))
        c=mix(G(ex0-.001,.010,.009,.012)*(.22 if not f else .10),(.74,.58,.53));c=mix(G(ecx,.012,.018,.0065)*.40,(.74,.55,.50) if f else (.76,.62,.56));c=mix(G(ecx,-.014,.014,.005)*.18,(.80,.62,.60))
        side=np.exp(-((X-.0105)/.0042)**2)*np.clip((z-s.tip+.004)/.010,0,1)*np.clip((.016-z)/.022,0,1);c=mix(side*.34,(.74,.58,.52));br=np.exp(-(X/.0036)**2)*np.clip((z-s.tip-.001)/.008,0,1)*np.clip((.020-z)/.02,0,1);c=c*(1+.05*br)[...,None];c=c*(1+.05*G(0,s.tip+.001,.0036,.003))[...,None]
        c=mix(G(0,s.mz.mean()-.0135,.012,.0028)*.38,(.74,.56,.52));c=mix(np.exp(-(X/.0022)**2)*np.clip((z-s.mz.mean()-.006)/.003,0,1)*np.clip((s.tip-.010-z)/.003,0,1)*.16,(.8,.62,.58));c=mix(np.clip((X-.050)/.03,0,1)*np.clip((-.02-z)/.05,0,1)*.28,(.80,.64,.58))
        # nostrils and the shadow under the nose
        dn=np.clip((-s.N[...,2]-.35)/.45,0,1)*np.exp(-((X-.004)/.011)**2)*np.exp(-((z-s.tip+.010)/.008)**2);c=mix(gf(dn,2)*.55,(.62,.44,.40));no=np.exp(-(((X-.0062)/.0032)**2+((z-s.tip+.0088-(X-.0062)*.25)/.0014)**2)**1.4);c=mix(no*.85,(.30,.16,.14))
        # lips
        mz=np.interp(x,s.mx,s.mz);u=X/s.mw;hu=(.0062 if f else .0056)*(np.clip(1-u**1.7,0,1)**.75)*(1-.16*np.exp(-(X/.0030)**2));hl=(.0105 if f else .0098)*np.clip(1-np.abs(u)**2.6,0,1)**.62;body=np.clip((np.where(z>mz,hu-(z-mz),hl-(mz-z)))/.0012+.3,0,1)*np.clip((1.02-u)/.06,0,1);body=gf(body,2.4);deep=np.exp(-np.abs(z-mz)/.0042)
        c=mix(body*(.90 if f else .62),(.84,.42,.43) if f else (.84,.57,.52));c=mix(body*deep*.55,(.72,.42,.42));low=np.exp(-((z-mz+.0052)/.0016)**2)*np.exp(-(X/.0075)**2);c=c+(.13 if f else .05)*low[...,None]*body[...,None]
        th=.00062*(1-.35*u);sl=np.clip(1.6-np.abs(z-mz-.0009*np.clip(u-.6,0,1)**2*4)/th,0,1)*np.clip((1.03-u)/.12,0,1);c=mix(gf(sl,.8)*.92,(.26,.12,.12));c=mix(np.exp(-(((X-s.mw*1.0)/.0022)**2+((z-np.interp(s.mw,s.mx,s.mz)-.0006)/.0018)**2))*.45,(.52,.32,.30))
        # stubble shade for him
        if not f:st=np.clip((-.050-z)/.018,0,1)*(1-body)*np.clip((.085-X)/.03,0,1);c=mix(st*.16*(.85+.3*rng.random((S,S))),(.62,.66,.70))
        # upper lid: crease, liner with a small wing, lower line
        cr=U+.0046-.0016*np.abs(t-.45)*1.2;c=mix(np.exp(-((z-cr)/.0008)**2)*np.clip(t/.15+.3,0,1)*np.clip((1.10-t)/.2,0,1)*(.62 if f else .5),(.52,.34,.30));c=mix(np.clip((z-U)/.0008,0,1)*np.clip((cr-z)/.0012,0,1)*np.clip((t+.05)/.1,0,1)*np.clip((1.1-t)/.1,0,1)*(.30 if f else .12),(.72,.50,.48))
        T_=(.0021 if f else .0014)*(.45+.75*np.clip(t,0,1)**.8);Ue=np.where(t>1,np.interp(ex1,s.ex,s.eu)+(X-ex1)*(.55 if f else .15),U)
        ln=np.clip((z-(Ue-.0012))/.0005,0,1)*np.clip((Ue+T_*np.clip((1.20 if f else 1.06)-t,0,.2)/.2-z)/.0005,0,1)*np.clip((t+.03)/.05,0,1)*np.clip(((1.17 if f else 1.03)-t)/.05,0,1);c=mix(gf(ln,.9)*.96,(.075,.05,.05))
        ll=np.exp(-((z-Lw+.0004)/.0005)**2)*np.clip((t-.25)/.4,0,1)*np.clip((1.02-t)/.06,0,1);c=mix(ll*(.62 if f else .5),(.30,.19,.17));wl=np.exp(-((z-Lw+.0016)/.0007)**2)*np.clip((t+.0)/.1,0,1)*np.clip((1-t)/.1,0,1);c=mix(wl*.25,(1.,.74,.70))
        # brows: many short strokes that lean outward
        bx0,bx1=ex0-.0040,ex1+(.0065 if f else .0060);bt=(X-bx0)/(bx1-bx0);base=top+(.0105 if f else .0070);arc=np.interp(bt,[0,.35,.68,1],[-.0006,.0016,.0032,-.0008] if f else [-.0022,.0008,.0034,.0006]);bz=base+arc;wd=(.0020 if f else .0029)*(1-.62*np.clip((bt-.35)/.65,0,1)**1.3)*np.clip((bt+.06)/.14,.45,1)
        an=.95-1.05*np.clip(bt,0,1);aa=(X-bx0)*np.sin(an)-(z-bz)*np.cos(an);str_=rng.random(900);hair=np.interp((aa*2600)%900,np.arange(900),gf(str_,1.0,mode='wrap'));hair=(hair-hair.min())/np.ptp(hair);e=np.abs(z-bz)/wd;k=np.clip(1.25-e**1.5+(hair-.5)*.9,0,1)*np.clip((bt+.05)/.14,0,1)*np.clip((1.03-bt)/.10,0,1);k=np.where(e<1.7,k,0);c=mix(gf(k,1.0)*(.94 if not f else .86),(.13,.085,.07))
        # quiet skin grain, white outside so it melts into the body picture
        nz1=lambda q:(lambda a:(a-a.mean())/a.std())(gf(rng.random((S,S)),q))
        # living skin is never one colour: large warm and cool patches, small freckles, fine pores
        c=c*(1+.016*nz1(26)[...,None]*np.array((.2,1.,1.1)))*(1+.012*nz1(9)[...,None]*np.array((.4,1.,.9)));c=c*(1-.030*np.clip(nz1(1.0),-1.5,2.5)[...,None]*np.array((.7,1.,1.05))*np.clip(1-body*.8,0,1)[...,None])
        fr=np.clip(nz1(1.7)-2.35,0,1)*np.exp(-((X-.026)/.024)**2-((z+.026)/.020)**2);c=mix(np.clip(fr*1.2,0,1)*.40,(.66,.44,.34))
        fold=np.exp(-((X-(.0175+.55*np.clip(s.tip-.004-z,0,.05)))/.0026)**2)*np.clip((s.tip+.002-z)/.006,0,1)*np.clip((z-s.mz.mean()+.004)/.012,0,1);c=mix(gf(fold,3)*(.20 if f else .30),(.72,.52,.47))
        bag=np.exp(-((z-Lw+.0085+.004*(t-.5)**2*4)/.0016)**2)*np.clip(t+.05,0,1)*np.clip(1.0-t,0,1)*2.2;c=mix(gf(np.clip(bag,0,1),2)*(.16 if f else .24),(.74,.54,.52))
        ed=np.clip((HALF-X)/.016,0,1)*np.clip((z-LOW)/.016,0,1)*np.clip((LOW+2*HALF-z)/.02,0,1)*np.clip((.082-np.hypot(X,np.clip(-.045-z,0,1)*.75))/.016,0,1);c=1*(1-ed[...,None])+c*ed[...,None]
        Image.fromarray((np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)).save(out+f'face_{g}.jpg',quality=92,subsampling=0)
    def lashes(s):
        "short dark blades along the upper lid; returns vertices, triangles"
        P=[];F=[];f=s.g=='f';n=11 if f else 8
        for sg in(1,-1):
            for k in range(n):
                t=.10+.90*k/(n-1);x=s.ex[0]+(s.ex[-1]-s.ex[0])*t;zz=np.interp(x,s.ex,s.eu)
                def on(x_,z_):
                    a=s.bv.ray_cast(Vector((x_,-.6,s.ek+z_)),Vector((0,1,0)));return np.array(a[0]) if a[0] is not None else np.array((x_,s.ec[1]-s.r,s.ek+z_))
                dx=(s.ex[-1]-s.ex[0])/n*.62;a,b=on(x-dx,np.interp(x-dx,s.ex,s.eu)+.0004),on(x+dx,np.interp(x+dx,s.ex,s.eu)+.0004);l=(.0043 if f else .0024)*(.55+.6*t);tip=(a+b)/2+np.array(((t-.35)*.75,-.80,.62+.1*t))*l
                o=len(P);q=np.array((sg,1,1));P+=[a*q+(0,-.0004,0),b*q+(0,-.0004,0),tip*q];F.append((o,o+1,o+2) if sg>0 else (o,o+2,o+1))
        return np.array(P),F
if __name__=='__main__':
    for g in(sys.argv[1] if len(sys.argv)>1 else 'mf'):Face(g).paint(OUT)
