import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
"""Turns raw recordings into game clips: feet that stay planted, clean loops, armed variants, roll, jump, draw."""
import numpy as np,math,export as X
from mathutils import Vector,Quaternion,Matrix
JO,PAR=X.JO,X.PAR
def nz(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
def between(a,b):
    a,b=nz(a),nz(b);v=np.cross(a,b);c=float(a@b)
    if c<-.9999:return np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def fk(W,p,jp):
    P={}
    for b in JO:q=PAR[b];P[b]=p.copy() if q is None else P[q]+np.einsum('nij,j->ni',W[q],jp[b]-jp[q])
    return P
def ik(W,H,A0,T,up,lo,K0,i):
    "bend hip-knee-ankle of frame i so the ankle lands on T"
    a=np.linalg.norm(K0-H);b=np.linalg.norm(A0-K0);d=T-H;c=min(np.linalg.norm(d),(a+b)*.9985);d=nz(d);T=H+d*c
    pole=K0-H;pole=pole-d*(pole@d);pole=nz(pole) if np.linalg.norm(pole)>1e-5 else nz(np.cross(d,[1,0,0]));x=(a*a-b*b+c*c)/(2*c);K=H+d*x+pole*math.sqrt(max(0,a*a-x*x))
    W[up][i]=between(K0-H,K-H)@W[up][i];W[lo][i]=between(A0-K0,T-K)@W[lo][i]
def gauss(x,s,wrap):
    r=int(3*s+1);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum();pad=np.concatenate([x[-r-1:-1],x,x[1:r+1]]) if wrap else np.concatenate([np.repeat(x[:1],r,0),x,np.repeat(x[-1:],r,0)])
    return np.stack([np.convolve(pad[:,j],k,'valid') for j in range(x.shape[1])],1)
SOLE=-.014
def soles(W,P,jp,s):
    f,b='foot_'+s,'ball_'+s;an=jp[f];bl=jp[b];heel=np.array([an[0],SOLE,an[2]-.045]);mid=np.array([bl[0],SOLE,bl[2]]);tip=np.array([bl[0],SOLE,bl[2]+.055])
    return P[f]+np.einsum('nij,j->ni',W[f],heel-an),P[f]+np.einsum('nij,j->ni',W[f],mid-an),P[b]+np.einsum('nij,j->ni',W[b],tip-bl)
def plant(W,p,jp,v,wrap,fps=30,ground=None,vth=.55,hth=.055):
    "v is the ground speed under an in-place loop, 0 for clips that carry their own travel"
    P=fk(W,p,jp);n=len(p);t=np.arange(n)/fps
    lowest=np.min([np.minimum(np.minimum(a[:,1],b[:,1]),c[:,1]) for a,b,c in(soles(W,P,jp,s) for s in 'lr')],0)
    p=p.copy();p[:,1]-=np.percentile(lowest,20) if ground is None else ground
    for _ in range(2):
        P=fk(W,p,jp)
        for s in 'lr':
            he,mi,ti=soles(W,P,jp,s);ref=mi;w=ref+np.array([0,0,1])*(v*t)[:,None];spd=np.linalg.norm(np.gradient(w[:,[0,2]],axis=0),axis=1)*fps;low=np.minimum(np.minimum(he[:,1],mi[:,1]),ti[:,1])
            on=(spd<vth*max(1,v*.45))&(low<hth);D=np.zeros((n,3));i=0;idx=[]
            if wrap and on.all():pass
            seq=np.nonzero(on)[0];runs=[]
            for k in seq:
                if runs and k==runs[-1][-1]+1:runs[-1].append(k)
                else:runs.append([k])
            if wrap and len(runs)>1 and runs[0][0]==0 and runs[-1][-1]==n-1:
                a,b=runs[0],runs.pop();target=np.concatenate([w[b][:,[0,2]],w[a][1:][:,[0,2]]+np.array([0,v*t[-1]])]).mean(0);D[b,0]=target[0]-w[b,0];D[b,2]=target[1]-w[b,2];D[a,0]=target[0]-w[a,0];D[a,2]=target[1]-v*t[-1]-w[a,2];runs=runs[1:]
            for r in runs:
                if len(r)<2:continue
                m=w[r].mean(0);D[r,0]=m[0]-w[r,0];D[r,2]=m[2]-w[r,2]
            D=gauss(D,1.1,wrap);D[:,1]=0
            # vertical: planted feet touch, no foot goes under
            y=np.where(on,-low,np.maximum(0,-low));y=gauss(y[:,None],1.0,wrap)[:,0];y=np.maximum(y,-low);D[:,1]=y
            for i in range(n):ik(W,P['thigh_'+s][i],P['foot_'+s][i],P['foot_'+s][i]+D[i],'thigh_'+s,'calf_'+s,P['calf_'+s][i],i)
    return W,p
def orth(W):
    for b in W:
        for i in range(len(W[b])):W[b][i]=np.array(Matrix(W[b][i].tolist()).to_quaternion().normalized().to_matrix())
    return W
def seam_w(W,p):
    L=X.local(W);L,p=X.seam(L,p);return unlocal(L),p
def unlocal(L):
    W={}
    for b in JO:
        M=np.array([np.array(Quaternion((q[3],q[0],q[1],q[2])).normalized().to_matrix()) for q in L[b]]);W[b]=W[PAR[b]]@M if PAR[b] else M
    return W
def moves(jp,grip):
    C={};bv=X._bv
    def put(nm,W,p,speed=0.,**k):
        p=p.copy();C[nm]=dict(L=X.local(orth(W)),p=p,dur=(len(p)-1)/30,speed=speed,**k)
    def loco(nm,f,lo,hi,s0,rate=1.):
        e,a,b=X.loop_best(f,lo,hi,s0);W,p=X.retarget(jp,f,a,b,speed=rate);n=len(p);v=(p[-1]-p[0])*np.array([1,0,1]);dur=(n-1)/30;sp=np.linalg.norm(v)/dur
        an=math.atan2(v[0],v[2]);c,s=math.cos(-an),math.sin(-an);R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);W={k:R@m for k,m in W.items()};p=p@R.T
        p=p-np.outer(np.linspace(0,1,n),[0,0,sp*dur]);W,p=seam_w(W,p);p[:,[0,2]]-=p[:,[0,2]].mean(0)
        W,p=plant(W,p,jp,sp,True);W,p=seam_w(W,p)
        # the recorded person carried his head to one side: take the lean out, keep a little of the natural sway
        for b,keep in(('spine_03',.8),('neck_01',.35),('head',.18)):
            u,f=W[b][:,:,1],W[b][:,:,2];tilt=np.arctan2(-u[:,0],u[:,1]);yaw=np.arctan2(f[:,0],f[:,2]);k_=tilt.mean()+(tilt-tilt.mean())*(1-keep);y_=(yaw.mean()+(yaw-yaw.mean())*(1-keep))*(b!='spine_03')
            for i in range(len(p)):
                c,s=math.cos(-k_[i]),math.sin(-k_[i]);Z_=np.array([[c,-s,0],[s,c,0],[0,0,1]]);c,s=math.cos(-y_[i]),math.sin(-y_[i]);W[b][i]=np.array([[c,0,s],[0,1,0],[-s,0,c]])@Z_@W[b][i]
        # start every loop when the left foot is lowest and furthest ahead, so walk and run can blend in step
        P=fk(W,p,jp);k=int(np.argmax(P['foot_l'][:-1,2]));roll=lambda x:np.concatenate([x[k:-1],x[:k+1]]);W={b:roll(m) for b,m in W.items()};p=roll(p);print(nm,'speed',round(sp,2),'dur',round(dur,2),'err',round(e,2));return W,p,sp
    walk=loco('walk','007/07_01.bvh',110,150,range(20,150,3));run=loco('run','016/16_46.bvh',74,90,range(20,60,1));
    put('walk',*walk);put('run',*run)
    # poses are built from upright joints, so they stand tall and never shake; only breathing and a slow sway move them
    G0,GR=grip;ry=lambda a:np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);rx=lambda a:np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);rz=lambda a:np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
    ln=lambda x,y:np.linalg.norm(jp[x]-jp[y]);n=121;tm=np.linspace(0,2*np.pi,n);hipw=abs(jp['thigh_l'][0]);sh=abs(jp['upperarm_l'][0]);hy=jp['pelvis'][1]
    def limb(H,T,a,b_,pole):
        d=T-H;c=min(np.linalg.norm(d),(a+b_)*.992);d=nz(d);pole=np.array(pole,float);pole=nz(pole-d*(pole@d));x=(a*a-b_*b_+c*c)/(2*c);return H+d*x+pole*math.sqrt(max(0,a*a-x*x)),H+d*c
    def pose(hip=0.,chest=0.,feet=((.13,.0,.15),(-.13,.0,-.15)),drop=.012,right=None,left=None,sway=1.,arch=.075,chin=-.03,lean=0.,N=None):
        n=N or 121;tm=np.linspace(0,2*np.pi,121)[:n]
        W={b:np.zeros((n,3,3)) for b in JO};p=np.zeros((n,3))
        for i,u in enumerate(tm):
            br=math.sin(2*u);sw=math.sin(u)*sway;p[i]=[.010*sw,hy-drop-.0025*br,.004*math.cos(u)*sway];F={}
            F['pelvis']=ry(hip)@rz(-.012*sw)@rx(-.02);F['spine_01']=ry(hip*.7+chest*.3)@rz(.008*sw)@rx(-arch*.35);F['spine_02']=ry(hip*.35+chest*.65)@rz(.010*sw)@rx(-arch*.8-.006*br);F['spine_03']=ry(chest)@rz(.010*sw)@rx(-arch-.014*br)
            F['neck_01']=ry(chest*.45)@rx(.05);F['head']=ry(chest*.08+.05*math.sin(u+.8)*sway)@rx(chin+.008*br)
            for b,l_ in(('pelvis',.55),('spine_01',.8),('spine_02',.95),('spine_03',1.),('neck_01',.7),('head',.25)):F[b]=F[b]@rx(lean*l_)
            for b in JO:
                if b in F:W[b][i]=F[b]
                elif PAR[b]:W[b][i]=W[PAR[b]][i]
            for s,g in(('l',1),('r',-1)):W['clavicle_'+s][i]=W['spine_03'][i]@rz(g*(-.02+.010*br))@ry(-g*.05)
            P={}
            for b in JO:q=PAR[b];P[b]=p[i].copy() if q is None else P[q]+W[q][i]@(jp[b]-jp[q])
            for s,(fx,fz,fy) in zip('lr',feet):
                A=np.array([fx,jp['foot_'+s][1],fz]);H=P['thigh_'+s];K,A=limb(H,A,ln('calf_'+s,'thigh_'+s),ln('foot_'+s,'calf_'+s),[math.sin(fy)*1.0,0,1]);T_=ry(fy)
                W['thigh_'+s][i]=between(T_@(jp['calf_'+s]-jp['thigh_'+s]),K-H)@T_;W['calf_'+s][i]=between(T_@(jp['foot_'+s]-jp['calf_'+s]),A-K)@T_;W['foot_'+s][i]=T_;W['ball_'+s][i]=T_
            S3=W['spine_03'][i];o=P['spine_03']
            for s,arm in(('r',right),('l',left)):
                if arm is None:continue
                H=P['spine_03']+S3@(jp['clavicle_'+s]-jp['spine_03'])+W['clavicle_'+s][i]@(jp['upperarm_'+s]-jp['clavicle_'+s])
                T=H+ry(chest)@(np.array(arm['at'])+np.array([0,.004*br,.003*sw]));K,T=limb(H,T,ln('lowerarm_'+s,'upperarm_'+s),ln('hand_'+s,'lowerarm_'+s),ry(chest)@np.array(arm['elbow'],float))
                W['upperarm_'+s][i]=between(jp['lowerarm_'+s]-jp['upperarm_'+s],K-H);W['lowerarm_'+s][i]=between(W['upperarm_'+s][i]@(jp['hand_'+s]-jp['lowerarm_'+s]),T-K)@W['upperarm_'+s][i];M=W['lowerarm_'+s][i]
                if 'blade' in arm:
                    M=between(M@GR[:,1],np.array(arm['blade'],float))@M
                    # roll the hand around the shaft until the knuckles point where wanted, half of it already in the forearm
                    ax_=nz(np.array(arm['blade'],float));f=M@GR[:,2];k=nz(np.array(arm['knuckles'],float));k=nz(k-ax_*(k@ax_));f=nz(f-ax_*(f@ax_));an=math.atan2(np.cross(f,k)@ax_,f@k);M=np.array(Matrix.Rotation(an*arm.get('roll',1.),3,Vector(ax_)))@M
                elif 'turn' in arm:
                    ax_=nz(T-K);M=np.array(Matrix.Rotation(arm['turn'],3,Vector(ax_)))@M;W['lowerarm_'+s][i]=np.array(Matrix.Rotation(arm['turn']*.5,3,Vector(ax_)))@W['lowerarm_'+s][i];M=between(M@(jp['middle_'+s]-jp['hand_'+s]) if 'middle_'+s in jp else ax_,nz(np.array(arm['fingers'],float)))@M if 'fingers' in arm else M
                W['hand_'+s][i]=M
        return W,p
    hang=lambda g,o=.075,f=.035:dict(at=(g*o,-(ln('lowerarm_l','upperarm_l')+ln('hand_l','lowerarm_l'))*.972,f),elbow=(g*.35,0,-1),turn=0.)
    fist=lambda g:dict(at=(g*.10,-.43,.13),elbow=(g*.55,-.1,-1),turn=0.)
    STAND=pose(hip=-.06,chest=.0,feet=((hipw+.045,.045,.24),(-hipw-.045,-.045,-.30)),right=hang(-1),left=hang(1));put('stand',*STAND)
    LOW=dict(at=(-.20,-.47,-.03),elbow=(-.8,.1,-.9),blade=(-.30,-.70,-.52),knuckles=(.05,-.45,.88));put('ready',*pose(hip=-.50,chest=-.36,feet=((hipw+.03,.20,.10),(-hipw-.10,-.22,-.85)),drop=.075,right=LOW,left=fist(1),arch=.02,lean=.10,chin=-.06,sway=.7));RD=C['ready']
    SHL=dict(at=(.02,-.20,.27),elbow=(-.75,-.8,.1),blade=(-.10,.70,-.70),knuckles=(-.2,.6,.7));put('ready_heavy',*pose(hip=.10,chest=.06,feet=((hipw+.07,.08,.35),(-hipw-.08,-.07,-.42)),drop=.022,right=SHL,left=fist(1),arch=.10,sway=.8));RH=C['ready_heavy']
    TRAIL=pose(right=dict(at=(-.20,-.44,-.17),elbow=(-.7,.1,-.9),blade=(-.34,-.22,-.91),knuckles=(-.25,-.9,.3)),left=hang(1));WLK=pose(right=LOW,left=hang(1));LR=X.local(TRAIL[0]);LW=X.local(WLK[0]);guard={b:RD['L'][b][0] for b in JO};heavy={b:RH['L'][b][0] for b in JO}
    def mul(a,b):
        a=np.atleast_2d(a);b=np.atleast_2d(b);x1,y1,z1,w1=a.T;x2,y2,z2,w2=b.T;return np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],1)
    def keyed(nm,K,**k):
        "a clip from a few poses: (time, forward travel, pose settings)"
        A=[]
        for tt,z,kw in K:W,p=pose(N=1,**kw);A.append((tt,z,X.local(W),p[0]))
        m=int(round(A[-1][0]*30))+1;L={b:np.zeros((m,4)) for b in JO};p=np.zeros((m,3));rt=[]
        for i in range(m):
            u=i/30;q=max(a for a in range(len(A)-1) if A[a][0]<=u+1e-6);a,b_=A[q],A[q+1];f=min(1,(u-a[0])/(b_[0]-a[0]));f=f*f*(3-2*f)
            for b in JO:
                qa,qb=(Quaternion((z_[2][b][0][3],*z_[2][b][0][:3])) for z_ in(a,b_));s_=qa.slerp(qb,f);L[b][i]=(s_.x,s_.y,s_.z,s_.w)
            p[i]=a[3]*(1-f)+b_[3]*f;rt.append([0,round(a[1]*(1-f)+b_[1]*f,3)])
        for b in JO:
            for i in range(1,m):
                if L[b][i]@L[b][i-1]<0:L[b][i]*=-1
        put(nm,unlocal(L),p,root=rt,**k)
    WIDE=lambda f,b:((hipw+.05,f,.12),(-hipw-.09,-b,-.75));CLOSE=dict(hip=-.30,chest=-.22,feet=WIDE(.18,.20),drop=.05,lean=.08,arch=.03)
    G1=dict(at=(.12,-.20,.36),elbow=(-.7,-.8,.1),blade=(.42,.88,.12),knuckles=(.2,.0,1));G2=dict(at=(-.10,-.10,.36),elbow=(.9,-.7,.1),turn=0.)
    GUARD=dict(hip=-.38,chest=-.20,feet=WIDE(.20,.22),drop=.085,lean=.10,arch=.02,chin=-.02,right=G1,left=G2);put('guard',*pose(sway=.4,**GUARD))
    RDY=dict(hip=-.50,chest=-.36,feet=((hipw+.03,.20,.10),(-hipw-.10,-.22,-.85)),drop=.075,right=LOW,left=fist(1),arch=.02,lean=.10,chin=-.06)
    keyed('riposte',[(0,0,GUARD),(.12,.02,dict(hip=-.75,chest=-.70,feet=WIDE(.16,.24),drop=.11,lean=.02,right=dict(at=(-.16,-.16,-.10),elbow=(-.8,.2,-.8),blade=(.10,.06,.99),knuckles=(-1,0,.1)),left=dict(at=(.02,-.12,.42),elbow=(.6,-.8,0),turn=0.))),(.25,.62,dict(hip=.10,chest=.42,feet=WIDE(.36,.34),drop=.17,lean=.22,right=dict(at=(.10,-.03,.56),elbow=(-.4,-.9,0),blade=(-.02,.02,1.),knuckles=(-1,.1,0)),left=dict(at=(.24,-.22,-.26),elbow=(.7,-.2,-.7),turn=0.))),(.42,.66,dict(hip=.08,chest=.38,feet=WIDE(.34,.34),drop=.16,lean=.20,right=dict(at=(.10,-.05,.54),elbow=(-.4,-.9,0),blade=(-.04,-.02,1.),knuckles=(-1,.1,0)),left=dict(at=(.24,-.24,-.24),elbow=(.7,-.2,-.7),turn=0.))),(.74,.66,RDY)])
    SHLD=dict(hip=.10,chest=.06,feet=((hipw+.07,.08,.35),(-hipw-.08,-.07,-.42)),drop=.022,right=dict(at=(.02,-.20,.27),elbow=(-.75,-.8,.1),blade=(-.10,.70,-.70),knuckles=(-.2,.6,.7)),left=fist(1),arch=.10)
    keyed('hook',[(0,0,SHLD),(.20,.0,dict(hip=-.55,chest=-.75,feet=WIDE(.16,.22),drop=.07,lean=.0,right=dict(at=(-.10,.04,.10),elbow=(-1,.1,-.4),blade=(-.62,.70,-.34),knuckles=(.6,.5,.6)),left=dict(at=(-.26,-.12,.34),elbow=(.4,-.9,.3),turn=0.))),(.38,.30,dict(hip=.10,chest=.18,feet=WIDE(.30,.28),drop=.12,lean=.26,right=dict(at=(.12,-.16,.50),elbow=(-.6,-.8,0),blade=(-.10,.05,.99),knuckles=(.95,.2,.1)),left=dict(at=(-.20,-.26,.36),elbow=(.7,-.7,0),turn=0.))),(.62,.12,dict(hip=-.45,chest=-.62,feet=WIDE(.18,.26),drop=.12,lean=.06,right=dict(at=(-.20,-.32,.04),elbow=(-.8,.0,-.8),blade=(.20,-.08,.97),knuckles=(.95,.2,-.1)),left=dict(at=(-.18,-.36,.26),elbow=(.8,-.5,-.2),turn=0.))),(.98,.12,SHLD)])
    UPR=dict(hip=-.05,chest=-.05,feet=WIDE(.16,.18),drop=.03,lean=-.16,arch=.12,chin=-.12,right=dict(at=(.13,.36,.10),elbow=(-.8,.5,.2),blade=(.04,.42,-.90),knuckles=(0,.9,.42)),left=dict(at=(-.13,.32,.12),elbow=(.8,.5,.2),turn=0.))
    DWN=dict(hip=-.05,chest=.0,feet=WIDE(.26,.26),drop=.20,lean=.62,arch=.0,chin=-.28,right=dict(at=(.12,-.30,.40),elbow=(-.8,-.2,-.2),blade=(.0,-.44,.90),knuckles=(0,.9,.44)),left=dict(at=(-.13,-.36,.34),elbow=(.8,-.2,-.2),turn=0.))
    keyed('slam',[(0,0,CLOSE|dict(right=dict(at=(.02,-.20,.27),elbow=(-.75,-.8,.1),blade=(-.10,.70,-.70),knuckles=(-.2,.6,.7)),left=dict(at=(-.18,-.26,.24),elbow=(.8,-.6,0),turn=0.))),(.30,.06,UPR),(.36,.08,UPR),(.48,.42,DWN),(.70,.42,DWN),(1.06,.42,RDY)])
    # armed walk and run: recorded legs, body and free arm; the weapon arm is posed and only gives a little with each step
    AR=['clavicle_r','upperarm_r','lowerarm_r','hand_r']
    for nm,(W,p,sp),k,arm in(('walk_armed',walk,.14,{b:LW[b][0] for b in AR}),('run_armed',run,.20,{b:LR[b][0] for b in AR}),('walk_heavy',walk,.05,heavy),('run_heavy',run,.07,heavy)):
        L={b:q.copy() for b,q in X.local({b:m.copy() for b,m in W.items()}).items()}
        for b in AR:
            m=L[b].mean(0);m/=np.linalg.norm(m);inv=m*np.array([-1,-1,-1,1]);sway=mul(np.tile(inv,(len(p),1)),L[b]);sway=np.where(sway[:,3:]<0,-sway,sway);sway=np.concatenate([sway[:,:3]*k,np.ones((len(p),1))],1);sway/=np.linalg.norm(sway,axis=1)[:,None];L[b]=mul(np.tile(arm[b],(len(p),1)),sway)
        put(nm,unlocal(L),p,sp)
    # attacks: travel is taken out of the clip and handed to the game, so feet and floor agree
    def action(nm,f,a,b,rate,g=0,own=True,**k):
        W,p=X.retarget(jp,f,a,b,speed=rate);p[:,1]-=.03;g=g;W,p=plant(W,p,jp,0,False,ground=g if own else None)
        r=gauss(p[:,[0,2]]-p[0,[0,2]],2.0,False);r-=r[0];p[:,[0,2]]-=r+p[0,[0,2]];put(nm,W,p,root=[[round(float(u),3) for u in q] for q in r],**k);return W,p
    W,p=X.retarget(jp,'002/02_07.bvh',1,2250);P=fk(W,p,jp);lo=np.min([np.min([q[:,1] for q in soles(W,P,jp,s)],0) for s in 'lr'],0);g7=float(np.percentile(lo,30))
    for nm,a,b,sp in X.SW:action(nm,'002/02_07.bvh',a,b,sp,g7)
    # dive and roll: starts as the hands go down, ends standing
    W,p=X.retarget(jp,'127/127_23.bvh',70,240,speed=1.0,heading=True);v=p[-1]-p[0];an=math.atan2(v[0],v[2]);c,s=math.cos(-an),math.sin(-an);R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);W={k:R@m for k,m in W.items()};p=p@R.T
    P=fk(W,p,jp);low=np.min([P[b][:,1]-(.09 if b in('spine_02','spine_03','pelvis','head') else .05) for b in JO if b[:4]!='ball'],0);sl=np.min([np.min([q[:,1] for q in soles(W,P,jp,s)],0) for s in 'lr'],0);low=np.minimum(low,sl);p[:,1]-=gauss(np.minimum(low,np.percentile(low[-8:],50)+9)[:,None],2.2,False)[:,0]
    r=gauss(p[:,[0,2]]-p[0,[0,2]],2.0,False);r-=r[0];r[:,0]*=.0;p[:,2]-=r[:,1];p[:,0]-=np.linspace(p[0,0],p[-1,0],len(p));put('roll',W,p,root=[[0,round(float(q[1]),3)] for q in r]);rb=[[0,round(float(r[len(r)-1-i,1]-r[-1,1]),3)] for i in range(len(r))];back_=({b:m[::-1].copy() for b,m in W.items()},p[::-1].copy(),rb);print('roll travel',round(float(r[-1,1]),2),'dur',C['roll']['dur'])
    W_,p_,rb=back_;p_[:,2]-=p_[0,2];LB=X.local(W_);m0=len(p_);UPK=[(0,None),(6,dict(hip=-.10,chest=.05,feet=WIDE(.20,.24),drop=.34,lean=.95,arch=0.,chin=-.5,right=dict(at=(-.02,-.44,.22),elbow=(-.7,0,-.7),turn=0.),left=dict(at=(.02,-.44,.24),elbow=(.7,0,-.7),turn=0.))),(13,dict(hip=-.25,chest=-.10,feet=WIDE(.20,.22),drop=.22,lean=.46,arch=.0,chin=-.2,right=dict(at=(-.12,-.40,.16),elbow=(-.8,0,-.8),turn=0.),left=dict(at=(.10,-.38,.20),elbow=(.8,0,-.8),turn=0.))),(22,dict(hip=-.40,chest=-.28,feet=WIDE(.19,.21),drop=.07,lean=.10,arch=.03,right=LOW,left=fist(1)))]
    keys_=[(0,{b:LB[b][-1:] for b in JO},p_[-1])]+[(f,X.local(pose(N=1,**kw)[0]),pose(N=1,**kw)[1][0]) for f,kw in UPK[1:]];ex={b:[] for b in JO};pe=[];re_=[]
    for i in range(1,23):
        q=max(a for a in range(len(keys_)-1) if keys_[a][0]<=i);q=min(q,len(keys_)-2);a,b_=keys_[q],keys_[q+1];f=(i-a[0])/(b_[0]-a[0]);f=f*f*(3-2*f) if q else f*(2-f)
        for b in JO:
            qa,qb=(Quaternion((z_[1][b][0][3],*z_[1][b][0][:3])) for z_ in(a,b_));s_=qa.slerp(qb,f);ex[b].append((s_.x,s_.y,s_.z,s_.w))
        pe.append(a[2]*(1-f)+b_[2]*f);re_.append([0,round(rb[-1][1]-.22*(1-(1-i/22)**2),3)])
    LB={b:np.concatenate([LB[b],np.array(ex[b])]) for b in JO}
    for b in JO:
        for i in range(1,len(LB[b])):
            if LB[b][i]@LB[b][i-1]<0:LB[b][i]*=-1
    p_=np.concatenate([p_,np.array(pe)]);LB={b:np.concatenate([q[:m0-4],gauss(q,1.3,False)[m0-4:]]) for b,q in LB.items()};LB={b:q/np.linalg.norm(q,axis=1)[:,None] for b,q in LB.items()};W_=unlocal(LB);P=fk(W_,p_,jp);low=np.min([np.min([q[:,1] for q in soles(W_,P,jp,s)],0) for s in 'lr'],0);fix=np.where(np.arange(len(p_))>=m0+3,-low,np.maximum(0,-low-.0)*(np.arange(len(p_))>=m0-3));p_[:,1]+=gauss(fix[:,None],1.2,False)[:,0]
    rz_=gauss(np.array([q[1] for q in rb+re_])[:,None],4.5,False)[:,0];rz_-=rz_[0];put('rollback',W_,p_,root=[[0,round(float(q),3)] for q in rz_]);print('rollback dur',C['rollback']['dur'],'pelvis',p_[::6,1].round(2).tolist())
    # jumps: the climb is the game's job; the clip only keeps the shape of the body
    for nm,f,a,b in(('jump','127/127_22.bvh',74,166),('hop','016/16_05.bvh',118,226)):
        W,p=X.retarget(jp,f,a,b);v=p[-1]-p[0]
        if nm=='jump':an=math.atan2(v[0],v[2]);c,s=math.cos(-an),math.sin(-an);R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);W={k:R@m for k,m in W.items()};p=p@R.T
        P=fk(W,p,jp);sl=np.min([np.min([q[:,1] for q in soles(W,P,jp,s)],0) for s in 'lr'],0);base=min(sl[0],sl[-1]);air=np.nonzero(sl-base>.035)[0];p[:,1]-=gauss(sl[:,None],1,False)[:,0];r=gauss(p[:,[0,2]],2.5,False);p[:,[0,2]]-=r
        # keep only a little knee bend at take-off
        put(nm,W,p,meta=dict(up=round(float(air[0])/30,3),down=round(float(air[-1]+1)/30,3)));print(nm,C[nm]['meta'],C[nm]['dur'])
    for nm,a,b in(('talk',1100,1700),):
        W,p=X.retarget(jp,'018/18_08.bvh',a,b);W,p=seam_w(W,p);W,p=plant(W,p,jp,0,False,vth=.3);p[:,[0,2]]-=p[:,[0,2]].mean(0);W,p=seam_w(W,p);L=X.local(W);L={b:gauss(q,4.,True) for b,q in L.items()};L={b:q/np.linalg.norm(q,axis=1)[:,None] for b,q in L.items()};W=unlocal(L);p=gauss(p,5.,True);n_=len(p);UP=[b for b in JO if b[:4] in('clav','uppe','lowe','hand','head','neck')];S_=C['stand'];k_=np.linspace(0,120,n_);LS={b:S_['L'][b][np.round(k_).astype(int)] for b in JO};LS.update({b:L[b] for b in UP});W=unlocal(LS);p=S_['p'][np.round(k_).astype(int)];put(nm,W,p)
    # reach over the shoulder, used to take or stow the weapon while the legs do anything else
    side=X.local(unlocal({b:np.tile(C['stand']['L'][b].mean(0)/np.linalg.norm(C['stand']['L'][b].mean(0)),(2,1)) for b in JO}))
    rest={b:side[b][0] for b in JO};keys=[(0,'rest'),(.30,'back'),(.40,'back'),(.72,'guard')];chain=['clavicle_r','upperarm_r','lowerarm_r','hand_r']
    base=unlocal({b:np.tile(rest[b],(1,1)) for b in JO});P=fk(base,jp['pelvis'][None],jp);S3=base['spine_03'][0];o=P['spine_03'][0]
    hilt=o+S3@np.array([-.175,.40,-.10]);W1={b:base[b].copy() for b in JO};W1['clavicle_r'][0]=np.array(Matrix.Rotation(-.30,3,'Z')).T@np.array(Matrix.Rotation(-.0,3,'X'))@W1['clavicle_r'][0]
    P=fk(W1,jp['pelvis'][None],jp);H=P['upperarm_r'][0];T=hilt;a=np.linalg.norm(jp['lowerarm_r']-jp['upperarm_r']);b_=np.linalg.norm(jp['hand_r']-jp['lowerarm_r']);d=T-H;c=min(np.linalg.norm(d),(a+b_)*.97);d=nz(d);pole=np.array([-.75,.62,.30]);pole=nz(pole-d*(pole@d));x=(a*a-b_*b_+c*c)/(2*c);K=H+d*x+pole*math.sqrt(max(0,a*a-x*x))
    W1['upperarm_r'][0]=between(W1['upperarm_r'][0]@(jp['lowerarm_r']-jp['upperarm_r']),K-H)@W1['upperarm_r'][0];W1['lowerarm_r'][0]=between(W1['lowerarm_r'][0]@(jp['hand_r']-jp['lowerarm_r']),H+d*c-K)@W1['upperarm_r'][0]@np.eye(3);W1['lowerarm_r'][0]=between(W1['lowerarm_r'][0]@(jp['hand_r']-jp['lowerarm_r']),H+d*c-K)@W1['lowerarm_r'][0]
    # hand: weapon axis along the stowed hilt
    want=S3@np.array([math.sin(2.47),math.cos(2.47),0.]);W1['hand_r'][0]=between(W1['lowerarm_r'][0]@GR[:,1],want)@W1['lowerarm_r'][0];back={b:X.local(W1)[b][0] for b in JO};n=23;tt=np.linspace(0,.72,n)
    for suf,gd in(('',guard),('_heavy',heavy)):
     POSE=dict(rest=rest,back=back,guard=gd);L={}
     for b in chain:
         q=[]
         for u in tt:
             k=max(i for i in range(len(keys)-1) if keys[i][0]<=u+1e-9);t0,a0=keys[k];t1,a1=keys[k+1];f=(u-t0)/(t1-t0);f=f*f*(3-2*f);qa,qb=(Quaternion((POSE[z][b][3],*POSE[z][b][:3])) for z in(a0,a1));r_=qa.slerp(qb,f);q.append((r_.x,r_.y,r_.z,r_.w))
         L[b]=np.array(q)
         for i in range(1,n):
             if L[b][i]@L[b][i-1]<0:L[b][i]*=-1
     C['draw'+suf]=dict(L=L,p=np.zeros((n,3)),dur=.72,speed=0.,only=chain);C['stow'+suf]=dict(L={b:q[::-1].copy() for b,q in L.items()},p=np.zeros((n,3)),dur=.72,speed=0.,only=chain)
    return C
