# -*- coding: utf-8 -*-
"""GPT 완성본을 기준(100점)으로 로컬·로컬+화풍의 여섯 항목 점수를 잰다. 기준값은 모두 이 갤러리에서 정한 예시값."""
import json, math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from measure import measure
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda f: json.load(open(os.path.join(ROOT, "data", f), encoding="utf-8"))
SETS = {"gpt": ("pose_full", "full"), "loc": ("pose_local", "local"), "st": ("pose_style_local", "style_local"), "rt": ("pose_ratio", "ratio")}
POSE = {s: (J(v[0] + ".json") if os.path.exists(os.path.join(ROOT, "data", v[0] + ".json")) else {}) for s, v in SETS.items()}
LIMB = [(5, 7), (7, 9), (6, 8), (8, 10), (11, 13), (13, 15), (12, 14), (14, 16), (5, 11), (6, 12)]
ok = lambda p: p[2] > .3
lin = lambda d, full: max(0.0, 100 - d / full * 100)      # 차이 0 = 100점, 차이 full = 0점

def feats(s, key):
    v = POSE[s].get(key)
    img = cv2.imread(os.path.join(ROOT, "img", SETS[s][1], key + ".webp"))
    if img is None: return None
    h, w = img.shape[:2]
    f = {"w": w, "h": h}
    # 색: 작게 줄여 k-means 5색(Lab), 채도·밝기·대비(0~100)
    sm = cv2.resize(img, (64, round(64 * h / w)), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(sm, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    _, lb, cen = cv2.kmeans(lab, 5, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, .5), 3, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lb.ravel(), minlength=5) / len(lb)
    o = np.argsort(-cnt)
    f["pal"] = [[round(float(x), 1) for x in cen[i]] for i in o]; f["share"] = [round(float(cnt[i]), 3) for i in o]
    f["pal_hex"] = ["#%02x%02x%02x" % tuple(int(c) for c in cv2.cvtColor(np.uint8([[cen[i]]]), cv2.COLOR_LAB2BGR)[0, 0][::-1]) for i in o]
    hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV); g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
    # 색감: 색상 18 × 채도 8 묶음의 색 분포(밝기는 빼고 셈) — Swain & Ballard(1991) 색 히스토그램 교집합
    hs = cv2.calcHist([cv2.cvtColor(cv2.resize(img, (128, round(128 * h / w)), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV)], [0, 1], None, [18, 8], [0, 180, 0, 256])
    f["hs"] = cv2.normalize(hs, hs, 1, 0, cv2.NORM_L1)
    f["sat"], f["bright"], f["contrast"] = float(hsv[..., 1].mean() / 2.55), float(g.mean() / 2.55), float(g.std() / 2.55)
    # 배경: 가장자리 띠(바깥 8%)의 평균 색과 무늬 정도
    b = max(2, round(.08 * sm.shape[1]))
    ring = np.ones(sm.shape[:2], bool); ring[b:-b, b:-b] = False
    L = cv2.cvtColor(sm, cv2.COLOR_BGR2LAB).astype(np.float32)
    f["bg"] = [float(x) for x in L[ring].mean(0)]   # 반올림하지 않음(검증에서 찾은 문제: 중간 반올림이 점수를 바꿈)
    f["bg_detail"] = float(g[ring].std() / 2.55)
    if v and v["people"]:
        kp = [[a * w / v["w"], c_ * h / v["h"], cf] for a, c_, cf in v["people"][0]]
        f["kp"] = [[a / w, c_ / h, cf] for a, c_, cf in kp]   # 신뢰도를 반올림하면 0.304가 0.30이 되어 문턱 0.3에서 빠짐 → 반올림 안 함
        pts = [p for p in kp if ok(p)]
        if len(pts) >= 5:
            xs, ys = [p[0] / w for p in pts], [p[1] / h for p in pts]
            f["box"] = [min(xs), min(ys), max(xs), max(ys)]
        if ok(kp[5]) and ok(kp[6]):
            sw = math.dist(kp[5][:2], kp[6][:2])
            hp = [kp[i] for i in (11, 12) if ok(kp[i])]
            if hp:
                mx = ((kp[5][0] + kp[6][0]) / 2, (kp[5][1] + kp[6][1]) / 2)
                hy = (sum(p[0] for p in hp) / len(hp), sum(p[1] for p in hp) / len(hp))
                f["turn"] = sw / max(1, math.dist(mx, hy))
            f["tilt"] = math.degrees(math.atan2(kp[6][1] - kp[5][1], kp[6][0] - kp[5][0]))
        m = measure(img, kp)
        if m.get("ok"): f["head_sh"] = m["head_sh"]
    return f

def angles(kp):
    if not kp: return None
    out = {}
    for i, j in LIMB:
        a, b = kp[i], kp[j]
        if ok(a) and ok(b): out[f"{i}-{j}"] = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    return out

SIG = np.array([.26, .25, .25, .35, .35, .79, .79, .72, .72, .62, .62, 1.07, 1.07, .87, .87, .89, .89]) / 10  # COCO 관절점별 허용 폭

def oks(G, X):
    """COCO OKS: 정답(GPT)에 보이는 관절점마다 exp(-거리²/(2·인물넓이·σ²))를 평균. 예측에 없는 점은 0."""
    g, x = G.get("kp_px"), X.get("kp_px")
    if not g or not x or "box" not in G: return None
    bx = G["box"]; area = (bx[2] - bx[0]) * G["w"] * (bx[3] - bx[1]) * G["h"] * .53   # 상자 넓이로 인물 넓이를 어림
    # 구도(위치·크기)는 구도 항목에서 따로 보므로, 예측 인물을 정답 인물의 가운데·키에 맞춘 뒤 잰다
    if "box" not in X: return None
    gb = [bx[0] * G["w"], bx[1] * G["h"], bx[2] * G["w"], bx[3] * G["h"]]
    xb = [X["box"][0] * X["w"], X["box"][1] * X["h"], X["box"][2] * X["w"], X["box"][3] * X["h"]]
    k = (gb[3] - gb[1]) / max(1, xb[3] - xb[1])
    gc, xc = ((gb[0] + gb[2]) / 2, (gb[1] + gb[3]) / 2), ((xb[0] + xb[2]) / 2, (xb[1] + xb[3]) / 2)
    vals = []
    for i in range(17):
        if not ok(g[i]): continue
        if not ok(x[i]): vals.append(0.0); continue
        d2 = (g[i][0] - (gc[0] + (x[i][0] - xc[0]) * k)) ** 2 + (g[i][1] - (gc[1] + (x[i][1] - xc[1]) * k)) ** 2
        vals.append(math.exp(-d2 / (2 * area * SIG[i] ** 2)))
    return float(np.mean(vals)) if len(vals) >= 5 else None

def ciede(a, b):
    from skimage.color import deltaE_ciede2000
    cv = lambda c: [c[0] * 100 / 255, c[1] - 128, c[2] - 128]   # OpenCV Lab → CIELAB
    return float(deltaE_ciede2000(np.array(cv(a)), np.array(cv(b))))

def score(G, X):
    """원점수(raw). 회귀형 항목은 0~100, 비율은 통과/불통과."""
    sc, why = {}, {}
    # 1 화풍(색감): 색상 18 × 채도 8 묶음 색 분포가 겹치는 넓이 (Swain & Ballard 1991 히스토그램 교집합)
    inter = float(cv2.compareHist(G["hs"], X["hs"], cv2.HISTCMP_INTERSECT))
    sc["color"] = inter * 100; why["color"] = {"overlap": round(inter, 3)}
    # 2 구도: 인물 상자 IoU (겹친 넓이 ÷ 합친 넓이, COCO 검출 평가와 같은 계산)
    if "box" in G and "box" in X:
        g, x = G["box"], X["box"]
        iw = max(0, min(g[2], x[2]) - max(g[0], x[0])); ih = max(0, min(g[3], x[3]) - max(g[1], x[1]))
        A = lambda b: (b[2] - b[0]) * (b[3] - b[1])
        iou = iw * ih / max(1e-6, A(g) + A(x) - iw * ih)
        sc["comp"] = iou * 100; why["comp"] = {"iou": round(iou, 3)}
    # 3 카메라(자체 방식): 몸을 돌린 정도(어깨너비÷몸통 길이, 차이 0.6이면 0점) 절반 + 어깨선 기울기(30°면 0점) 절반
    if "turn" in G and "turn" in X:
        dt = abs(G["turn"] - X["turn"]); dl = abs(G["tilt"] - X["tilt"]); dl = min(dl, 360 - dl)
        sc["cam"] = .5 * lin(dt, .6) + .5 * lin(dl, 30); why["cam"] = {"turn": round(dt, 2), "tilt": round(dl, 1)}
    # 4 포즈: COCO OKS × 100, 보조로 뼈 방향 차이
    o = oks(G, X)
    if o is not None:
        sc["pose"] = o * 100; why["pose"] = {"oks": round(o, 3)}
        ag, ax = angles(G.get("kp_px")), angles(X.get("kp_px"))
        if ag and ax:
            com = [k for k in ag if k in ax]
            if com:
                ds = [min(abs(ag[k] - ax[k]) % 360, 360 - abs(ag[k] - ax[k]) % 360) for k in com]
                why["pose"]["deg"] = round(float(np.mean(ds)), 1); why["pose"]["bones"] = len(com)
    # 6 배경(자체 방식): 가장자리 띠 평균 색 CIEDE2000(30이면 0점) 절반 + 무늬 정도 차이(20이면 0점) 절반
    bde = ciede(G["bg"], X["bg"]); bdt = abs(G["bg_detail"] - X["bg_detail"])
    sc["bg"] = .5 * lin(bde, 30) + .5 * lin(bdt, 20); why["bg"] = {"dE00": round(bde, 1), "detail": round(bdt, 1)}
    return sc, why

ITEMS = ["color", "comp", "cam", "pose", "bg"]

def prep(s, key, F):
    if key not in F:
        f = feats(s, key)
        if f and "kp" in f: f["kp_px"] = [[a * f["w"], b * f["h"], c] for a, b, c in f["kp"]]
        F[key] = f
    return F[key]

def scale(keys):
    """눈금: 0점 = 다른 원본의 GPT 그림과 견줄 때(중앙값), 100점 = 같은 원본·다른 캐릭터의 GPT 그림끼리(중앙값)."""
    import random
    random.seed(0); F = {}
    sids = sorted({k.split("_")[1] for k in keys}); ch = ["haru", "sia", "moa", "teacher"]
    hi = {i: [] for i in ITEMS}; lo = {i: [] for i in ITEMS}
    for n, sid in enumerate(sids):
        for a, b in [(0, 1), (1, 2), (2, 3), (3, 0)]:
            ka, kb = f"src_{sid}_{ch[a]}", f"src_{sid}_{ch[b]}"
            other = sids[(n + 1 + random.randrange(len(sids) - 1)) % len(sids)]
            kc = f"src_{other}_{ch[a]}"
            A, B, C = prep("gpt", ka, F), prep("gpt", kb, F), prep("gpt", kc, F)
            if A and B:
                for i, v in score(A, B)[0].items(): hi[i].append(v)
            if A and C:
                for i, v in score(A, C)[0].items(): lo[i].append(v)
    return {i: [round(float(np.median(lo[i])), 4), round(float(np.median(hi[i])), 4), len(lo[i]), len(hi[i])] for i in ITEMS}

def main():
    keys = list(POSE["gpt"])
    SC = scale(keys)
    out = {"_scale": SC}
    F = {s: {} for s in SETS}
    for n, key in enumerate(keys):
        G = prep("gpt", key, F["gpt"])
        row = {"gpt_hs": G.get("head_sh") if G else None, "gpt_box": G.get("box") if G else None}
        for s in ("loc", "st", "rt"):
            X = prep(s, key, F[s])
            if G and X:
                sc, why = score(G, X)
                nz = {i: round((v - SC[i][0]) / (SC[i][1] - SC[i][0]) * 100, 4) for i, v in sc.items()}
                sc = {i: round(v, 4) for i, v in sc.items()}   # 저장할 때만 반올림
                r = X.get("head_sh")
                row[s] = {"raw": sc, "n": nz, "why": why, "box": X.get("box"), "head_sh": r,
                          "ratio_pass": None if r is None else bool(.8 <= r <= 1.3)}
        out[key] = row
        if n % 80 == 0: print(n, key, row.get("st", {}).get("n"))
        for s in F: F[s].pop(key, None)
    json.dump(out, open(os.path.join(ROOT, "data", "scores.json"), "w", encoding="utf-8"), ensure_ascii=False)

if __name__ == "__main__":
    main()
