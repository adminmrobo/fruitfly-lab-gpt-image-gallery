# 11개 카테고리 검증 — 사전 등록 설계(docs/category_validation_plan.md) 그대로 계산한다.
# 결과: data/category_validation.json
import json, os, glob, re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import silhouette_score, adjusted_rand_score
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED, NPERM, CONF = 20261224, 10000, 0.3
SG = json.load(open(f"{ROOT}/data/style_groups.json", encoding="utf-8"))
P = json.load(open(f"{ROOT}/data/pose.json", encoding="utf-8"))
IDS = sorted(SG["measured"])
GRP = {m: g for g, v in SG["groups"].items() for m in v["members"]}
LAB = np.array([GRP[s] for s in IDS])
SC = {s: json.load(open(f"{ROOT}/data/scene/src_{s}.json", encoding="utf-8")) for s in IDS}
N = len(IDS)
BODY = list(range(5, 17))
FLIP = {5: 6, 6: 5, 7: 8, 8: 7, 9: 10, 10: 9, 11: 12, 12: 11, 13: 14, 14: 13, 15: 16, 16: 15}

def main_person(v):
    """관절점 상자가 가장 큰 사람"""
    def area(p):
        pts = [(x, y) for x, y, c in p if c > CONF]
        if len(pts) < 2: return 0
        a = np.array(pts); return np.ptp(a[:, 0]) * np.ptp(a[:, 1])
    return max(v["people"], key=area)

# ---------- 포즈 ----------
def norm_pose(s):
    v = P[s]; kp = main_person(v); w, h = v["w"], v["h"]
    J = {i: np.array([kp[i][0] / w, kp[i][1] / h]) for i in BODY if kp[i][2] > CONF}
    if len(J) < 6: return None, "joints<6"
    sh = (J[5] + J[6]) / 2 if 5 in J and 6 in J else None
    hp = (J[11] + J[12]) / 2 if 11 in J and 12 in J else None
    if sh is None and hp is None: return None, "no center"
    c = hp if hp is not None else sh
    if sh is not None and hp is not None: sc, how = np.linalg.norm(sh - hp), "torso"
    elif sh is not None: sc, how = np.linalg.norm(J[5] - J[6]) * 1.5, "shoulder*1.5"
    else: return None, "no scale"
    if sc <= 1e-6: return None, "zero scale"
    return {i: (p - c) / sc for i, p in J.items()}, how

POSE = {}; POSE_NOTE = {}
for s in IDS:
    POSE[s], POSE_NOTE[s] = norm_pose(s)

def pose_dist(a, b):
    def d(A, B):
        com = [i for i in A if i in B]
        if len(com) < 4: return np.nan
        return float(np.mean([np.linalg.norm(A[i] - B[i]) for i in com]))
    Bm = {FLIP[i]: np.array([-p[0], p[1]]) for i, p in b.items()}
    x, y = d(a, b), d(a, Bm)
    return np.nanmin([x, y]) if not (np.isnan(x) and np.isnan(y)) else np.nan

D_pose = np.full((N, N), np.nan)
for i in range(N):
    for j in range(i + 1, N):
        if POSE[IDS[i]] is not None and POSE[IDS[j]] is not None:
            D_pose[i, j] = D_pose[j, i] = pose_dist(POSE[IDS[i]], POSE[IDS[j]])

# ---------- 배경 ----------
txt = [f'{SC[s].get("bg","")} {SC[s].get("light","")}' for s in IDS]
X = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit_transform(txt)
S_bg = (X @ X.T).toarray()

# ---------- 소품 ----------
def props(s):
    t = (SC[s].get("props") or "").strip().lower()
    if t in ("", "none"): return set()
    return {re.sub(r"s$", "", x.strip()) for x in t.split(",") if x.strip()}
PR = [props(s) for s in IDS]
S_pr = np.zeros((N, N))
for i in range(N):
    for j in range(N):
        a, b = PR[i], PR[j]
        S_pr[i, j] = 1.0 if not a and not b else (0.0 if not a or not b else len(a & b) / len(a | b))

# ---------- 인물 수 ----------
PPL = np.array([SC[s]["people"] for s in IDS])
S_pp = (PPL[:, None] == PPL[None, :]).astype(float)

# ---------- 구도 ----------
SHOT = {"waist": 1, "thigh": 2, "knee": 3, "full": 4, "long": 5}
F = []
for s in IDS:
    v = P[s]; kp = main_person(v)
    pts = np.array([(x / v["w"], y / v["h"]) for x, y, c in kp if c > CONF])
    cx, cy = pts[:, 0].mean() if len(pts) else np.nan, pts[:, 1].mean() if len(pts) else np.nan
    ht = np.ptp(pts[:, 1]) if len(pts) > 1 else np.nan
    F.append([SHOT.get(SC[s]["shot"], np.nan), SC[s]["yaw"], SC[s]["pitch"], cx, cy, ht])
