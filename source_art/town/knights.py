import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/hero',ROOT+'/town']
import sys;0
import warrior as WR
from human import *
def walker(mods,ph,armw=1):
    h=Human(mods)
    for d,s in(('l',ph),('r',-ph)):
        h.rot('thigh_'+d,(1,0,0),-20*s if s>0 else -14*s);h.rot('calf_'+d,(1,0,0),6 if s>0 else 26);h.rot('foot_'+d,(1,0,0),-4 if s>0 else 14)
    h.rot('spine_02',(0,0,1),5*ph)
    for d,s in(('l',-ph),('r',ph)):
        sg=1 if d=='l' else -1;a=h.pos('upperarm_'+d);h.arm(d,(a.x+sg*.12,a.y-.05-.16*s,a.z-.53+.03*abs(s)),(sg*.45,1,0));h.hand(d,(-.02*sg,-.15-.2*s,-1),(-.1*sg,-1,.1));h.curl(d,32,10)
    h.skin();return h
def knight(M0,pos,yaw,z,mods,cloth,skin,hair,style,weapon,ph,tag,beard=0,bulk=1.0):
    M=dict(M0);WR.hmats(M,cloth,skin,hair,tag=tag);h=walker(mods,ph);lift=-h.v[grp('body'),2].min();X=Matrix.Translation((pos[0],pos[1],z+lift+.012))@Matrix.Rotation(math.pi+yaw,4,'Z')
    k=WR.Knight(M,h,X);k.head(style,beard=beard);k.armour(bulk=bulk);y=h.pos('spine_03').y+.205*bulk
    if weapon=='longsword':k.weapon(weapon,Matrix.Translation((-.23,y,1.52))@Matrix.Rotation(math.radians(-32),4,'Y')@Matrix.Rotation(math.pi/2*0,4,'Z'))
    else:k.weapon(weapon,Matrix.Translation((-.02,y+.02,1.22))@Matrix.Rotation(math.radians(-30),4,'Y')@Matrix.Scale(.86,4))
    k.place();return k
