import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/hero',ROOT+'/town']
import json,gzip,math,numpy as np
from mathutils import Vector,Matrix,Quaternion
D=os.environ.get('MPFB_DATA','mpfb2/src/mpfb/data').rstrip('/')+'/'
def _obj():
    v=[];f=[]
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '):v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('f '):f.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
    return np.array(v),f
V0,F0=_obj();FB=np.array([x for x in F0 if max(x)<13380 and len(x)==4])
GR=json.load(open(D+'mesh_metadata/basemesh_vertex_groups.json'))
def grp(n):return np.concatenate([np.arange(a,b+1) for a,b in GR[n]])
def tgt(n):
    d=np.zeros_like(V0)
    for l in gzip.open(D+'targets/'+n+'.target.gz','rt'):
        p=l.split()
        if len(p)==4 and p[0][0]!='#':d[int(p[0])]=[float(x) for x in p[1:]]
    return d
RIG=json.load(open(D+'rigs/standard/rig.game_engine.json'));RIG=RIG.get('bones',RIG)
WT=json.load(open(D+'rigs/standard/weights.game_engine.json'))['weights']
BN=[];
def _o(b):
    if b in BN:return
    p=RIG[b].get('parent')
    if p:_o(p)
    BN.append(b)
for b in RIG:_o(b)
W=np.zeros((len(V0),len(BN)))
for b,l in WT.items():
    if b in BN:
        for i,w in l:W[i,BN.index(b)]=w
