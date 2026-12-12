import math, random, subprocess
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=720,1280,30,35.7
REG="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f_title=ImageFont.truetype(BOLD,66); f_sub=ImageFont.truetype(REG,25); f_brand=ImageFont.truetype(BOLD,72); f_tag=ImageFont.truetype(REG,25)
random.seed(77)
particles=[(random.random()*W,random.random()*H,random.uniform(.5,1.5),random.random()*math.tau) for _ in range(38)]
def smooth(x):
 x=max(0,min(1,x)); return x*x*(3-2*x)
def centered(d,txt,y,font,fill,max_width=640):
 size=font.size
 path=BOLD if font.path==BOLD else REG
 while size>24:
  candidate=ImageFont.truetype(path,size)
  b=d.textbbox((0,0),txt,font=candidate)
  if b[2]-b[0]<=max_width:
   font=candidate; break
  size-=2
 b=d.textbbox((0,0),txt,font=font)
 d.text(((W-(b[2]-b[0]))/2,y),txt,font=font,fill=fill)
chapters=[(1.45,"ДАВНО ХОТЕЛ","СОЗДАТЬ СВОЁ"),(5.45,"НЕЙРОСЦЕНА","ВИДЕО С ПОМОЩЬЮ ИИ"),(12.05,"МОДЕЛЬ MINIMAX H3","РЕЗУЛЬТАТЫ ГЕНЕРАЦИИ"),(18.35,"НЕ ПРОСТО ВИДЕО","УДОБНЫЙ ИНСТРУМЕНТ"),(25.55,"РАБОТА ПРОДОЛЖАЕТСЯ","СКОРО ПОКАЖУ РЕЗУЛЬТАТ")]
cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","qtrle","-pix_fmt","argb","motion_overlay.mov"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for n in range(round(DUR*FPS)):
 t=n/FPS; im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im,"RGBA")
 for x,y,r,ph in particles:
  xx=(x+math.sin(t*.25+ph)*22+t*2.1)%W; yy=(y+math.cos(t*.18+ph)*26)%H
  a=int(10+13*(.5+.5*math.sin(t*.7+ph))); rr=max(1,int(r))
  d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=(120,220,245,a))
 pts=[(int(j/33*W),int(H*.77+math.sin(j/33*math.pi*2+t*.35)*22)) for j in range(34)]
 d.line(pts,fill=(100,215,245,9),width=2)
 for start,a,b in chapters:
  q=t-start
  if 0<=q<2.05:
   alpha=smooth(q/.28)*(1-smooth((q-1.55)/.5) if q>1.55 else 1); A=int(230*alpha); yy=210+int((1-smooth(q/.35))*18)
   d.rounded_rectangle((34,yy-18,W-34,yy+158),radius=22,fill=(5,13,22,int(36*alpha)),outline=(135,225,245,int(48*alpha)),width=2)
   centered(d,a,yy+18,f_title,(255,255,255,A),max_width=630); centered(d,b,yy+101,f_sub,(165,228,245,int(A*.92)),max_width=620)
   if q<.55:
    sx=int(-150+(W+300)*smooth(q/.55)); d.line((sx,yy+84,sx+110,yy+84),fill=(190,245,255,int(90*alpha)),width=3)
   break
 if t>=31.05:
  z=smooth((t-31.05)/.75); A=int(255*z); d.rectangle((0,0,W,H),fill=(3,8,16,int(238*z)))
  cx,cy=W//2,570
  for rad,al in ((205,18),(174,25),(145,35)):
   d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),outline=(93,205,238,int(al*z)),width=2)
  centered(d,"НЕЙРОСЦЕНА",700,f_brand,(255,255,255,A)); centered(d,"ТВОИ ИДЕИ. ТВОЙ МИР.",808,f_tag,(155,224,242,A))
  d.line((170,885,550,885),fill=(112,220,245,int(100*z)),width=2)
 p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait(): raise SystemExit("motion overlay render failed")
print("Created Russian-language motion graphics overlay.")
