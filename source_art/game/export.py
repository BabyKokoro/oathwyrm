import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
import sys;sys.path.insert(0,(ROOT+'/game'))
from char import *;import char
from PIL import Image,ImageDraw,ImageFilter
def y_up(a):return np.stack([a[:,0],a[:,2],-a[:,1]],1)
Yv=lambda v:np.array([v[0],v[2],-v[1]])
def quat(R):
    R=np.asarray(R);q=np.zeros(R.shape[:-2]+(4,));m=R.reshape(-1,3,3);o=q.reshape(-1,4)
    for k,a in enumerate(m):
        z=Matrix(a.tolist()).to_quaternion();o[k]=(z.x,z.y,z.z,z.w)
    for ax in range(1,o.shape[0]):
        if o.shape[0]==R.shape[0] and np.dot(o[ax],o[ax-1])<0:o[ax]*=-1
    return q
SRC={'pelvis':'Hips','spine_01':'LowerBack','spine_02':'Spine','spine_03':'Spine1','neck_01':'Neck1','head':'Head'}
for s,S in(('l','Left'),('r','Right')):SRC.update({f'clavicle_{s}':S+'Shoulder',f'upperarm_{s}':S+'Arm',f'lowerarm_{s}':S+'ForeArm',f'hand_{s}':S+'Hand',f'thigh_{s}':S+'UpLeg',f'calf_{s}':S+'Leg',f'foot_{s}':S+'Foot',f'ball_{s}':S+'ToeBase'})
CH={'upperarm':'lowerarm','lowerarm':'hand','thigh':'calf','calf':'foot','foot':'ball'}
_bv={}
def mp(f):return MO+f if os.path.exists(MO+f) else MO2+f
def rq(a,b):return np.array(Vector(a).normalized().rotation_difference(Vector(b).normalized()).to_matrix())
def retarget(jp,f,a,b,fps=30,heading=True,speed=1,upright=None):
    if f not in _bv:_bv[f]=BVH(mp(f))
    m=_bv[f];n=max(2,int(round((b-a)*m.dt*fps/speed))+1);T=np.linspace(a,b,n);i0=np.floor(T).astype(int);i1=np.minimum(i0+1,m.n-1);fr=(T-i0)[:,None]
    leg=lambda P,x:np.linalg.norm(P[x[1]]-P[x[0]])
    sl=sum(np.linalg.norm(m.off[m.i[k]]) for k in('LeftLeg','LeftFoot'));tl=np.linalg.norm(jp['calf_l']-jp['thigh_l'])+np.linalg.norm(jp['foot_l']-jp['calf_l']);sc=tl/sl
    H=m.P[0];p=(H[i0]*(1-fr)+H[i1]*fr)*sc;W={}
    # heading of the clip start -> +Z
    hw=m.W[0][i0[0]] if heading else np.eye(3)
    if heading:
        fw=np.mean([m.W[m.i['Hips']][k]@np.array([0,0,1.]) for k in i0],0);an=math.atan2(fw[0],fw[2]);c,s_=math.cos(-an),math.sin(-an);Ry=np.array([[c,0,s_],[0,1,0],[-s_,0,c]])
    else:Ry=np.eye(3)
    for t in JO:
        R=m.W[m.i[SRC[t]]];q0=quat(R[i0]);q1=quat(R[i1]);q1=np.where((q0*q1).sum(1)[:,None]<0,-q1,q1);q=q0*(1-fr)+q1*fr;q/=np.linalg.norm(q,axis=1)[:,None];M=np.array([np.array(Quaternion((z[3],z[0],z[1],z[2])).to_matrix()) for z in q]);M=Ry@M
        b_=t[:-2] if t[-2:] in('_l','_r') else t
        if b_ in CH:
            ds=m.off[m.i[SRC[CH[b_]+t[-2:]]]];dt=jp[CH[b_]+t[-2:]]-jp[t]
            if b_=='foot':ds=np.array(ds);ds=ds/np.linalg.norm(ds);dt=dt/np.linalg.norm(dt)
            M=M@rq(dt,ds)
        elif b_=='hand':M=M@rq(jp['hand'+t[-2:]]-jp['lowerarm'+t[-2:]],m.off[m.i[SRC['hand'+t[-2:]]]])
        elif b_=='clavicle':M=M@np.eye(3)
        W[t]=M
    nod=np.array([[1,0,0],[0,math.cos(-.10),-math.sin(-.10)],[0,math.sin(-.10),math.cos(-.10)]]);W['neck_01']=W['neck_01']@nod;W['head']=W['head']@nod@nod
    p=p@Ry.T;return W,p
