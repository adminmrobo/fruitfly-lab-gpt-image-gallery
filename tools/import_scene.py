# -*- coding: utf-8 -*-
"""GPT 앱 장면 카드 답(answers/*.txt)을 data/scene/src_NNN.json 으로 나눠 넣고 다시 빌드한다.
    python3 tools/import_scene.py <answers 폴더>"""
import glob, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, "data/scene"), exist_ok=True)
n = 0
for p in sorted(glob.glob(os.path.join(sys.argv[1], "*.txt"))):
    t = open(p, encoding="utf-8-sig").read()
    m = re.search(r"\{.*\}", t, re.S)
    if not m: print("JSON 없음", p); continue
    d = json.loads(m.group(0)).get("cards", {})
    for k, v in d.items():
        sid = re.sub(r"\D", "", k)[-3:]
        json.dump(v, open(os.path.join(ROOT, "data/scene", f"src_{sid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); n += 1
print("장면 카드", n, "개")
subprocess.run([sys.executable, os.path.join(ROOT, "tools/build.py")], check=True)
