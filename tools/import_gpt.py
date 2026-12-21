# -*- coding: utf-8 -*-
"""GPT 결과를 갤러리에 넣는다.
    python3 tools/import_gpt.py <out 폴더> [<cards 폴더>]
out/style_GNN_<캐릭터>.png → img/style/GNN_<캐릭터>.webp
out/full_NNN_<캐릭터>.png  → img/full/src_NNN_<캐릭터>.webp   (긴 변 1200px, WebP 85) + img/thumb/ 목록용 썸네일(긴 변 480px)
cards/*.json               → data/cards/
끝나면 tools/build.py 를 다시 돌린다."""
import glob, os, re, shutil, subprocess, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1]
n = 0
for p in sorted(glob.glob(os.path.join(out, "**", "*.png"), recursive=True)):
    k = os.path.basename(p)[:-4]
    m1 = re.fullmatch(r"style_(G\d\d)_(haru|sia|moa|teacher)", k)
    m2 = re.fullmatch(r"full_(\d{3})_(haru|sia|moa|teacher)", k)
    if m1: dst = f"img/style/{m1[1]}_{m1[2]}.webp"
    elif m2: dst = f"img/full/src_{m2[1]}_{m2[2]}.webp"
    else: print("건너뜀", k); continue
    im = Image.open(p).convert("RGB"); im.thumbnail((1200, 1200), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.join(ROOT, dst)), exist_ok=True)
    im.save(os.path.join(ROOT, dst), "WEBP", quality=85)
    th = os.path.join(ROOT, dst.replace("img/", "img/thumb/", 1))
    os.makedirs(os.path.dirname(th), exist_ok=True)
    t = im.copy(); t.thumbnail((480, 480), Image.LANCZOS); t.save(th, "WEBP", quality=80); n += 1
if len(sys.argv) > 2:
    os.makedirs(os.path.join(ROOT, "data/cards"), exist_ok=True)
    for p in glob.glob(os.path.join(sys.argv[2], "*.json")):
        shutil.copy(p, os.path.join(ROOT, "data/cards"))
print("그림", n, "장 → WebP")
subprocess.run([sys.executable, os.path.join(ROOT, "tools/build.py")], check=True)