def local(W):
    L={}
    for b in JO:
        P=PAR[b];L[b]=quat(np.einsum('nji,njk->nik',W[P],W[b]) if P else W[b])
    return L
def smooth_loop(L,p,k=6):
    n=len(p)
    for q in L.values():
        for i in range(k):
            w=.5*(1-(i+1)/(k+1))+.0
            e=n-1-i;a,b=q[i].copy(),q[e].copy()
            if np.dot(a,b)<0:b=-b
        q[-1]=q[0]*(1 if np.dot(q[0],q[-1])>0 else -1)
        for i in range(1,k):
            w=1-i/k;t=q[0] if 0 else None
    return L
def loop_best(f,lo,hi,s0):
    m=_bv.setdefault(f,BVH(mp(f)));P=np.array(m.P);P=P-P[0]*np.array([1,0,1]);best=(9e9,0,0)
    for a in s0:
        for L in range(lo,hi):
            if a+L<m.n:
                e=np.abs(P[:,a]-P[:,a+L]).mean()+12*np.abs((P[:,min(a+2,m.n-1)]-P[:,a])-(P[:,min(a+L+2,m.n-1)]-P[:,min(a+L,m.n-1)])).mean()
                if e<best[0]:best=(e,a,a+L)
    return best
def seam(L,p):
    "spread the loop mismatch over the clip"
    n=len(p);t=np.linspace(0,1,n)
    for b,q in L.items():
        a=Quaternion((q[0][3],*q[0][:3]));z=Quaternion((q[-1][3],*q[-1][:3]));d=a@z.inverted()
        if d.w<0:d.negate()
        for i in range(n):
            r=Quaternion().slerp(d,t[i])@Quaternion((q[i][3],*q[i][:3]));q[i]=(r.x,r.y,r.z,r.w)
            if i and np.dot(q[i],q[i-1])<0:q[i]*=-1
    p+=(p[0]-p[-1])[None]*t[:,None];return L,p
def clips(jp):
    C={};hip=jp['pelvis']
    def add(name,W,p,loop,inplace=True,lock=None):
        L=local(W);v=(p[-1]-p[0])*np.array([1,0,1]);dur=(len(p)-1)/30
        if loop:L,p=seam(L,p-np.linspace(0,1,len(p))[:,None]*v)
        p=p.copy();sp=float(np.linalg.norm(v)/dur);p[:,[0,2]]-=p[:,[0,2]].mean(0) if loop else p[0,[0,2]]
        C[name]=dict(L=L,p=p,dur=dur,speed=sp)
    e,a,b=loop_best('007/07_01.bvh',110,150,range(20,150,3));add('walk',*retarget(jp,'007/07_01.bvh',a,b),True);print('walk',e,a,b,C['walk']['speed'])
    e,a,b=loop_best('009/09_01.bvh',70,100,range(4,50,2));add('run',*retarget(jp,'009/09_01.bvh',a,b),True);print('run',e,a,b,C['run']['speed'])
    return C,add
