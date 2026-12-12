import subprocess
DUR=35.7
sources=["pi-H3-DWD_00006_.mp4","pi-H3-DWD_00009_.mp4"]
clips=[(0,.2),(1,1.0),(0,3.8),(1,4.6),(0,7.2),(1,8.0),(0,10.5)]
seg=5.5; xf=.45
cmd=["ffmpeg","-y"]
for src,seek in clips: cmd += ["-stream_loop","-1","-ss",str(seek),"-i",sources[src]]
cmd += ["-i","12.12.2026 20.10.mp3","-i","neuroscene_sfx.wav","-i","motion_overlay.mov","-i","neuroscene_music.wav"]
f=[]
for i in range(len(clips)):
 f.append(f"[{i}:v]trim=duration={seg},setpts=PTS-STARTPTS,scale=1200:2134:force_original_aspect_ratio=increase,crop=1080:1920:(in_w-1080)/2:(in_h-1920)/2,fps=30,setsar=1,eq=contrast=1.08:saturation=1.10:brightness=-0.018,format=yuv420p,settb=AVTB[v{i}]")
last="v0"
transitions=["fade","smoothleft","fadeblack","smoothright","fade","circleopen"]
for i in range(1,len(clips)):
 out=f"x{i}"; f.append(f"[{last}][v{i}]xfade=transition={transitions[i-1]}:duration={xf}:offset={i*(seg-xf):.3f}[{out}]"); last=out
f.append(f"[{last}][{len(clips)+2}:v]overlay=shortest=1:format=auto,ass=voice_karaoke.ass,format=yuv420p[vout]")
vi=len(clips); si=vi+1; mi=vi+3
f.append(f"[{vi}:a]adelay=450|450,highpass=f=75,lowpass=f=12500,acompressor=threshold=-18dB:ratio=2.2:attack=15:release=100,volume=1.0,afade=t=in:st=0:d=.25,afade=t=out:st=29.7:d=.7[voice]")
f.append(f"[{si}:a]volume=0.16,aresample=48000[sfx]")
f.append(f"[{mi}:a]volume=0.60,afade=t=in:st=0:d=1.8,afade=t=out:st=33.9:d=1.8[music]")
f.append("[voice][sfx][music]amix=inputs=3:duration=longest:dropout_transition=0,alimiter=limit=0.92,afade=t=out:st=35.0:d=.7[aout]")
cmd += ["-filter_complex",";".join(f),"-map","[vout]","-map","[aout]","-t",str(DUR),"-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart","NeuroScene_Promo_Vertical_9x16.mp4"]
print("Rendering complete master")
subprocess.run(cmd,check=True)
probe=subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=width,height,r_frame_rate","-show_entries","format=duration","-of","json","NeuroScene_Promo_Vertical_9x16.mp4"],text=True)
print(probe)
