# -*- coding: utf-8 -*-
"""비율 보정판(로컬 서버 run_ratio.py 결과)을 갤러리 자료로 옮긴다.
    python3 tools/import_ratio.py <out_21 폴더> <ratio_log.csv> <yolo 재측정 json> [--redo <rx 폴더>]
  · 그림: img/ratio/src_<원본>_<캐릭터>.webp (긴 변 1200) · img/thumb/ratio/ (긴 변 480). 두 명 그림은 두 자리에 같은 그림.
  · 관절점: data/pose_ratio.json — 갤러리와 같은 YOLO11-pose로 다시 잰 값(서버 rtmlib 값과 섞지 않음)
  · 기록: data/ratio.json — 작업마다 시도(시드·초·서버 판정), 재측정 머리/어깨, 결함 표시
결함으로 표시한 작업은 그림을 싣지 않고 점수에서도 뺀다(다시 그린 rx_ 그림이 오면 그것으로 바꿈)."""
import csv, json, os, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFECT = {  # 2026-12-24 눈으로 확인한 결함(보정 전 로컬 + 화풍과 견줌)
    "rt_516_moa": "배경이 사라짐", "rt_520_moa": "배경이 사라짐", "rt_548_sia": "배경이 사라짐", "rt_553_haru": "배경이 사라짐",
    "rt_577_haru": "배경이 사라짐", "rt_580_haru": "배경이 사라짐", "rt_584_moa": "배경이 사라짐", "rt_588_haru": "배경이 사라짐",
    "rt_587_teacher": "배경이 사라짐(엷어짐)", "rt_542_teacher": "포즈 가이드가 그림에 그려짐", "rt_557_moa_teacher": "인물 중복"}

def gkeys(k):
    p = k.split("_")[1:]
    return [f"src_{p[0]}_{c}" for c in p[1:]]

def main(out, logp, yolop, redo=None):
    Y = json.load(open(yolop)); R = {}
    for r in csv.DictReader(open(logp, encoding="utf-8")):
        d = R.setdefault(r["key"], {"tries": []})
        d["tries"].append({"try": int(r["try"]), "seed": int(r["seed"]), "sec": float(r["seconds"]),
                           "head_sh_server": float(r["head_sh"]) if r["head_sh"] else None, "verdict": r["verdict"], "chosen": r["chosen"] == "chosen"})
    os.makedirs(os.path.join(ROOT, "img/ratio"), exist_ok=True); os.makedirs(os.path.join(ROOT, "img/thumb/ratio"), exist_ok=True)
    for f in os.listdir(os.path.join(ROOT, "img/ratio")):
        if f.startswith("rt_"): os.remove(os.path.join(ROOT, "img/ratio", f))
    for f in os.listdir(os.path.join(ROOT, "img/thumb/ratio")):
        if f.startswith("rt_"): os.remove(os.path.join(ROOT, "img/thumb/ratio", f))
    pose, meta = {}, {}
    for k, d in R.items():
        if not k.startswith("rt_"): continue
        use = k
        if redo and k in DEFECT and os.path.exists(os.path.join(redo, "rx" + k[2:] + ".png")):
            use = "rx" + k[2:]
        d["defect"] = DEFECT.get(k) if use == k else None
        d["redo_of_defect"] = DEFECT.get(k) if use != k else None
        if use != k and use in R:  # 다시 그린 작업: 시도 기록을 rx_ 기록으로 바꾸고, 앞 기록은 따로 둔다
            d["tries_before_redo"] = d["tries"]; d["tries"] = R[use]["tries"]
        y = Y.get(use) or {}
        d["yolo_head_sh"] = (y.get("m") or {}).get("head_sh") if (y.get("m") or {}).get("ok") else None
        d["gallery_keys"] = gkeys(k)
        if d["defect"]:
            meta[k] = d; continue
        src = os.path.join(redo if use != k else out, use + ".png")
        im = Image.open(src).convert("RGB"); W0, H0 = im.size
        a = im.copy(); a.thumbnail((1200, 1200)); w, h = a.size
        b = im.copy(); b.thumbnail((480, 480))
        for g in d["gallery_keys"]:
            a.save(os.path.join(ROOT, "img/ratio", g + ".webp"), quality=86)
            b.save(os.path.join(ROOT, "img/thumb/ratio", g + ".webp"), quality=80)
            pose[g] = {"w": w, "h": h, "people": [[[round(x * w / W0, 1), round(yy * h / H0, 1), round(c, 3)] for x, yy, c in y["kp"]]] if y.get("kp") else []}
        meta[k] = d
    json.dump(pose, open(os.path.join(ROOT, "data/pose_ratio.json"), "w"), separators=(",", ":"))
    json.dump(meta, open(os.path.join(ROOT, "data/ratio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("작업", len(meta), "· 실은 자리", len(pose), "· 결함", sum(1 for d in meta.values() if d["defect"]))

if __name__ == "__main__":
    a = sys.argv[1:]; redo = None
    if "--redo" in a: i = a.index("--redo"); redo = a[i + 1]; a = a[:i] + a[i + 2:]
    main(*a, redo=redo)
