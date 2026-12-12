import argparse
import json
import re
from faster_whisper import WhisperModel  # CPU int8 transcription

p = argparse.ArgumentParser()
p.add_argument("--audio", required=True)
p.add_argument("--ass", required=True)
p.add_argument("--srt", required=True)
p.add_argument("--json", required=True)
a = p.parse_args()

model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe(
    a.audio, beam_size=5, vad_filter=True, word_timestamps=True,
    condition_on_previous_text=False
)

def ts(seconds):
    cs = max(0, round(seconds * 100))
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, c = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"

def srt_ts(seconds):
    ms = max(0, round(seconds * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

all_segments = []
all_words = []
for seg in segments:
    words = []
    for w in (seg.words or []):
        token = (w.word or "").strip()
        if token:
            item = {"start": float(w.start), "end": float(w.end), "word": token}
            words.append(item)
            all_words.append(item)
    text = (seg.text or "").strip()
    if text:
        all_segments.append({"start": float(seg.start), "end": float(seg.end), "text": text, "words": words})

with open(a.json, "w", encoding="utf-8") as f:
    json.dump({"language": info.language, "language_probability": info.language_probability,
               "segments": all_segments}, f, ensure_ascii=False, indent=2)

# Build compact, word-synchronised subtitle cards, max 6 words per event.
groups = []
cur = []
for word in all_words:
    cur.append(word)
    token = word["word"]
    if len(cur) >= 6 or re.search(r"[.!?…]$", token):
        groups.append(cur)
        cur = []
if cur:
    groups.append(cur)

ass = [
    "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080",
    "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: Default,Arial,52,&H00FFFFFF,&H0000E6FF,&HCC07111B,&H6607111B,-1,0,0,0,100,100,0,0,1,3,1,2,150,150,132,1",
    "", "[Events]",
    "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
]
srt = []
for i, group in enumerate(groups, 1):
    start = group[0]["start"]
    end = max(group[-1]["end"], start + 0.25)
    karaoke = []
    plain = []
    for w in group:
        dur = max(8, round((w["end"] - w["start"]) * 100))
        safe = w["word"].replace("{", r"\{").replace("}", r"\}")
        karaoke.append(r"{\k" + str(dur) + "}" + safe)
        plain.append(safe)
    ass.append(f"Dialogue: 0,{ts(start)},{ts(end)},Default,,0,0,0,,{{\\fad(100,120)}}{' '.join(karaoke)}")
    srt.append(f"{i}\n{srt_ts(start)} --> {srt_ts(end)}\n{' '.join(plain)}\n")

with open(a.ass, "w", encoding="utf-8-sig") as f:
    f.write("\n".join(ass) + "\n")
with open(a.srt, "w", encoding="utf-8-sig") as f:
    f.write("\n".join(srt))

print(f"Detected language: {info.language} ({info.language_probability:.2f})")
print(f"Transcribed {len(all_words)} words in {len(all_segments)} speech segments")