s=W.sum(1);W[s>0]/=s[s>0][:,None];W[s==0,0]=1
def conv(a):return np.stack([a[:,0],-a[:,2],a[:,1]],1)*.107
class Human:
    def __init__(s,mods):
        v=V0.copy()
        for k,a in mods.items():
            for n in ([k.replace('*',c) for c in 'lr'] if '*' in k else [k]):v+=a*tgt(n)
        s.v=conv(v);s.v[:,2]-=s.v[grp('body'),2].min();s.rest=s.v.copy()
        s.J={}
        for b in BN:
            for e in('head','tail'):
                q=RIG[b][e];s.J[b,e]=Vector(s.v[grp(q['cube_name'])].mean(0)) if q.get('cube_name') else (Vector(s.v[q['vertex_index']]) if 'vertex_index' in q else Vector((0,0,0)))
        s.M={b:Matrix() for b in BN};s.R={}
    def fk(s):
        for b in BN:
            p=RIG[b].get('parent');P=s.M[p] if p else Matrix();h=s.J[b,'head'];s.M[b]=P@(Matrix.Translation(h)@s.R.get(b,Matrix()).to_4x4()@Matrix.Translation(-h))
    def rot(s,b,ax,deg):s.R[b]=Matrix.Rotation(math.radians(deg),3,Vector(ax))@s.R.get(b,Matrix.Identity(3));s.fk()
    def pos(s,b,e='head'):return s.M[b]@s.J[b,e]
    def world_rot(s,b,Rw):
        "set so that bone's total world rotation from rest = Rw"
        p=RIG[b]['parent'];s.R[b]=s.M[p].to_3x3().inverted()@Rw;s.fk()
    def aim(s,b,d,tail=None):
        c=(s.M[b].to_3x3()@(s.J[b,'tail']-s.J[b,'head'])).normalized();q=c.rotation_difference(Vector(d).normalized()).to_matrix();s.world_rot(b,q@s.M[b].to_3x3())
    def arm(s,sd,wrist,pole):
        U,L,H='upperarm_'+sd,'lowerarm_'+sd,'hand_'+sd;A=s.pos(U);T=Vector(wrist);a=(s.J[L,'head']-s.J[U,'head']).length;b=(s.J[H,'head']-s.J[L,'head']).length
        d=T-A;l=min(d.length,(a+b)*.998);n=d.normalized();x=(a*a-b*b+l*l)/(2*l);h=math.sqrt(max(0,a*a-x*x));p=Vector(pole);p=(p-n*p.dot(n)).normalized();E=A+n*x+p*h
        c=(s.M[U].to_3x3()@(s.J[L,'head']-s.J[U,'head'])).normalized();s.world_rot(U,c.rotation_difference((E-A).normalized()).to_matrix()@s.M[U].to_3x3())
        c=(s.M[L].to_3x3()@(s.J[H,'head']-s.J[L,'head'])).normalized();s.world_rot(L,c.rotation_difference((A+n*l-E).normalized()).to_matrix()@s.M[L].to_3x3())
    def hand(s,sd,fwd,up):
        "fwd: finger direction, up: from little finger to index"
        H='hand_'+sd;f=(s.J['middle_01_'+sd,'head']-s.J[H,'head']).normalized();u=s.J['index_01_'+sd,'head']-s.J['pinky_01_'+sd,'head'];u=(u-f*u.dot(f)).normalized()
        F=Vector(fwd).normalized();U=Vector(up);U=(U-F*U.dot(F)).normalized();a=Matrix((f,u,f.cross(u))).transposed();b=Matrix((F,U,F.cross(U))).transposed();s.world_rot(H,b@a.inverted())
    def curl(s,sd,a,th=30):
        H='hand_'+sd;u=(s.J['index_01_'+sd,'head']-s.J['pinky_01_'+sd,'head']).normalized()
        sg=1 if sd=='l' else -1
        for f in('index','middle','ring','pinky'):
            for k,m in(('01',.85),('02',1.15),('03',.7)):s.R[f'{f}_{k}_{sd}']=Matrix.Rotation(math.radians(-sg*a*m),3,u)
        t=(s.J['thumb_02_'+sd,'head']-s.J['thumb_01_'+sd,'head']).normalized();s.R['thumb_01_'+sd]=Matrix.Rotation(math.radians(sg*th),3,(s.J['middle_01_'+sd,'head']-s.J[H,'head']).normalized())
        s.R['thumb_02_'+sd]=Matrix.Rotation(math.radians(-sg*th*.8),3,u);s.fk()
    def skin(s):
        s.fk();A=np.array([np.array(s.M[b])[:3,:] for b in BN]);h=np.concatenate([s.rest,np.ones((len(s.rest),1))],1);T=np.einsum('vb,bij->vij',W,A);s.v=np.einsum('vij,vj->vi',T,h);return s.v
MALE={'macrodetails/caucasian-male-young':.50,'macrodetails/asian-male-young':.38,'macrodetails/universal-male-young-maxmuscle-averageweight':.7,'macrodetails/universal-male-young-averagemuscle-averageweight':.3,'macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions':1.0,'chin/chin-width-incr':.45,'head/head-square':.35,'chin/chin-height-incr':.2,'eyebrows/eyebrows-trans-forward':.35,'macrodetails/caucasian-male-old':.12,'chin/chin-jaw-drop-decr':.15,'head/head-fat-decr':.3,'nose/nose-scale-horiz-decr':.25,'nose/nose-point-width-decr':.2,'eyes/*-eye-scale-incr':.16,'eyes/*-eye-height2-incr':.25,'mouth/mouth-angles-up':.2,'chin/chin-prominent-incr':.25,'neck/neck-scale-horiz-incr':.45,'eyebrows/eyebrows-trans-down':.2,'cheek/*-cheek-bones-incr':.3}
FEMALE={'macrodetails/caucasian-female-young':.7,'macrodetails/asian-female-young':.3,'macrodetails/universal-female-young-averagemuscle-averageweight':.5,'macrodetails/universal-female-young-maxmuscle-averageweight':.5,'macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions':1.0}
def region(n,q=1):
    d=np.linalg.norm(tgt(n),axis=1);return np.clip(d/(np.quantile(d[d>0],.85)+1e-9),0,1)**q
