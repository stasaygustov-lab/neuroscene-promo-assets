import subprocess

DUR=35.7
# Scene order follows the narration: idea -> development -> Minimax results -> useful tool -> continuing work -> brand reveal.
clips=[
    ("pi-H3-DWD_00006_.mp4",0.2,5.10),
    ("stock_digital_tunnel.mp4",0.0,6.66),
    ("pi-H3-DWD_00006_.mp4",7.2,3.14),
    ("pi-H3-DWD_00009_.mp4",1.0,3.14),
    ("stock_glass_refraction.mp4",0.0,6.40),
    ("stock_particles.mp4",0.0,5.75),
    ("stock_light_beams.mp4",0.0,8.21),
]
xf=0.45
cmd=["ffmpeg","-y"]
for src,seek,duration in clips:
    cmd += ["-stream_loop","-1","-ss",str(seek),"-i",src]
cmd += ["-i","12.12.2026 20.10.mp3","-i","neuroscene_sfx.wav","-i","motion_overlay.mov","-i","neuroscene_music.wav"]
filt=[]
for i,(_,_,duration) in enumerate(clips):
    filt.append(f"[{i}:v]trim=duration={duration:.3f},setpts=PTS-STARTPTS,scale=1200:2134:force_original_aspect_ratio=increase,crop=1080:1920:(in_w-1080)/2:(in_h-1920)/2,fps=30,setsar=1,eq=contrast=1.08:saturation=1.10:brightness=-0.018,format=yuv420p,settb=AVTB[v{i}]")
last="v0"
transitions=["fade","smoothleft","fadeblack","smoothright","fade","circleopen"]
elapsed=clips[0][2]
for i in range(1,len(clips)):
    out=f"x{i}"
    offset=elapsed-xf
    filt.append(f"[{last}][v{i}]xfade=transition={transitions[i-1]}:duration={xf}:offset={offset:.3f}[{out}]")
    last=out
    elapsed += clips[i][2]-xf
filt.append(f"[{last}][{len(clips)+2}:v]overlay=shortest=1:format=auto,ass=voice_karaoke.ass,format=yuv420p[vout]")
vi=len(clips); si=vi+1; mi=vi+3
filt.append(f"[{vi}:a]highpass=f=75,lowpass=f=12500,acompressor=threshold=-18dB:ratio=2.2:attack=15:release=100,volume=1.0,afade=t=in:st=0:d=0.25,afade=t=out:st=29.7:d=0.7[voice]")
filt.append(f"[{si}:a]volume=0.16,aresample=48000[sfx]")
filt.append(f"[{mi}:a]volume=0.60,afade=t=in:st=0:d=1.8,afade=t=out:st=33.9:d=1.8[music]")
filt.append("[voice][sfx][music]amix=inputs=3:duration=longest:dropout_transition=0,alimiter=limit=0.92,afade=t=out:st=35.0:d=0.7[aout]")
cmd += ["-filter_complex",";".join(filt),"-map","[vout]","-map","[aout]","-t",str(DUR),"-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart","NeuroScene_Promo_Vertical_9x16.mp4"]
print("Rendering narration-aligned master with curated free stock footage and original AI footage")
subprocess.run(cmd,check=True)
probe=subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=width,height,r_frame_rate","-show_entries","format=duration","-of","json","NeuroScene_Promo_Vertical_9x16.mp4"],text=True)
print(probe)
