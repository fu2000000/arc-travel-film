import cv2 as c, numpy as np, subprocess as sp, json, argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from functools import lru_cache
from motion import video, animate
c.setNumThreads(5)
W,H=1920,1080
assets=Path(__file__).resolve().parents[1]/'assets'
ap=argparse.ArgumentParser()
ap.add_argument('plan',type=Path)
ap.add_argument('--preview',action='store_true')
ap.add_argument('--check',action='store_true')
args=ap.parse_args()
root=args.plan.resolve().parent
cfg=json.loads(args.plan.read_text(encoding='utf-8-sig'))
rows=cfg['shots']
N=len(rows)
if not N:raise ValueError('No shots')
weights=cfg.get('weights',[82,41,82,81,82,82,55,54,68,82,55,54,82] if N==13 else [1]*N)
if len(weights)!=N or min(weights)<=0:raise ValueError('Invalid weights')
total=round(30*float(cfg.get('seconds',30)))
cuts=np.rint(np.cumsum([0]+weights)*total/sum(weights)).astype(int).tolist()
if min(np.diff(cuts))<22:raise ValueError('Allow more time per shot')
names=[r['cn'] for r in rows]
en=[r['en'].upper() for r in rows]
styles={'red':('b1',1.22,-.196,.524,.98,.354),'stone':('b4',1.29,-.252,.568,.52,.349),'brick':('b6',1.17,-.071,.56,.92,.338)}
for r in rows:
 if r['mode'] not in [*styles,'natural','wide','detail']:raise ValueError(r)
 if r['mode']!='detail' and not (r['cn'].strip() and r['en'].strip()):raise ValueError(r)
if not any(r['mode'] in [*styles,'natural'] for r in rows):raise ValueError('Missing arc compositions')
def fontpath(key,default):
 path=root/cfg.get(key,'C:/Windows/Fonts/'+default)
 if not path.is_file():raise FileNotFoundError(path)
 return str(path)
cnfont=fontpath('cnfont','STSONG.TTF')
enfont=fontpath('enfont','timesbd.ttf')
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def caption(i):
 im=Image.new('RGBA',(1500,260));d=ImageDraw.Draw(im)
 dark=rows[i].get('dark',False)
 color=(40,25,19,255) if dark else (255,250,231,255)
 for line,font,size,gap,y in [(names[i],cnfont,106 if i==0 else 62,18 if i==0 else 13,105),(en[i],enfont,24 if i==0 else 22,5,184 if i==0 else 166)]:
  f=ImageFont.truetype(font,size)
  widths=[f.getlength(l) for l in line]
  x=(1500-sum(widths)-gap*(len(line)-1))/2
  if x<4:raise ValueError('Shorten title '+line)
  for l,w in zip(line,widths):
   if not dark:d.text((x+1,y+2),l,font=f,anchor='lm',fill=(0,0,0,130),stroke_width=1)
   d.text((x,y),l,font=f,anchor='lm',fill=color,stroke_width=int(font==cnfont))
   x+=w+gap
 return np.array(im)[:,:,[2,1,0,3]].copy()
caps=[caption(i) for i in range(N)]
def title(out,i,op):
 if op<=0:return
 y=round(H*rows[i].get('y',.16))-105+round((1-op)*10)
 if not 0<=y<=H-260:raise ValueError('Invalid title y')
 a=caps[i];b=out[y:y+260,210:1710]
 m=a[:,:,3:]*np.float32(op/255)
 b[:]=b+(a[:,:,:3].astype('float32')-b)*m
if args.check:
 print(f'{N} shots, {total} frames, {total/30}s, {W}x{H}, titles OK. Media not checked.')
 raise SystemExit
@lru_cache(3)
def source(i):
 r=rows[i]
 with Image.open(root/r['file']) as im:
  im=ImageOps.exif_transpose(im)
  w,h=im.size
  if 'crop' in r:
   a,b,d,e=r['crop']
   if not(0<=a<d<=1 and 0<=b<e<=1):raise ValueError(r)
   im=im.crop((round(a*w),round(b*h),round(d*w),round(e*h)))
  im.thumbnail((3840,3840))
  return c.cvtColor(np.asarray(im.convert('RGB')),c.COLOR_RGB2BGR)