class GLB:
    def __init__(s):s.b=bytearray();s.v=[];s.a=[];s.j=dict(asset=dict(version='2.0',generator='oathwyrm'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],skins=[],animations=[],accessors=s.a,bufferViews=s.v,buffers=[])
    def acc(s,x,ct,ty,tgt=None,norm=False,mm=False):
        d={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8,5122:np.int16,5120:np.int8}[ct];x=np.ascontiguousarray(x,d)
        while len(s.b)%4:s.b.append(0)
        o=len(s.b);s.b+=x.tobytes();v=dict(buffer=0,byteOffset=o,byteLength=x.nbytes)
        if tgt:v['target']=tgt
        s.v.append(v);a=dict(bufferView=len(s.v)-1,componentType=ct,count=len(x),type=ty)
        if norm:a['normalized']=True
        if mm:a['min']=x.reshape(len(x),-1).min(0).tolist();a['max']=x.reshape(len(x),-1).max(0).tolist()
        s.a.append(a);return len(s.a)-1
    def mesh(s,name,a,mat,skin=False):
        at=dict(POSITION=s.acc(y_up(a['p']),5126,'VEC3',34962,mm=True),**(dict(NORMAL=s.acc(y_up(a['n']),5126,'VEC3',34962)) if a.get('n') is not None else {}),TEXCOORD_0=s.acc(np.stack([a['uv'][:,0],1-a['uv'][:,1]],1),5126,'VEC2',34962))
        c=np.clip(a['c'],0,1);at['COLOR_0']=s.acc(np.concatenate([c*255,np.full((len(c),1),255)],1).round(),5121,'VEC4',34962,True)
        for q in('_BLINK','_SMILE','_TALK'):
            if q in a:at[q]=s.acc(y_up(a[q]),5126,'VEC3',34962)
        if skin:
            w=a['w'];o=np.argsort(-w,1)[:,:4];q=np.take_along_axis(w,o,1);q/=q.sum(1)[:,None]+1e-9;qi=(q*255).round().astype(int);qi[:,0]+=255-qi.sum(1);at['JOINTS_0']=s.acc(o,5121,'VEC4',34962);at['WEIGHTS_0']=s.acc(qi,5121,'VEC4',34962,True)
        s.j['meshes'].append(dict(name=name,primitives=[dict(attributes=at,indices=s.acc(a['i'],5123 if len(a['p'])<65536 else 5125,'SCALAR',34963),material=mat)]));return len(s.j['meshes'])-1
    def save(s,p):
        for k in('skins','animations','materials'):
            if not s.j[k]:del s.j[k]
        while len(s.b)%4:s.b.append(0)
        s.j['buffers']=[dict(byteLength=len(s.b))];J=json.dumps(s.j,separators=(',',':')).encode();J+=b' '*(-len(J)%4);open(p,'wb').write(struct.pack('<4sII',b'glTF',2,20+len(J)+8+len(s.b))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(s.b),b'BIN\0')+bytes(s.b));print(p,round((28+len(J)+len(s.b))/1e6,2),'MB')
def character(g):
    h,parts,(G0,up,fw)=build(g);jp={b:Yv(h.pos(b)) for b in JO};G=GLB();j=G.j
    for m in('skin','tank','gear','eyes','hair','bandana','shorts','strap'):j['materials'].append(dict(name=m,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.8)))
    ni={}
    for b in JO:
        ni[b]=len(j['nodes']);P=PAR[b];j['nodes'].append(dict(name=b,translation=(jp[b]-(jp[P] if P else 0)).tolist(),children=[]))
        if P:j['nodes'][ni[P]]['children'].append(ni[b])
    R=np.stack([Yv(fw.cross(up)) if 0 else np.cross(Yv(up),Yv(fw)),Yv(up),Yv(fw)],1);q=Matrix(R.tolist()).to_quaternion();j['nodes'][ni['hand_r']]['children'].append(len(j['nodes']));j['nodes'].append(dict(name='grip',translation=(Yv(G0)-jp['hand_r']).tolist(),rotation=[q.x,q.y,q.z,q.w]))
    g0,u_,f_=h.grip_l;RL=np.stack([np.cross(Yv(u_),Yv(f_)),Yv(u_),Yv(f_)],1);ql=Matrix(RL.tolist()).to_quaternion();j['nodes'][ni['hand_l']]['children'].append(len(j['nodes']));j['nodes'].append(dict(name='grip_l',translation=(Yv(g0)-jp['hand_l']).tolist(),rotation=[ql.x,ql.y,ql.z,ql.w]))
    ib=np.tile(np.eye(4),(len(JO),1,1))
    for k,b in enumerate(JO):ib[k,3,:3]=-jp[b]
    j['skins'].append(dict(joints=[ni[b] for b in JO],skeleton=ni['pelvis'],inverseBindMatrices=G.acc(ib.reshape(-1,16),5126,'MAT4')));top=[ni['pelvis']]
    mt=dict(skin=0,tank=1,gear=2,eyes=3,bandana=5,shorts=6,strap=7)
    for k,a in parts.items():
        top.append(len(j['nodes']));j['nodes'].append(dict(name=k,mesh=G.mesh(k,a,mt.get(k,4),True),skin=0))
    j['scenes'][0]['nodes']=top
    for n in j['nodes']:
        if n.get('children')==[]:del n['children']
    C=moves(jp,(Yv(G0),R))
    for nm,c in C.items():
        T=G.acc(np.linspace(0,c['dur'],len(c['p']))[:,None],5126,'SCALAR',mm=True);S=[];K=[]
        for b in c.get('only',JO):
            if np.abs(c['L'][b]-c['L'][b][0]).max()<1e-4:val=c['L'][b][[0]];TT=G.acc(np.zeros((1,1)),5126,'SCALAR',mm=True)
            else:val=c['L'][b];TT=T
            S.append(dict(input=TT,output=G.acc((val*32767).round(),5122,'VEC4',norm=True),interpolation='LINEAR'));K.append(dict(sampler=len(S)-1,target=dict(node=ni[b],path='rotation')))
        if 'only' not in c:S.append(dict(input=T,output=G.acc(c['p'],5126,'VEC3'),interpolation='LINEAR'));K.append(dict(sampler=len(S)-1,target=dict(node=ni['pelvis'],path='translation')))
        j['animations'].append(dict(name=nm,samplers=S,channels=K,extras={k:c[k] for k in('speed','root','meta') if k in c}))
    G.save(OUT+f'char_{g}.glb');return h,parts,C
