import subprocess

DUR=35.7
XF=0.25
# Story-led sequence: supplied AI generations remain the visual focus.
# Pexels glass, light-beam and particle footage are brief visual bridges,
# matched to the narration about building NeuroScene and AI generation.
# Total source duration = DUR + (len(base)-1)*XF for exact 35.7s output.
base=[
    ("pi-H3-DWD_00006_.mp4",0.2,1.04),
    ("pi-H3-DWD_00006_.mp4",1.3,3.80),
    ("stock_glass_refraction.mp4",0.4,1.65),
    ("pi-H3-DWD_00009_.mp4",0.5,4.00),
    ("pi-H3-DWD_00006_.mp4",5.2,2.50),
    ("stock_light_beams.mp4",0.8,1.65),
    ("pi-H3-DWD_00009_.mp4",5.1,4.00),
    ("stock_particles.mp4",0.6,1.65),
    ("pi-H3-DWD_00006_.mp4",8.0,4.00),
    ("stock_light_beams.mp4",2.4,1.65),
    ("pi-H3-DWD_00009_.mp4",9.0,4.00),
    ("pi-H3-DWD_00006_.mp4",11.0,4.25),
    ("pi-H3-DWD_00009_.mp4",11.5,4.26),
]
clips=[(src,seek,duration+(XF if i<len(base)-1 else 0)) for i,(src,seek,duration) in enumerate(base)]
cmd=["ffmpeg","-y"]
for src,seek,duration in clips:
    cmd += ["-stream_loop","-1","-ss",str(seek),"-i",src]
cmd += ["-i","12.12.2026 20.10.mp3","-i","neuroscene_sfx.wav","-i","motion_overlay.mov","-i","neuroscene_music.wav"]
filt=[]
for i,(_,_,duration) in enumerate(clips):
    filt.append(f"[{i}:v]trim=duration={duration:.3f},setpts=PTS-STARTPTS,scale=1200:2134:force_original_aspect_ratio=increase,crop=1080:1920:(in_w-1080)/2:(in_h-1920)/2,fps=30,setsar=1,eq=contrast=1.08:saturation=1.10:brightness=-0.018,format=yuv420p,settb=AVTB[v{i}]")
last="v0"
transitions=["fade","smoothleft","fadeblack","smoothright","fade","smoothleft","fade","smoothright","fade","smoothleft","fade","smoothright"]
elapsed=clips[0][2]
for i in range(1,len(clips)):
    out=f"x{i}"
    offset=elapsed-XF
    filt.append(f"[{last}][v{i}]xfade=transition={transitions[i-1]}:duration={XF}:offset={offset:.3f}[{out}]")
    last=out
    elapsed += clips[i][2]-XF
filt.append(f"[{len(clips)+2}:v]scale=1080:1920[overlay_full]")
filt.append(f"[{last}][overlay_full]overlay=shortest=1:format=auto,ass=voice_karaoke.ass,format=yuv420p[vout]")
vi=len(clips); si=vi+1; mi=vi+3
filt.append(f"[{vi}:a]highpass=f=75,lowpass=f=12500,acompressor=threshold=-18dB:ratio=2.2:attack=15:release=100,volume=1.0,afade=t=in:st=0:d=0.25,afade=t=out:st=30.0:d=0.19[voice]")
filt.append(f"[{si}:a]volume=0.16,aresample=48000[sfx]")
filt.append(f"[{mi}:a]volume=0.60,afade=t=in:st=0:d=1.8,afade=t=out:st=33.9:d=1.8[music]")
filt.append("[voice][sfx][music]amix=inputs=3:duration=longest:dropout_transition=0,alimiter=limit=0.92,afade=t=out:st=35.0:d=0.7[aout]")
cmd += ["-filter_complex",";".join(filt),"-map","[vout]","-map","[aout]","-t",str(DUR),"-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart","NeuroScene_Promo_Vertical_9x16.mp4"]
print("Rendering the director-led timeline with supplied AI clips and contextual Pexels bridges.")
subprocess.run(cmd,check=True)
probe=subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=width,height,r_frame_rate","-show_entries","format=duration","-of","json","NeuroScene_Promo_Vertical_9x16.mp4"],text=True)
print(probe)
