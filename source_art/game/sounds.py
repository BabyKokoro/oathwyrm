import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
"""Turns the downloaded CC0 files into small game files: python3 sounds.py <folder with the three songs> <unpacked RPG Sound Pack> <out>"""
import subprocess as sp,sys,glob,json,os,numpy as np
SRC,PACK,OUT=sys.argv[1:4];os.makedirs(OUT,exist_ok=True);SR=44100
def ff(*a):sp.run(['ffmpeg','-v','error','-y',*a],check=True)
one=lambda n:sorted(glob.glob(f'{SRC}/*{n}'))[-1]
for name,f,lufs,rate in(('music_town','CalmTownTheme.mp3',-20,'112k'),('music_inn','The_Old_Tower_Inn.mp3',-20,'112k'),('music_title','FantasyOrchestralTheme.mp3',-19,'112k')):
    ff('-i',one(f),'-map_metadata','-1','-vn','-af',f'loudnorm=I={lufs}:TP=-2:LRA=11','-ar',str(SR),'-codec:a','libmp3lame','-b:a',rate,'-joint_stereo','1',f'{OUT}/{name}.mp3')
PICK=dict(swing1='battle/swing',swing2='battle/swing2',swing3='battle/swing3',steel1='battle/sword-unsheathe2',steel2='battle/sword-unsheathe5',wood='inventory/wood-small',cloth='inventory/cloth',cloth2='inventory/cloth-heavy',gear='inventory/armor-light',bottle='inventory/bottle',drink='inventory/bubble3',click='interface/interface1',door='world/door',coin1='inventory/coin',coin2='inventory/coin2',coin3='inventory/coin3',magic='battle/magic1')
buf=[np.zeros(int(.1*SR),np.float32)];at=.1;tab={}
for k,f in PICK.items():
    raw=sp.run(['ffmpeg','-v','error','-i',f'{PACK}/{f}.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],check=True,capture_output=True).stdout;a=np.frombuffer(raw,np.float32).copy()
    loud=np.nonzero(np.abs(a)>.01*np.abs(a).max())[0];a=a[max(0,loud[0]-60):loud[-1]+400];a*=.8/np.abs(a).max();n=min(300,len(a)//4);a[-n:]*=np.linspace(1,0,n)
    tab[k]=[round(at,4),round(len(a)/SR,4)];gap=np.zeros(int(.12*SR),np.float32);buf+=[a,gap];at+=(len(a)+len(gap))/SR
x=np.concatenate(buf);p=sp.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-codec:a','libmp3lame','-b:a','96k',f'{OUT}/sounds.mp3'],stdin=sp.PIPE);p.communicate(x.tobytes());json.dump(tab,open(f'{OUT}/sounds.json','w'))
for f in sorted(glob.glob(OUT+'/*')):print(os.path.basename(f),os.path.getsize(f)//1024,'KB')