F = np.array(F, float)
F = np.where(np.isnan(F), np.nanmean(F, 0), F)
Z = (F - F.mean(0)) / F.std(0)
D_comp = np.linalg.norm(Z[:, None] - Z[None], axis=2)

# ---------- 검정 ----------
iu = np.triu_indices(N, 1)
def delta(M, lab, kind):
    m = M[iu]; same = (lab[:, None] == lab[None, :])[iu]; ok = ~np.isnan(m)
    w, b = m[ok & same].mean(), m[ok & ~same].mean()
    return (b - w) if kind == "dist" else (w - b), w, b

def perm_test(M, kind, rng):
    obs, w, b = delta(M, LAB, kind)
    null = np.empty(NPERM)
    for k in range(NPERM):
        null[k] = delta(M, rng.permutation(LAB), kind)[0]
    p = (np.sum(null >= obs) + 1) / (NPERM + 1)
    z = (obs - null.mean()) / null.std()
    return dict(delta=float(obs), within=float(w), between=float(b), p=float(p), z=float(z),
                null_mean=float(null.mean()), null_sd=float(null.std()))

def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, min(1, (m - r) * ps[i])); adj[i] = run
    return adj

def as_dist(M, kind):
    D = M.copy() if kind == "dist" else 1 - M
    D = np.where(np.isnan(D), np.nanmean(D[iu]), D); np.fill_diagonal(D, 0); return (D + D.T) / 2

def run():
    rng = np.random.default_rng(SEED)
    crit = {"pose": (D_pose, "dist"), "background": (S_bg, "sim"), "props": (S_pr, "sim"), "composition": (D_comp, "dist")}
    res = {k: perm_test(M, kind, rng) for k, (M, kind) in crit.items()}
    adj = holm(np.array([res[k]["p"] for k in crit]))
    for k, a in zip(crit, adj):
        res[k]["p_holm"] = float(a); res[k]["supported"] = bool(a < 0.05 and res[k]["z"] >= 2.0)
    n_sup = sum(res[k]["supported"] for k in crit)
    rule = "3-4" if n_sup >= 3 else ("1-2" if n_sup >= 1 else "0")
    # 인물 수: 보고만
    pairs = [s for s in IDS if SC[s]["people"] == 2]
    ppl = dict(two_person=pairs, groups={s: GRP[s] for s in pairs}, delta=delta(S_pp, LAB, "sim")[0])
    # 탐색
    expl = {}
    for k, (M, kind) in crit.items():
        D = as_dist(M, kind)
        sil = float(silhouette_score(D, LAB, metric="precomputed"))
        cl = fcluster(linkage(squareform(D, checks=False), "ward"), 11, "maxclust")
        per = {}
        for g in sorted(set(LAB)):
            idx = np.where(LAB == g)[0]; sub = D[np.ix_(idx, idx)][np.triu_indices(len(idx), 1)]
            per[g] = float(sub.mean())
        expl[k] = dict(silhouette=sil, ward11_ari=float(adjusted_rand_score(LAB, cl)), within_by_group=per, overall=float(D[iu].mean()))
    pair_pose_missing = int(np.isnan(D_pose[iu]).sum())
    out = dict(plan="docs/category_validation_plan.md", seed=SEED, n_perm=NPERM, n=N,
               group_sizes={g: len(v["members"]) for g, v in SG["groups"].items()},
               criteria=res, n_supported=n_sup, rule=rule, people=ppl, exploratory=expl,
               notes=dict(pose_excluded=[s for s in IDS if POSE[s] is None],
                          pose_scale_shoulder=[s for s in IDS if POSE_NOTE[s] == "shoulder*1.5"],
                          pose_pairs_missing=pair_pose_missing, pose_pairs_total=len(iu[0]),
                          composition_imputed=int(np.isnan(np.array([[SHOT.get(SC[s]["shot"], np.nan)] for s in IDS], float)).sum())))
    json.dump(out, open(f"{ROOT}/data/category_validation.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out

if __name__ == "__main__":
    o = run()
    for k, r in o["criteria"].items():
        print(f'{k:12s} Δ={r["delta"]:.4f} z={r["z"]:.2f} p={r["p"]:.4f} holm={r["p_holm"]:.4f} {"지지" if r["supported"] else "-"}')
    print("지지된 기준", o["n_supported"], "→ 규칙", o["rule"]); print(o["notes"]); print(o["people"])
