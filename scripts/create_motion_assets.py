import subprocess
from PIL import Image, ImageDraw, ImageFont

W,H,FPS,DUR=720,1280,30,35.7
REG="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f_title=ImageFont.truetype(BOLD,66)
f_sub=ImageFont.truetype(REG,25)
f_brand=ImageFont.truetype(BOLD,72)

def smooth(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

def centered(draw,txt,y,font,fill,max_width=650):
    size=font.size
    path=BOLD if font.path==BOLD else REG
    while size>24:
        candidate=ImageFont.truetype(path,size)
        bounds=draw.textbbox((0,0),txt,font=candidate)
        if bounds[2]-bounds[0]<=max_width:
            font=candidate
            break
        size-=2
    bounds=draw.textbbox((0,0),txt,font=font)
    draw.text((((W-(bounds[2]-bounds[0]))/2),y),txt,font=font,fill=fill)

chapters=[
    (1.35,"ОТ ЗАМЫСЛА К РЕАЛЬНОСТИ",""),
    (5.30,"НЕЙРОСЦЕНА","ВИДЕО С ПОМОЩЬЮ ИИ"),
    (12.00,"МОДЕЛЬ MINIMAX H3","РЕЗУЛЬТАТЫ ГЕНЕРАЦИИ"),
    (18.25,"БОЛЬШЕ, ЧЕМ","ГЕНЕРАЦИЯ"),
]
cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","qtrle","-pix_fmt","argb","motion_overlay.mov"]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for frame in range(round(DUR*FPS)):
    t=frame/FPS
    image=Image.new("RGBA",(W,H),(0,0,0,0))
    draw=ImageDraw.Draw(image,"RGBA")
    for start,title,subtitle in chapters:
        q=t-start
        if 0<=q<2.05:
            alpha=smooth(q/.28)*(1-smooth((q-1.55)/.5) if q>1.55 else 1)
            opacity=int(245*alpha)
            y=250+int((1-smooth(q/.35))*14)
            centered(draw,title,y,f_title,(255,255,255,opacity))
            if subtitle:
                centered(draw,subtitle,y+88,f_sub,(190,220,235,int(opacity*.92)))
            break
    if t>=31.05:
        fade=smooth((t-31.05)/.75)
        image.alpha_composite(Image.new("RGBA",(W,H),(3,8,16,int(250*fade))))
        draw=ImageDraw.Draw(image,"RGBA")
        centered(draw,"НЕЙРОСЦЕНА",700,f_brand,(255,255,255,int(255*fade)))
    proc.stdin.write(image.tobytes())
proc.stdin.close()
if proc.wait():
    raise SystemExit("motion overlay render failed")
print("Created clean Russian typography overlay without decorative particles, lines or panels.")
