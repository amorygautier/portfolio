import json,os,subprocess,sys,re
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
Image.MAX_IMAGE_PIXELS=None
SRC='../_source/'; OUT='../site/'
os.makedirs(OUT+'img',exist_ok=True); os.makedirs(OUT+'media',exist_ok=True)
B=json.load(open('blocks.json'))
VI={o['id']:o for o in json.load(open(SRC+'videos_info.json'))}
YT={}  # full id -> filename
for e in json.load(open(SRC+'youtube_map.json')): YT[e['id']]=e['file']
SKIP_HERO={'casino','lvmh','danone','doctissimo'}
LOOPS={'6c2e5002','7dcfe4df','8ff80b77','9056b7e6'}
def run(cmd): return subprocess.run(cmd,capture_output=True,text=True)
def do_img(args):
    key,n,f=args
    p=SRC+'media/images/'+f; ext=f.rsplit('.',1)[1].lower()
    base=f'{key}-{n:02d}'
    if ext=='gif':
        mp4=f'media/{base}.mp4'; poster=f'img/{base}.jpg'
        im=Image.open(p); w,h=im.size
        sc=min(1,720/max(w,1)); W=int(w*sc)//2*2; H=int(h*sc)//2*2
        r=run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',p,'-an','-vf',f'scale={W}:{H}:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','27','-preset','veryfast','-movflags','+faststart','-r','25',OUT+mp4])
        im.seek(0); im.convert('RGB').resize((W,H)).save(OUT+poster,quality=80,optimize=True,progressive=True)
        return dict(type='loop',src=mp4,poster=poster,w=W,h=H)
    im=Image.open(p); alpha=im.mode in ('RGBA','LA') or (im.mode=='P' and 'transparency' in im.info)
    if alpha:
        a=im.convert('RGBA').getchannel('A'); alpha= a.getextrema()[0]<250
    w,h=im.size; sc=min(1,1800/max(w,h)); W,H=int(w*sc),int(h*sc)
    if alpha:
        im=im.convert('RGBA').resize((W,H),Image.LANCZOS); out=f'img/{base}.png'; im.save(OUT+out,optimize=False)
    else:
        im=im.convert('RGB').resize((W,H),Image.LANCZOS); out=f'img/{base}.jpg'; im.save(OUT+out,quality=82,optimize=True,progressive=True)
    return dict(type='img',src=out,w=W,h=H)
def do_vid(args):
    key,n,v=args; short=v[:8]; o=VI[v]
    base=f'{key}-v{n:02d}'
    w,h=o['w'],o['h']
    if short in LOOPS:
        sc=min(1,720/w); W=int(w*sc)//2*2; H=int(h*sc)//2*2
        mp4=f'media/{base}.mp4'; poster=f'img/{base}.jpg'
        run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',SRC+f'media/videos/{v}.mp4','-an','-vf',f'scale={W}:{H},format=yuv420p','-c:v','libx264','-crf','27','-preset','veryfast','-movflags','+faststart',OUT+mp4])
        run(['ffmpeg','-nostdin','-loglevel','error','-y','-ss','0.5','-i',SRC+f'media/videos/{v}.mp4','-frames:v','1','-vf',f'scale={W}:{H}','-q:v','4',OUT+poster])
        return dict(type='loop',src=mp4,poster=poster,w=W,h=H)
    poster=f'img/{base}.jpg'
    sc=min(1,1280/max(w,h)); W=int(w*sc)//2*2; H=int(h*sc)//2*2
    t=round(o['dur']*0.15,2)
    run(['ffmpeg','-nostdin','-loglevel','error','-y','-ss',str(t),'-i',SRC+f'media/videos/{v}.mp4','-frames:v','1','-vf',f'scale={W}:{H}','-q:v','3',OUT+poster])
    return dict(type='yt',file=YT.get(v),poster=poster,w=w,h=h,dur=o['dur'])
jobs=[];plan={}
KEYS=sys.argv[1:] or list(B)
for key,toks in B.items():
    if key not in KEYS: continue
    items=[];n=0
    for i,t in enumerate(toks):
        if t[0]=='img':
            if i==0 and key in SKIP_HERO: continue
            n+=1; jobs.append(('img',len(items),key,n,t[1])); items.append(('media',None))
        elif t[0]=='vid':
            n+=1; jobs.append(('vid',len(items),key,n,t[1])); items.append(('media',None))
        else: items.append(('txt',t[1]))
    plan[key]=items
res={}
def work(j):
    kind,idx,key,n,x=j
    return (key,idx), (do_img((key,n,x)) if kind=='img' else do_vid((key,n,x)))
with ThreadPoolExecutor(4) as ex:
    for k,v in ex.map(work,jobs): res[k]=v
site={}
for key,items in plan.items():
    site[key]=[ ({'type':'txt','text':x[1]} if x[0]=='txt' else res[(key,i)]) for i,x in enumerate(items)]
for k,v in site.items(): json.dump(v,open(f'sb_{k}.json','w'),indent=1,ensure_ascii=False)
print('done',len(jobs))
