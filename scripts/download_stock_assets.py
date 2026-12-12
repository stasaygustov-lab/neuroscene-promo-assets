import json, re, time
from pathlib import Path
import requests

# Pexels clips individually marked Free on their public pages.
ASSETS = [
    {"id":6602733,"file":"stock_glass_refraction.mp4","role":"glass/refraction transition"},
    {"id":36999006,"file":"stock_digital_tunnel.mp4","role":"futuristic geometric digital tunnel for the NeuroScene development passage"},
    {"id":31929817,"file":"stock_particles.mp4","role":"dynamic light particles"},
    {"id":12546743,"file":"stock_light_beams.mp4","role":"3D light-beam motion graphic"},
]
HEADERS={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"}
session=requests.Session()
session.headers.update(HEADERS)
manifest=[]
for item in ASSETS:
    page=f"https://www.pexels.com/video/{item['id']}/"
    download=f"https://www.pexels.com/download/video/{item['id']}/"
    out=Path(item["file"])
    response=session.get(download,allow_redirects=True,timeout=90)
    ctype=response.headers.get("content-type","").lower()
    data=response.content
    if len(data)<100_000 or ("video" not in ctype and not data[:16].startswith(b"\x00\x00\x00")):
        # Some Pexels routes return a landing page; extract the original MP4 URL.
        html=session.get(page,timeout=60).text
        matches=re.findall(r'https?:\\\\?/{2}videos[.]pexels[.]com/video-files/[^" ]+?[.]mp4[^" ]*',html)
        if not matches:
            matches=re.findall(r'https://videos[.]pexels[.]com/video-files/[^" ]+?[.]mp4[^" ]*',html)
        if not matches:
            raise RuntimeError(f"Could not resolve free Pexels MP4 for {item['id']} (download response {ctype}, {len(data)} bytes)")
        direct=matches[0].replace("\\/", "/").replace("&amp;","&")
        response=session.get(direct,timeout=120)
        response.raise_for_status()
        data=response.content
    if len(data)<100_000:
        raise RuntimeError(f"Downloaded stock clip {item['id']} is unexpectedly small ({len(data)} bytes)")
    out.write_bytes(data)
    item["source_page"]=page
    item["license"]="Pexels License; page marked Free; free commercial use, modification permitted; attribution not required"
    item["bytes"]=len(data)
    manifest.append(item)
    print(f"Downloaded {item['file']}: {len(data):,} bytes")
Path("stock_asset_licenses.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
