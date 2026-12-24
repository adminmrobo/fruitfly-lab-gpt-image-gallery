# 탐색(사전 등록 밖): 포즈 기준의 민감도 — 어깨가 없어 몸통 길이를 못 잰 15장을 '몸 관절 위아래 길이'로 크기를 맞춰 넣어 다시 계산.
# 판정은 사전 등록 규칙(tools/validate_categories.py) 결과로만 하고, 이 값은 참고로만 보고한다.
import importlib.util, json, os, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location("v", os.path.join(ROOT, "tools/validate_categories.py")); v = importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
POSE = dict(v.POSE)
for s in v.IDS:
    if POSE[s] is None and v.POSE_NOTE[s] == "no scale":
        P = v.P[s]; kp = v.main_person(P); w, h = P["w"], P["h"]
        J = {i: np.array([kp[i][0] / w, kp[i][1] / h]) for i in v.BODY if kp[i][2] > v.CONF}
        c = (J[11] + J[12]) / 2; ys = np.array([p[1] for p in J.values()]); sc = np.ptp(ys) / 2.5
        POSE[s] = {i: (p - c) / sc for i, p in J.items()}
N = v.N; D = np.full((N, N), np.nan)
for i in range(N):
    for j in range(i + 1, N):
        if POSE[v.IDS[i]] is not None and POSE[v.IDS[j]] is not None:
            D[i, j] = D[j, i] = v.pose_dist(POSE[v.IDS[i]], POSE[v.IDS[j]])
r = v.perm_test(D, "dist", np.random.default_rng(v.SEED))
r["included"] = sum(1 for s in v.IDS if POSE[s] is not None)
r["note"] = "사전 등록 밖 탐색: 어깨가 없는 15장을 몸 관절 위아래 길이/2.5로 크기 맞춤"
out = json.load(open(f"{ROOT}/data/category_validation.json", encoding="utf-8")); out["exploratory"]["pose_sensitivity"] = r
json.dump(out, open(f"{ROOT}/data/category_validation.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(r)
