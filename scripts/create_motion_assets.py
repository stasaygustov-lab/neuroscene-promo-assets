import math, random, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DURATION = 720, 1280, 30, 35.7
FONT = "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"
BOLD = "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
font_big = ImageFont.truetype(BOLD, 68)
font_mid = ImageFont.truetype(BOLD, 42)
font_small = ImageFont.truetype(FONT, 21)
random.seed(41)

particles = []
for _ in range(72):
    particles.append((random.random()*W, random.random()*H, random.uniform(0.35,1.3),
                      random.uniform(0, math.tau), random.randint(1,3)))

def smooth(x):
    x=max(0.0,min(1.0,x))
    return x*x*(3-2*x)

def text_center(draw, text, y, font, fill, spacing=8):
    box=draw.multiline_textbbox((0,0), text, font=font, spacing=spacing, align="center", stroke_width=0)
    x=(W-(box[2]-box[0]))/2
    draw.multiline_text((x,y), text, font=font, fill=fill, spacing=spacing, align="center")

cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
     "-an","-c:v","qtrle","-pix_fmt","argb","motion_overlay.mov"]
proc=subprocess.Popen(cmd, stdin=subprocess.PIPE)

for frame in range(round(DURATION*FPS)):
    t=frame/FPS
    im=Image.new("RGBA",(W,H),(0,0,0,0))
    d=ImageDraw.Draw(im,"RGBA")

    # Sparse cinematic particle field, deliberately not a technical HUD.
    for x0,y0,s,phase,r in particles:
        x=(x0 + math.sin(t*0.22+phase)*25 + t*(5+s*3)) % W
        y=(y0 + math.cos(t*0.18+phase)*34 - t*(3+s*2)) % H
        a=int(24+26*(0.5+0.5*math.sin(t*0.8+phase)))
        rr=max(1,int(r*s))
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(104,226,255,a))

    # A few broad flowing light ribbons, low opacity.
    for k in range(3):
        pts=[]
        for j in range(33):
            u=j/32
            x=u*W + math.sin(t*0.32+k*1.7+u*5.0)*58
            y=H*(0.25+k*0.22)+math.sin(u*math.pi*2+t*0.28+k)*82
            pts.append((int(x),int(y)))
        d.line(pts,fill=(73,206,244,13),width=3)

    # restrained glass-like accent behind title during chapter entrances
    chapters=[
      (0.65,5.08,"AN IDEA","BECOMES REALITY","01  /  IMAGINE"),
      (5.08,11.76,"NEUROSCENE","AI VIDEO CREATION","02  /  CREATE"),
      (11.76,18.04,"MINIMAX H3","VISUAL RESULTS","03  /  GENERATE"),
      (18.04,24.44,"MORE THAN","GENERATION","04  /  CREATE MORE"),
      (24.44,35.7,"YOUR IDEAS","YOUR VISUAL WORLD","05  /  NEUROSCENE"),
    ]
    for start,end,line1,line2,kicker in chapters:
        if start <= t < end:
            local=t-start
            fade=smooth(min(local/0.55,(end-t)/0.42 if end-t<0.42 else 1))
            alpha=int(226*fade)
            # titles stay off the center of the source image, with generous negative space
            y=int(270 + (1-smooth(local/0.55))*34)
            # small, subtle glass plate, only for the first 0.9 seconds
            plate_alpha=int(26*fade) if local<0.95 else 0
            d.rounded_rectangle((45,y-34,W-45,y+208),radius=22,
                                fill=(5,13,22,plate_alpha),
                                outline=(100,220,245,int(25*fade)),width=1)
            text_center(d,kicker,y,font_small,(128,231,249,int(190*fade)))
            text_center(d,line1,y+47,font_big,(255,255,255,alpha))
            text_center(d,line2,y+132,font_mid,(151,235,250,int(alpha*0.96)))
            # one short light sweep through the title on entrance
            if local<0.8:
                sx=int(-180+(W+360)*smooth(local/0.8))
                d.line((sx,y+115,sx+110,y+115),fill=(170,245,255,int(90*fade)),width=3)
            break

    # End-card lockup: clean wordmark, no fake app UI.
    if 31.0 <= t <= 35.7:
        f=smooth((t-31.0)/0.8)
        a=int(245*f)
        d.rounded_rectangle((70,760,650,1010),radius=30,fill=(4,12,20,int(42*f)),
                            outline=(100,225,250,int(65*f)),width=2)
        text_center(d,"NEUROSCENE",825,font_big,(255,255,255,a))
        text_center(d,"YOUR IDEAS. YOUR VISUAL WORLD.",925,font_small,(156,233,248,a))

    proc.stdin.write(im.tobytes())

proc.stdin.close()
code=proc.wait()
if code:
    raise SystemExit(code)
print("Created original 35.7-second cinematic particle, light-ribbon and kinetic-type overlay.")
