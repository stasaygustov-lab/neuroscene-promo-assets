import math, wave
from array import array

SR=48000
DUR=35.7
N=int(SR*DUR)
# Original atmospheric electronic bed: slow minor-key pad, restrained pulse, no vocals.
# D minor / Bb / F / C progression, deliberately sparse under the spoken narration.
chords=[
    (0.0,8.0,[146.83,174.61,220.00,293.66]),
    (8.0,16.0,[116.54,146.83,174.61,233.08]),
    (16.0,24.0,[130.81,164.81,196.00,261.63]),
    (24.0,35.7,[130.81,164.81,196.00,261.63]),
]
frames=array("h")
for i in range(N):
    t=i/SR
    chord=next(c for c in chords if c[0] <= t < c[1])
    local=t-chord[0]
    fade_in=min(1.0,local/1.8)
    fade_out=min(1.0,(chord[1]-t)/1.3)
    env=max(0.0,min(fade_in,fade_out))
    pad=0.0
    for j,f in enumerate(chord[2]):
        # Slow independent detuning creates width without harshness.
        pad += math.sin(2*math.pi*f*t + 0.12*math.sin(2*math.pi*0.07*t+j))*0.16
        pad += math.sin(2*math.pi*(f*2.003)*t+j*0.7)*0.025
    # Subtle pulse at 85 BPM, kept low so speech remains clear.
    pulse=(0.5+0.5*math.sin(2*math.pi*(85/60)*t- math.pi/2))**5
    bass=math.sin(2*math.pi*55*t)*pulse*0.055
    # Gentle rise toward the product reveal and final brand card.
    rise=0.65+0.35*min(1.0,t/24.0)
    value=(pad*0.13+bass)*env*rise
    # Fade final tail.
    if t>34.2:
        value*=max(0.0,(35.7-t)/1.5)
    q=max(-0.95,min(0.95,value))
    v=int(q*32767)
    frames.append(v)
    frames.append(int(v*0.96))

with wave.open("neuroscene_music.wav","wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(frames.tobytes())
print("Created original 35.7-second atmospheric electronic music bed.")
