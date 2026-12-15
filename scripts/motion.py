"""Procedural motion passes. Coordinates are fractions of the cropped source."""
import cv2 as cv
import numpy as np
from functools import lru_cache
from math import sin,cos,pi

@lru_cache(2)
def capture(path):
    cap=cv.VideoCapture(path)
    if not cap.isOpened(): raise ValueError('Cannot decode '+path)
    return cap

def video(path,sec,r,length):
    cap=capture(str(path))
    fps=cap.get(cv.CAP_PROP_FPS)
    start=r.get('in',0)
    speed=r.get('speed',1)
    if speed<=0 or start<0 or fps<=0: raise ValueError('Invalid speed, fps or in point')
    if (length*speed+start)*fps>cap.get(cv.CAP_PROP_FRAME_COUNT)+.1:
        raise ValueError('Clip too short: '+str(path))
    idx=int((sec*speed+start)*fps+1e-6)
    if int(cap.get(cv.CAP_PROP_POS_FRAMES))!=idx:
        cap.set(cv.CAP_PROP_POS_FRAMES,idx)
    ok,im=cap.read()
    if not ok: raise ValueError(f'Frame {idx} unavailable in {path}')
    if 'crop' in r:
        h,w=im.shape[:2]
        a,b,d,e=r['crop']
        if not 0<=a<d<=1 or not 0<=b<e<=1:raise ValueError(r)
        im=im[round(b*h):round(e*h),round(a*w):round(d*w)]
    return im

def animate(src,t,fx):
    im=src.copy()
    h,w=im.shape[:2]
    rng=np.random.default_rng(408)
    for f in fx:
        kind=f['type']
        x,y,r,b=f.get('box',[0,0,1,1])
        if not 0<=x<r<=1 or not 0<=y<b<=1:raise ValueError(f)
        l,u=int(w*x),int(h*y)
        roi=im[u:int(h*b),l:int(w*r)]
        H,W=roi.shape[:2]
        if kind=='water':
            Y,X=np.mgrid[:H,:W].astype('f')
            amp=np.minimum(1,np.minimum(X,W-X)/36)*np.minimum(1,Y/30)*f.get('strength',1)*w/1700
            v=np.sin(Y*.34+X*.023+t*4)+.7*np.sin(Y*.17-X*.04-t*3)
            roi[:]=cv.remap(roi,X+amp*v*2,Y+amp*v*1.4,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
        elif kind=='birds':
            for j in range(f.get('count',8)):
                a=j*.037
                px=W*(t*f.get('speed',.235)+.2-a)
                py=H*(.52+.14*sin(j*6.9)+.13*cos(t*1.4+j*.5)-.085*t)
                size=(.007+.004*cos(j*1.6))*w
                angle=.86*sin(10*t+j*1.7)
                if not 0<px<W:continue
                for sign in [-1,1]:
                    pts=[(px,py),(px+sign*size*.49,py-size*(.23+.43*angle)),(px+sign*size,py-size*angle),(px+sign*size*.45,py-size*(.08+.44*angle))]
                    cv.fillConvexPoly(roi,np.int32(np.array(pts)*16),(47,36,30),cv.LINE_AA,4)
        elif kind=='steam':
            Y,X=np.mgrid[0:1:120j,0:1:160j].astype('f')
            fog=0
            for i in range(5):
                z=Y*7+t*3+i*4
                d=X-(.17+.16*i+.065*np.sin(z)+.038*np.cos(z*1.8+Y*3))
                fog+=np.exp(-d*d/(.001+.006*(1-Y)))*(.62+.38*np.cos(z*1.3+X*6))
            mask=cv.resize(fog*np.sin(Y*pi)*.19,(W,H))[:,:,None]
            roi[:]=roi*(1-mask)+np.float32([216,242,255])*mask
        elif kind in ('leaves','snow'):
            leaf=kind=='leaves'
            layer=roi.copy()
            for a,d,s,q in rng.random((f.get('count',24 if leaf else 750),4)):
                z=t*(1+q)+a*16
                px=int((a+.07*sin(z)+t*.035)%1*W)
                py=int(((d+t*(.17+.19*s))%1)*H)
                radius=(.002+.004*s)*w
                if leaf:
                    cv.ellipse(layer,(px,py),(int(radius),max(1,int(radius*.56*abs(cos(3*z))))),z*85,0,360,(18,int(112+s*78),241),-1,cv.LINE_AA)
                else:cv.circle(layer,(px,py),int(radius*.36),(255,252,247),-1,cv.LINE_AA)
            cv.addWeighted(layer,.68,roi,.32,0,roi)
        else: raise ValueError(kind)
    return im
