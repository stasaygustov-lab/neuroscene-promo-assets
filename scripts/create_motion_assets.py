import math, random, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DURATION = 720, 1280, 30, 35.7
FONT = "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"
BOLD = "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
font_big = ImageFont.truetype(BOLD, 68)
font_mid = ImageFont.truetype(BOLD, 40)
font_small = ImageFont.truetype(FONT, 19)
random.seed(41)

particles = [(random.random()*W, random.random()*H, random.uniform(.35,1.3),
              random.uniform(0, math.tau), random.randint(1,3)) for _ in range(52)]

def smooth(x):
    x=max(0.0,min(1.0,x))
    return x*x*(3-2*x)

def text_center(draw, text, y, font, fill):
    box=draw.textbbox((0,0), text, font=font)
    x=(W-(box[2]-box[0]))/2
    draw.text((x,y), text, font=font, fill=fill)

chapters=[
    (0.65,5.08,"AN IDEA","BECOMES REALITY","01 / IMAGINE"),
    (5.08,11.76,"NEUROSCENE","AI VIDEO CREATION","02 / CREATE"),
    (11.76,18.04,"MINIMAX H3","VISUAL RESULTS","03 / GENERATE"),
    (18.04,24.44,"MORE THAN","GENERATION","04 / BUILD"),
    (24.44,30.70,"YOUR IDEAS","YOUR VISUAL WORLD","05 / EXPLORE"),
]

cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
     "-an","-c:v","qtrle","-pix_fmt","argb","motion_overlay.mov"]
proc=subprocess.Popen(cmd, stdin=subprocess.PIPE)

for frame in range(round(DURATION*FPS)):
    t=frame/FPS
    im=Image.new("RGBA",(W,H),(0,0,0,0))
    d=ImageDraw.Draw(im,"RGBA")

    # Sparse particles and a few soft light ribbons, kept behind the footage.
    for x0,y0,s,phase,r in particles:
        x=(x0+math.sin(t*.22+phase)*23+t*(4+s*2))%W
        y=(y0+math.cos(t*.18+phase)*30-t*(2+s))%H
        a=int(15+19*(.5+.5*math.sin(t*.8+phase)))
        rr=max(1,int(r*s))
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(115,225,250,a))
    for k in range(2):
        pts=[]
        for j in range(29):
            u=j/28
            x=u*W+math.sin(t*.30+k*1.8+u*5)*45
            y=H*(.31+k*.28)+math.sin(u*math.pi*2+t*.25+k)*58
            pts.append((int(x),int(y)))
        d.line(pts,fill=(73,206,244,10),width=2)

    # Editorial title cards: enter, hold briefly, then disappear.
    for start,end,line1,line2,kicker in chapters:
        local=t-start
        if 0 <= local < 2.15:
            fade_in=smooth(local/.34)
            fade_out=1.0-smooth((local-1.62)/.53) if local>1.62 else 1.0
            f=max(0.0,min(1.0,fade_in*fade_out))
            a=int(238*f)
            y=int(235+(1-smooth(local/.42))*24)
            plate_a=int(25*f)
            d.rounded_rectangle((38,y-24,W-38,y+195),radius=18,
                                fill=(5,13,22,plate_a),
                                outline=(100,220,245,int(20*f)),width=1)
            text_center(d,kicker,y,font_small,(128,231,249,int(185*f)))
            text_center(d,line1,y+42,font_big,(255,255,255,a))
            text_center(d,line2,y+124,font_mid,(151,235,250,int(a*.94)))
            # Single restrained sweep on entrance.
            if local<.48:
                sx=int(-150+(W+300)*smooth(local/.48))
                d.line((sx,y+110,sx+95,y+110),fill=(170,245,255,int(72*f)),width=2)
            break

    # End card takes over only after the spoken sign-off.
    if 31.0 <= t <= 35.7:
        f=smooth((t-31.0)/.85)
        a=int(248*f)
        d.rounded_rectangle((52,735,668,1000),radius=28,
                            fill=(4,12,20,int(50*f)),
                            outline=(100,225,250,int(58*f)),width=2)
        text_center(d,"NEUROSCENE",810,font_big,(255,255,255,a))
        text_center(d,"YOUR IDEAS. YOUR VISUAL WORLD.",910,font_small,(156,233,248,a))
        # Soft halo sweep across the lockup.
        if t<33.2:
            sx=int(-160+(W+320)*smooth((t-31.0)/2.2))
            d.line((sx,865,sx+130,865),fill=(155,238,255,int(38*f)),width=3)

    proc.stdin.write(im.tobytes())

proc.stdin.close()
code=proc.wait()
if code:
    raise SystemExit(code)
print("Created restrained editorial title reveals, sparse particles and final brand lockup.")