def ALL(jp):
    C,add=clips(jp)
    # two-handed swings
    f='002/02_07.bvh'
    for nm,a,b,sp in SW:add(nm,*retarget(jp,f,a,b,speed=sp),False)
    W,p=retarget(jp,f,0+1,60);add('ready',W,p,True)
    W,p=retarget(jp,'018/18_08.bvh',1100,1700);add('talk',W,p,True)
    W,p=retarget(jp,'018/18_08.bvh',400,880);add('stand',W,p,True)
    # relaxed idle: mean walking pose, breathing
    wk,wp=retarget(jp,'007/07_01.bvh',34,36);n=91;t=np.linspace(0,2*np.pi,n);W={}
    def ax(k,a):c,s=np.cos(a),np.sin(a);o=np.ones_like(a);z=np.zeros_like(a);return np.stack(([o,z,z,z,c,-s,z,s,c] if k=='x' else [c,z,s,z,o,z,-s,z,c] if k=='y' else [c,-s,z,s,c,z,z,z,o]),-1).reshape(-1,3,3)
    for b in JO:W[b]=np.tile(np.eye(3),(n,1,1))
    D_=lambda b,d:np.tile(rq(jp[CH[b[:-2]]+b[-2:]]-jp[b],d),(n,1,1))
    for s,g in(('l',1),('r',-1)):
        W['upperarm_'+s]=ax('z',g*.02*np.sin(t))@D_('upperarm_'+s,(g*.20,-1,-.06));W['lowerarm_'+s]=ax('x',-.02*np.sin(t+.4))@D_('lowerarm_'+s,(g*.02,-1,.30));W['hand_'+s]=ax('x',-.02*np.sin(t+.4))@np.tile(rq(jp['hand_'+s]-jp['lowerarm_'+s],(g*-.02,-1,.22)),(n,1,1))@ax('y',np.full(n,g*-.5)) if 0 else ax('x',-.02*np.sin(t+.4))@np.tile(rq(jp['hand_'+s]-jp['lowerarm_'+s],(g*-.02,-1,.22)),(n,1,1))
        W['thigh_'+s]=D_('thigh_'+s,(g*.10,-1,.03 if g>0 else .0));W['calf_'+s]=D_('calf_'+s,(g*.05,-1,-.07))
    br=.014*np.sin(t);W['spine_01']=ax('x',.01+br*.3);W['spine_02']=ax('x',.01+br*.2);W['spine_03']=ax('x',-.01-br);W['neck_01']=ax('x',.05+br*.3)@ax('y',.03*np.sin(t));W['head']=ax('x',.02+.02*np.sin(t+1))@ax('y',.05*np.sin(t));p=np.tile(jp['pelvis'],(n,1));p[:,1]-=.022-.003*np.sin(t);p[:,0]+=.008*np.sin(t);C['idle']=dict(L=local(W),p=p,dur=3.4,speed=0.)
    return C
SW=[('slash1',112,262,1.7),('slash2',1392,1560,1.8),('slash3',842,1015,1.6),('cleave',1722,1960,1.9)]
