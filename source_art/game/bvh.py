import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
import numpy as np,re
def rot(ax,a):
    c,s=np.cos(a),np.sin(a);z=np.zeros_like(a);o=np.ones_like(a)
    M={'X':[o,z,z,z,c,-s,z,s,c],'Y':[c,z,s,z,o,z,-s,z,c],'Z':[c,-s,z,s,c,z,z,z,o]}[ax];return np.stack(M,-1).reshape(a.shape+(3,3))
class BVH:
    def __init__(s,p):
        L=open(p).read().split('\n');s.names=[];s.par=[];s.off=[];s.ch=[];st=[];s.end={};i=0
        while not L[i].startswith('MOTION'):
            t=L[i].split()
            if t and t[0] in('ROOT','JOINT'):s.names.append(t[1]);s.par.append(st[-1] if st else -1);st.append(len(s.names)-1);s.off.append(None);s.ch.append([])
            elif t and t[0]=='End':st.append(-9)
            elif t and t[0]=='OFFSET':
                v=np.array([float(x) for x in t[1:4]])
                if st[-1]==-9:s.end[st[-2]]=v
                else:s.off[st[-1]]=v
            elif t and t[0]=='CHANNELS':s.ch[st[-1]]=t[2:]
            elif t and t[0]=='}':st.pop()
            i+=1
        n=int(L[i+1].split()[1]);s.dt=float(L[i+2].split()[-1]);D=np.array([[float(x) for x in l.split()] for l in L[i+3:i+3+n]]);k=0;s.n=n;s.W=[];s.P=[]
        for j,nm in enumerate(s.names):
            pos=np.tile(s.off[j],(n,1));R=np.tile(np.eye(3),(n,1,1))
            for c in s.ch[j]:
                if 'position' in c:
                    pos=pos.copy();pos[:,'XYZ'.index(c[0])]=D[:,k]
                else:R=R@rot(c[0],np.radians(D[:,k]))
                k+=1
            p=s.par[j]
            if p<0:s.W.append(R);s.P.append(pos)
            else:s.W.append(s.W[p]@R);s.P.append(s.P[p]+np.einsum('nij,nj->ni',s.W[p],np.tile(s.off[j],(n,1)) if not any('pos' in c for c in s.ch[j]) else pos))
        s.i={n:k for k,n in enumerate(s.names)}
