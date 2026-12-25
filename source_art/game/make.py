import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
import sys,pickle,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import export as X
from moves import moves
X.moves=moves
if __name__=='__main__':
    for g in(sys.argv[1] if len(sys.argv)>1 else 'mf'):
        h,parts,C=X.character(g);print(g,{k:len(a['i'])//3 for k,a in parts.items()},{k:(round(c['dur'],2),round(c['speed'],2)) for k,c in C.items()})
