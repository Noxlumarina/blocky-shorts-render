#!/usr/bin/env python3
import math, os
from PIL import Image, ImageDraw, ImageFilter

W,H,FPS,SECONDS = 720,1280,30,5
OUT="test-output"
os.makedirs(OUT,exist_ok=True)

def poly(d, pts, fill, outline=None):
    d.polygon(pts, fill=fill)
    if outline: d.line(pts+[pts[0]], fill=outline, width=2)

def box(d, cx, cy, w, h, depth, front, side, top=None, outline=(50,55,65)):
    # front-facing block with a visible right side and top
    dx=depth
    poly(d,[(cx-w/2,cy-h/2),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2),(cx-w/2,cy+h/2)],front,outline)
    poly(d,[(cx+w/2,cy-h/2),(cx+w/2+dx,cy-h/2-dx*.45),(cx+w/2+dx,cy+h/2-dx*.45),(cx+w/2,cy+h/2)],side,outline)
    if top:
        poly(d,[(cx-w/2,cy-h/2),(cx+w/2,cy-h/2),(cx+w/2+dx,cy-h/2-dx*.45),(cx-w/2+dx,cy-h/2-dx*.45)],top,outline)

def limb(d, a, b, width, color, shade=None):
    # tapered rectangular limb between two joints
    ax,ay=a; bx,by=b
    vx,vy=bx-ax,by-ay
    length=max(1,math.hypot(vx,vy))
    px,py=-vy/length*width/2,vx/length*width/2
    pts=[(int(ax+px),int(ay+py)),(int(ax-px),int(ay-py)),(int(bx-px),int(by-py)),(int(bx+px),int(by+py))]
    poly(d,pts,color,(55,58,66))
    if shade:
        poly(d,[pts[1],pts[2],(int(bx-px*.35),int(by-py*.35)),(int(ax-px*.35),int(ay-py*.35))],shade)

def draw_frame(i):
    t=i/FPS
    im=Image.new("RGB",(W,H),(120,183,239))
    d=ImageDraw.Draw(im)
    # sky and distant green hills
    d.rectangle((0,0,W,650),fill=(105,174,235))
    poly(d,[(0,590),(110,490),(240,570),(380,465),(530,565),(720,470),(720,780),(0,780)],(84,157,94))
    # perspective street and sidewalks
    poly(d,[(0,760),(720,760),(720,1280),(0,1280)],(174,178,166))
    poly(d,[(250,710),(470,710),(720,1280),(0,1280)],(94,101,108))
    poly(d,[(0,710),(250,710),(0,1280)],(199,199,184))
    poly(d,[(470,710),(720,710),(720,1280)],(199,199,184))
    # lane marks
    for k in range(5):
        y=760+k*130
        ww=5+k*4
        x=360
        d.rectangle((x-ww,y,x+ww,y+55+k*8),fill=(226,220,175))
    # simple blocky houses in perspective
    for side in (-1,1):
        for j in range(3):
            scale=1-j*.22
            x=(30+j*95) if side<0 else (690-j*95)
            base=735-j*62
            bw=int(145*scale); bh=int(190*scale)
            col=(238,213,167) if (j+side)%2 else (207,220,227)
            box(d,x,base-bh//2,bw,bh,int(24*scale),col,(177,171,155),(249,231,194))
            # roof
            poly(d,[(x-bw//2-3,base-bh),(x,base-bh-int(65*scale)),(x+bw//2+25,base-bh-int(65*scale)),(x+bw//2,base-bh)],(139,75,58),(80,60,55))
            d.rectangle((x-int(18*scale),base-int(75*scale),x+int(18*scale),base-int(15*scale)),fill=(100,158,194),outline=(70,80,85),width=2)
    # character approaches from distance to foreground
    p=min(1,t/4.5)
    s=.38+.88*p
    cx=360+int(math.sin(t*1.3)*8*p)
    ground=850+int(300*p)
    headw=int(58*s); headh=int(62*s)
    torso_w=int(66*s); torso_h=int(94*s)
    limb_swing=math.sin(t*2*math.pi*1.15)
    hip_y=ground-int(135*s)
    shoulder_y=hip_y-int(88*s)
    # legs, swinging opposite
    leg_len=78*s
    for sign,phase in [(-1,1),(1,-1)]:
        swing=limb_swing*phase*24*s
        start=(cx+int(sign*14*s),hip_y)
        knee=(cx+int(sign*16*s+swing*.45),hip_y+int(leg_len*.52))
        foot=(cx+int(sign*18*s+swing),ground-int(7*s))
        limb(d,start,knee,int(24*s),(48,116,112),(34,88,87))
        limb(d,knee,foot,int(25*s),(48,116,112),(34,88,87))
        # block shoe
        box(d,foot[0]+int(7*s),foot[1],int(37*s),int(18*s),int(9*s),(47,52,61),(31,35,43),(76,81,91))
    # arms
    for sign,phase in [(-1,-1),(1,1)]:
        swing=limb_swing*phase*20*s
        a=(cx+int(sign*torso_w*.48),shoulder_y+int(8*s))
        b=(cx+int(sign*torso_w*.66+swing),shoulder_y+int(68*s))
        c=(cx+int(sign*torso_w*.70+swing*1.2),shoulder_y+int(105*s))
        limb(d,a,b,int(22*s),(207,158,115),(177,126,91))
        limb(d,b,c,int(20*s),(207,158,115),(177,126,91))
    # torso and neck
    box(d,cx,hip_y-int(torso_h/2),torso_w,torso_h,int(13*s),(47,157,151),(31,119,115),(74,184,175))
    d.rectangle((cx-int(10*s),shoulder_y-int(8*s),cx+int(10*s),shoulder_y+int(8*s)),fill=(194,145,105))
    # square head with simple face
    hy=shoulder_y-int(headh*.58)
    box(d,cx,hy,headw,headh,int(10*s),(202,151,109),(171,119,83),(226,177,132))
    eye_y=hy-int(3*s)
    for ex in (-1,1):
        d.rectangle((cx+int(ex*13*s)-int(3*s),eye_y-int(2*s),cx+int(ex*13*s)+int(3*s),eye_y+int(4*s)),fill=(35,39,45))
    d.line((cx-int(7*s),hy+int(15*s),cx+int(7*s),hy+int(15*s)),fill=(105,62,52),width=max(1,int(2*s)))
    # soft ground shadow
    overlay=Image.new("RGBA",(W,H),(0,0,0,0))
    od=ImageDraw.Draw(overlay)
    od.ellipse((cx-int(70*s),ground-int(3*s),cx+int(70*s),ground+int(12*s)),fill=(25,30,35,65))
    im=Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB")
    return im

for n in range(FPS*SECONDS):
    draw_frame(n).save(f"{OUT}/frame_{n:04d}.png", optimize=True)
print(f"Rendered {FPS*SECONDS} silent vertical frames")
