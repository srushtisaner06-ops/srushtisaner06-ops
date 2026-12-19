"""Draw local decorative GIFs from scratch. Optional: pip install pillow; run from repo root."""
from pathlib import Path
import math, random
from PIL import Image, ImageDraw, ImageFont

OUT=Path(__file__).resolve().parents[1]/'assets'
BG='#101611'; GOLD='#c6a263'; CREAM='#e8dcc0'; MOSS='#6d8550'; DIM='#495339'; RUST='#793d43'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
ITALIC='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf'
def font(size,italic=False):
    try: return ImageFont.truetype(ITALIC if italic else FONT,size)
    except OSError: return ImageFont.load_default(size=size)
def centered(d,txt,xy,f,color):
    d.text(xy,txt,font=f,fill=color,anchor='mm')
def save(frames,durations,path):
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=True,disposal=2)

# Arrow that crosses a narrow band and strikes a royal seal. Every frame is local.
w,h=960,84
frames=[]; durations=[]
for n in range(59):
    im=Image.new('RGB',(w,h),BG); d=ImageDraw.Draw(im)
    d.rounded_rectangle((3,3,w-4,h-4),radius=11,outline=DIM,width=1)
    d.line((24,42,936,42),fill='#444633',width=1)
    for x,sgn in ((22,1),(936,-1)):
        for j in range(4):
            xx=x+sgn*(j*20+12); yy=42+(-1 if j%2 else 1)*8
            d.line((x+sgn*j*20,42,xx,yy),fill=MOSS,width=2)
            d.ellipse((xx-3,yy-2,xx+3,yy+2),fill=MOSS)
    tx=852; cy=42
    d.ellipse((tx-22,cy-22,tx+22,cy+22),fill='#19261b',outline=GOLD,width=2)
    d.ellipse((tx-15,cy-15,tx+15,cy+15),outline='#75623f',width=1)
    d.polygon([(tx-10,cy+5),(tx-12,cy-7),(tx-6,cy-3),(tx,cy-11),(tx+6,cy-3),(tx+12,cy-7),(tx+10,cy+5)],fill=GOLD)
    d.line((tx-10,cy+9,tx+10,cy+9),fill=GOLD,width=2)
    progress=min(1,max(0,(n-7)/32)); x=int(95+progress*735)
    for i in range(11):
        px=x-76-i*8; py=42+math.sin(i*2+n*.3)*7
        if px>24:
            col=['#46391f','#5b492b','#8a6b3d'][i%3]
            d.ellipse((px-2,py-2,px+2,py+2),fill=col)
    d.line((x-65,42,x-2,42),fill='#e5c37e',width=3)
    d.polygon([(x+12,42),(x-6,34),(x-2,42),(x-6,50)],fill=CREAM)
    d.polygon([(x-65,42),(x-79,32),(x-57,36),(x-48,42),(x-57,48),(x-79,52)],fill=GOLD)
    if n>=39:
        p=(n-39)/20
        for i in range(10):
            angle=i*math.tau/10; rad=16+28*p; xx=tx+math.cos(angle)*rad; yy=cy+math.sin(angle)*rad
            size=max(1,4*(1-p)); d.ellipse((xx-size,yy-size,xx+size,yy+size),fill=GOLD if p<.55 else DIM)
    frames.append(im); durations.append(55 if n<39 else 75)
save(frames,durations,OUT/'arrow-flight.gif')

# Typing loop. Frame-by-frame GIF is reliable even when SVG animation is disabled.
frames=[]; durations=[]
lines=['Not born with magic. Built my own.','Turning curiosity into creation.','One commit closer to my kingdom.']
for line in lines:
    f=font(29,True)
    for length in list(range(1,len(line)+1,2))+[len(line)]:
        im=Image.new('RGB',(960,75),BG); d=ImageDraw.Draw(im)
        d.line((12,64,948,64),fill=DIM,width=1)
        text=line[:length]+' |'; centered(d,text,(480,35),f,CREAM)
        frames.append(im);durations.append(1800 if length==len(line) else 65)
    for length in range(len(line)-2,0,-4):
        im=Image.new('RGB',(960,75),BG); d=ImageDraw.Draw(im);d.line((12,64,948,64),fill=DIM,width=1)
        centered(d,line[:length]+' |',(480,35),f,CREAM);frames.append(im);durations.append(45)
save(frames,durations,OUT/'royal-typing.gif')