def move(im,s,x,y):
 return c.warpAffine(im,np.array([[s,0.,x],[0.,s,y]]),(W,H),flags=c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
@lru_cache(3)
def arch(mode):
 n,z,top,rx,ry,peak=styles[mode]
 im=c.imdecode(np.fromfile(assets/(n+'.png'),np.uint8),1)
 fg=move(im,W*z/im.shape[1],W*(1-z)/2,H*top)
 Y,X=np.ogrid[:H,:W]
 q=((X-W/2)/(rx*W))**2+((Y/H-peak-ry)/ry)**2
 m=np.clip((1-q)*240+.5,0,1).astype('float32')
 return fg,m,1-m,peak
def frame(i,k):
 r=rows[i];mode=r['mode']
 t=np.clip((k-cuts[i])/(cuts[i+1]-cuts[i]),0,1)
 u=.6*t+.4*smooth(t)
 path=root/r['file']
 isvideo=path.suffix.lower() in ('.mp4','.mov','.avi','.mkv','.webm','.m4v')
 length=cuts[i+1]-cuts[i]
 sec=min(length-1,max(0,k-cuts[i]))/30
 im=video(path,sec,r,length/30) if isvideo else source(i)
 if r.get('effects'):im=animate(im,sec,r['effects'])
 h,w=im.shape[:2]
 start,end=r.get('zoom',[1,1] if isvideo else [1.07,1.01] if i%2==0 else [1.01,1.07])
 z=max(1,start+(end-start)*u)
 ax,ay=r.get('anchor',[.5,.5])
 if not(0<=ax<=1 and 0<=ay<=1):raise ValueError(r)
 peak=arch(mode)[3] if mode in styles else 0
 s=max(W/w,H*(1-peak)/h)*z
 y=H*peak+(H*(1-peak)-h*s)*ay
 out=move(im,s,(W-w*s)*ax,y)
 if mode in styles:
  fg,m,inv,_=arch(mode)
  out=c.blendLinear(out,fg,m,inv)
 if mode!='detail':
  title(out,i,smooth((k-cuts[i]-1)/9)*smooth((cuts[i+1]-k-2)/9))
 return out
samples=[c.resize(frame(i,(cuts[i]+cuts[i+1])//2),(448,252),interpolation=c.INTER_AREA) for i in range(N)]
samples.extend([np.zeros_like(samples[0])]*((-N)%3))
grid=np.vstack([np.hstack(samples[j:j+3]) for j in range(0,len(samples),3)])
c.imencode('.jpg',grid)[1].tofile(root/'preview.jpg')
if args.preview:raise SystemExit
audio=root/cfg['music'] if cfg.get('music') else assets/'journey.m4a'
out=root/'film.mp4'
if out.exists():raise FileExistsError(out)
duration=total/30
cmd='ffmpeg -v error -n -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -stream_loop -1 -i'.split()+[str(audio),'-af',f'afade=t=out:st={duration-.8}:d=0.8','-t',str(duration)]+'-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -c:a aac -b:a 224k -movflags +faststart'.split()+[str(out)]
p=sp.Popen(cmd,stdin=sp.PIPE)
try:
 for k in range(total):
  i=int(np.searchsorted(cuts,k,side='right'))-1
  f=frame(i,k)
  j=i+1 if cuts[i+1]-k<=5 else i
  if 0<j<N and abs(k-cuts[j])<=5 and rows[j].get('fade',rows[j]['mode']!='detail' and rows[j-1]['mode']!='detail'):
   w=smooth((k-cuts[j]+5)/10)
   f=c.addWeighted(frame(j-1,k) if i==j else f,1-w,frame(j,k) if i!=j else f,w,0)
  p.stdin.write(f.tobytes())
finally:
 p.stdin.close()
 result=p.wait()
if result:raise RuntimeError('Encoding failed')
streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]))['streams']
v,a=streams[:2]
if (v['width'],v['height'],int(v['nb_frames']),a['codec_type'])!=(W,H,total,'audio') or abs(float(a['duration'])-duration)>.04:raise RuntimeError('Stream check failed')
(root/'timeline.json').write_text(json.dumps([dict(r,start=cuts[i]/30,end=cuts[i+1]/30) for i,r in enumerate(rows)],ensure_ascii=False,indent=2),encoding='utf8')
print(out, total,'frames verified')
