# -*- coding: utf-8 -*-
"""점수 분석 페이지 analysis.html 빌드.   python3 tools/build_analysis.py
점수는 tools/score.py 가 만든 data/scores.json, 사실값은 data/analysis_facts.json 을 쓴다."""
import collections, html, json, math, os, re
import numpy as np, cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda f: json.load(open(os.path.join(ROOT, "data", f), encoding="utf-8"))
E = html.escape
S = J("scores.json"); SCALE = S.pop("_scale")
FACT = J("analysis_facts.json")
PF, PL, PS = J("pose_full.json"), J("pose_local.json"), J("pose_style_local.json")
SL = J("style_local.json")
CH = [("haru", "하루"), ("sia", "시아"), ("moa", "모아"), ("teacher", "작화선생")]
KO = dict(CH)
AUTHOR = '글 · 안상선 ((주)M-Robo 대표) · <a href="https://adminmrobo.github.io/who_am_i/who_am_i.html">저자 소개</a>'
IT = [("color", "화풍(색감)"), ("comp", "구도"), ("cam", "카메라"), ("pose", "포즈"), ("bg", "배경")]
DIR = {"gpt": "full", "loc": "local", "st": "style_local", "rt": "ratio"}
PR = J("pose_ratio.json") if os.path.exists(os.path.join(ROOT, "data/pose_ratio.json")) else {}
POSES = {"gpt": PF, "loc": PL, "st": PS, "rt": PR}
COL = {"gpt": "#e8590c", "loc": "#2b6cb0", "st": "#6741d9", "rt": "#2b8a3e"}
LAB = {"gpt": "GPT", "loc": "로컬", "st": "로컬 + 화풍", "rt": "비율 보정"}

def med(s, i, kind="n", keys=None):
    xs = [r[s][kind][i] for k, r in S.items() if s in r and i in r[s][kind] and (keys is None or k in keys)]
    return float(np.median(xs)) if xs else float("nan"), len(xs)

def overall(s, keys=None):
    xs = [np.mean(list(r[s]["n"].values())) for k, r in S.items() if s in r and r[s]["n"] and (keys is None or k in keys)]
    return float(np.median(xs)), len(xs)

def ratio_rate(s, keys=None):
    xs = [r[s]["ratio_pass"] for k, r in S.items() if s in r and r[s]["ratio_pass"] is not None and (keys is None or k in keys)]
    return sum(xs), len(xs)

_sz = {}
def tsize(s, key):
    p = os.path.join(ROOT, "img/thumb", DIR[s], key + ".webp")
    if p not in _sz:
        _sz[p] = Image.open(p).size
    return _sz[p]

LIMBS = [(5, 7), (7, 9), (6, 8), (8, 10), (5, 6), (5, 11), (6, 12), (11, 12), (11, 13), (13, 15), (12, 14), (14, 16), (0, 5), (0, 6)]

def bones(s, key, w, h, color, width=3):
    v = POSES[s].get(key)
    if not v or not v["people"]:
        return ""
    k = [[a / v["w"] * w, b / v["h"] * h, c] for a, b, c in v["people"][0]]
    out = [f'<line x1="{k[i][0]:.1f}" y1="{k[i][1]:.1f}" x2="{k[j][0]:.1f}" y2="{k[j][1]:.1f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
           for i, j in LIMBS if k[i][2] > .3 and k[j][2] > .3]
    out += [f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{width + 1}" fill="#fff" stroke="{color}" stroke-width="2"/>' for p in k if p[2] > .3]
    return "".join(out)

def pic(s, key, extra="", cap=None, cls="pic"):
    w, h = tsize(s, key)
    cap = cap if cap is not None else f'<b style="color:{COL[s]}">{LAB[s]}</b> · src_{key.split("_")[1]} · {KO[key.split("_")[2]]}'
    return (f'<figure class="{cls}"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{E(LAB[s])} {key}">'
            f'<image href="img/thumb/{DIR[s]}/{key}.webp" width="{w}" height="{h}"/>{extra(w, h) if callable(extra) else extra}</svg>'
            f'<figcaption>{cap}</figcaption></figure>')

def boxsvg(s, key, w, h, color):
    b = S[key]["gpt_box"] if s == "gpt" else S[key][s]["box"]
    if not b:
        return ""
    return f'<rect x="{b[0]*w:.1f}" y="{b[1]*h:.1f}" width="{(b[2]-b[0])*w:.1f}" height="{(b[3]-b[1])*h:.1f}" fill="{color}22" stroke="{color}" stroke-width="3" stroke-dasharray="8 4"/>'

def ring(w, h, color):
    b = .08 * w
    return (f'<path d="M0 0H{w}V{h}H0Z M{b:.1f} {b:.1f}V{h-b:.1f}H{w-b:.1f}V{b:.1f}Z" fill="{color}55" fill-rule="evenodd" class="pulse"/>'
            f'<rect x="{b:.1f}" y="{b:.1f}" width="{w-2*b:.1f}" height="{h-2*b:.1f}" fill="none" stroke="{color}" stroke-width="2"/>')

def pick(i, q, s="st", need=None):
    xs = sorted([(r[s]["raw"][i], k) for k, r in S.items() if s in r and i in r[s]["raw"] and (need is None or need(k, r))])
    return xs[min(len(xs) - 1, int(q * len(xs)))][1]

def hue_hist(s, key, bins=18):
    im = cv2.imread(os.path.join(ROOT, "img/thumb", DIR[s], key + ".webp"))
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    hh = cv2.calcHist([hsv], [0], (hsv[..., 1] > 40).astype(np.uint8), [bins], [0, 180]).ravel()
    return (hh / max(1, hh.sum())).tolist()

def hist_svg(ha, hb, ca, cb):
    W, H, n = 540, 150, len(ha)
    bw = W / n; mx = max(max(ha), max(hb)) or 1
    out = []
    for i in range(n):
        hue = i * 360 / n
        a, b = ha[i] / mx * (H - 20), hb[i] / mx * (H - 20)
        m = min(a, b)
        x = i * bw
        out.append(f'<rect x="{x+2:.1f}" y="{H-a:.1f}" width="{bw/2-3:.1f}" height="{a:.1f}" fill="{ca}"/>'
                   f'<rect x="{x+bw/2:.1f}" y="{H-b:.1f}" width="{bw/2-3:.1f}" height="{b:.1f}" fill="{cb}"/>'
                   f'<rect x="{x+2:.1f}" y="{H+4}" width="{bw-4:.1f}" height="10" fill="hsl({hue:.0f},75%,55%)"/>')
    ov = sum(min(a, b) for a, b in zip(ha, hb))
    return (f'<svg viewBox="0 0 {W} {H+20}" class="hist" role="img" aria-label="색상 분포 비교">{"".join(out)}</svg>'
            f'<p class="small mute">막대 왼쪽 <b style="color:{ca}">GPT</b> · 오른쪽 <b style="color:{cb}">로컬 + 화풍</b>, 아래 띠는 색상. 이 그림은 색상만 18묶음으로 보여 준 것이고(겹친 넓이 {ov*100:.0f}%), 실제 점수는 채도까지 8단계로 나눈 색상 × 채도 144묶음으로 잽니다.</p>')

def bar_chart(rows, mx=100, mn=None, unit=""):
    """rows: (라벨, [(값, 색, 꼬리표), ...])"""
    mn = mn if mn is not None else min(0, min(v for _, vs in rows for v, _, _ in vs if not math.isnan(v)))
    W, lw, rh = 620, 120, 22
    span = mx - mn
    X = lambda v: lw + (v - mn) / span * (W - lw - 50)
    y, out = 10, []
    for lab, vs in rows:
        out.append(f'<text x="{lw-10}" y="{y + len(vs)*rh/2 + 4}" text-anchor="end" font-size="13" font-weight="700">{E(lab)}</text>')
        for v, c, t in vs:
            x0, x1 = X(0), X(v)
            out.append(f'<rect x="{min(x0,x1):.1f}" y="{y+3}" width="{abs(x1-x0):.1f}" height="{rh-7}" rx="3" fill="{c}"/>'
                       f'<text x="{max(x0,x1)+5:.1f}" y="{y+rh/2+4}" font-size="12" fill="{c}" font-weight="700">{v:.1f}{unit}</text>')
            y += rh
        y += 8
    out.insert(0, f'<line x1="{X(0):.1f}" y1="4" x2="{X(0):.1f}" y2="{y}" stroke="#adb5bd"/>')
    if mn < 0:
        out.insert(0, f'<rect x="{X(mn):.1f}" y="4" width="{X(0)-X(mn):.1f}" height="{y-4}" fill="#fff5f5"/>')
    return f'<svg viewBox="0 0 {W} {y+6}" class="chart" role="img" aria-label="점수 막대그래프" font-family="IBM Plex Sans KR, sans-serif">{"".join(out)}</svg>'

def legend():
    return '<p class="lg"><i style="background:#2b6cb0"></i>로컬 · Qwen-Image-2.1 <i style="background:#6741d9"></i>로컬 + 화풍 · Qwen-Image-2.1</p>'

def ref(kind, text):
    k = {"std": ("표준 방식", "std"), "mix": ("표준 + 조정", "mix"), "own": ("이 갤러리의 자체 방식", "own")}[kind]
    return f'<div class="ref"><span class="rk {k[1]}">{k[0]}</span> {text}</div>'

def num3(lines):
    return '<ol class="n3">' + "".join(f"<li>{l}</li>" for l in lines) + "</ol>"

def prompt_line(key, tag):
    p = SL.get(key, {}).get("prompt", "")
    m = re.search(tag + r"[^\n]*", p)
    return m.group(0) if m else ""

def scene(sid):
    p = os.path.join(ROOT, "data/scene", f"src_{sid}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}

# ---------------------------------------------------------------- 숫자
ov_loc, n_loc = overall("loc"); ov_st, n_st = overall("st")
rp_loc, rn_loc = ratio_rate("loc"); rp_st, rn_st = ratio_rate("st")
M = {s: {i: med(s, i) for i, _ in IT} for s in ("loc", "st")}
R = {s: {i: med(s, i, "raw") for i, _ in IT} for s in ("loc", "st")}
low_loc = min(IT, key=lambda t: M["loc"][t[0]][0]); low_st = min(IT, key=lambda t: M["st"][t[0]][0])
eye = sum(1 for k, v in SL.items() if "eye-level camera, facing the camera" in v.get("prompt", ""))
n_sl = sum(1 for v in SL.values() if v.get("prompt"))
noguide = [k for k in S if k.split("_")[1] in FACT["no_guide"]]
pose_ng = {s: med(s, "pose", keys=set(noguide))[0] for s in ("loc", "st")}
pose_g = {s: med(s, "pose", keys=set(S) - set(noguide))[0] for s in ("loc", "st")}
color_better = np.mean([r["st"]["raw"]["color"] > r["loc"]["raw"]["color"] for r in S.values() if "st" in r and "loc" in r])

def ex_pose_angle(s):
    xs = [max(0, 100 - r[s]["why"]["pose"]["deg"] / .9) for r in S.values() if s in r and "pose" in r[s]["why"] and "deg" in r[s]["why"]["pose"]]
    return float(np.median(xs))

# ---------------------------------------------------------------- 상단 표
top_rows = "".join(
    f'<tr><th>{lab}</th>' + "".join(f'<td>{R[s][i][0]:.1f}</td><td class="nz">{M[s][i][0]:.1f}</td>' for s in ("loc", "st")) +
    f'<td class="small mute">{SCALE[i][0]:.1f} → {SCALE[i][1]:.1f}</td></tr>' for i, lab in IT)
TOP = f'''<table class="tb"><thead><tr><th rowspan="2">항목</th><th colspan="2" class="c-loc">로컬</th><th colspan="2" class="c-st">로컬 + 화풍</th><th rowspan="2">눈금<br><span class="small mute">0점 → 100점이 되는 원점수</span></th></tr>
<tr><th>원점수</th><th>눈금 점수</th><th>원점수</th><th>눈금 점수</th></tr></thead><tbody>{top_rows}
<tr class="sum"><th>전체(다섯 항목 평균)</th><td></td><td class="nz">{ov_loc:.1f}</td><td></td><td class="nz">{ov_st:.1f}</td><td class="small mute">그림 {n_loc}장 · {n_st}장</td></tr>
<tr class="cls"><th>비율 통과율 (분류)</th><td colspan="2">{rp_loc}/{rn_loc} = {rp_loc/rn_loc*100:.0f}%</td><td colspan="2">{rp_st}/{rn_st} = {rp_st/rn_st*100:.0f}%</td><td class="small mute">머리/어깨 0.80~1.30</td></tr></tbody></table>
<p class="small mute">모든 값은 그림 한 장마다 잰 점수의 중앙값입니다. 원점수는 항목마다 최고점이 달라서, 항목끼리 견줄 때는 <b>눈금 점수</b>를 봅니다(아래 2장).</p>'''

CHART_ALL = bar_chart([(lab, [(M["loc"][i][0], COL["loc"], ""), (M["st"][i][0], COL["st"], "")]) for i, lab in IT] +
                      [("전체", [(ov_loc, COL["loc"], ""), (ov_st, COL["st"], "")])], mx=100)
CHART_CH = bar_chart([(KO[c], [(med("loc", "pose", keys={k for k in S if k.endswith(c)})[0], COL["loc"], ""),
                                (med("st", "pose", keys={k for k in S if k.endswith(c)})[0], COL["st"], "")]) for c, _ in CH], mx=60)
CHART_RATIO = bar_chart([("로컬", [(rp_loc / rn_loc * 100, COL["loc"], "")]), ("로컬 + 화풍", [(rp_st / rn_st * 100, COL["st"], "")])], mx=100, unit="%")

# ---------------------------------------------------------------- 항목별 실제 예시
def item_examples(i, overlay_fn, note_fn):
    hi = pick(i, .9); lo = pick(i, .1)
    out = []
    for key, tag in ((hi, "점수가 높은 예"), (lo, "점수가 낮은 예")):
        out.append(f'<div class="exg"><h4>{tag} · {note_fn(key)}</h4><div class="two">'
                   f'{pic("gpt", key, lambda w, h, k=key: overlay_fn("gpt", k, w, h))}{pic("st", key, lambda w, h, k=key: overlay_fn("st", k, w, h))}</div></div>')
    return "".join(out)

def note(i):
    def f(key):
        r = S[key]["st"]
        return f'src_{key.split("_")[1]} {KO[key.split("_")[2]]} · 원점수 <b>{r["raw"][i]:.1f}</b> · 눈금 점수 <b>{r["n"][i]:.1f}</b>'
    return f

EX_COMP = item_examples("comp", lambda s, k, w, h: boxsvg(s, k, w, h, COL[s]), note("comp"))
EX_POSE = item_examples("pose", lambda s, k, w, h: bones(s, k, w, h, COL[s]), note("pose"))
EX_CAM = item_examples("cam", lambda s, k, w, h: bones(s, k, w, h, COL[s]), note("cam"))
EX_BG = item_examples("bg", lambda s, k, w, h: ring(w, h, COL[s]), note("bg"))
ck_hi, ck_lo = pick("color", .9), pick("color", .1)
EX_COLOR = "".join(
    f'<div class="exg"><h4>{tag} · {note("color")(k)}</h4><div class="two">{pic("gpt", k)}{pic("st", k)}</div>{hist_svg(hue_hist("gpt", k), hue_hist("st", k), COL["gpt"], COL["st"])}</div>'
    for k, tag in ((ck_hi, "점수가 높은 예"), (ck_lo, "점수가 낮은 예")))
rk_ok = pick("pose", .5, need=lambda k, r: r["st"]["ratio_pass"] is True)
rk_ng = next((k for k, r in sorted(S.items(), key=lambda kv: -(kv[1]["st"]["head_sh"] or 0)) if "st" in r and r["st"]["ratio_pass"] is False), rk_ok)
EX_RATIO = "".join(
    f'<div class="exg"><h4>{tag} · src_{k.split("_")[1]} {KO[k.split("_")[2]]} · 머리/어깨 <b>{S[k]["st"]["head_sh"]:.2f}</b></h4><div class="one">{pic("st", k, lambda w, h, kk=k: bones("st", kk, w, h, COL["st"]))}</div></div>'
    for k, tag in ((rk_ok, "통과한 예"), (rk_ng, "불통과한 예")))

# ---------------------------------------------------------------- 작화선생 5장
CASES = ["566", "553", "517", "528", "521"]
case_rows = []
for sid in CASES:
    k = f"src_{sid}_teacher"; sc = scene(sid)
    sc_line = f'{E(sc.get("pose", ""))} · 샷 {E(str(sc.get("shot", "")))} · 몸 방향 {sc.get("yaw", "?")}° · 카메라 높이 {sc.get("pitch", "?")}°'
    cam = E(prompt_line(k, "Camera").replace("Camera (important): ", ""))
    po = E(prompt_line(k, "\nPose: ").strip() or prompt_line(k, "Pose:"))
    scs = " · ".join(f'{LAB[s]} 포즈 {S[k][s]["raw"].get("pose", float("nan")):.1f} / 구도 {S[k][s]["raw"].get("comp", float("nan")):.1f}' for s in ("loc", "st"))
    case_rows.append(f'''<div class="case"><h4>src_{sid} · 작화선생 <a href="src/src_{sid}.html#teacher">구조 분해 보기 →</a></h4>
<div class="three">{pic("gpt", k)}{pic("loc", k)}{pic("st", k)}</div>
<table class="tb small"><tr><th>장면 카드(GPT가 샘플에서 읽은 장면)</th><td>{sc_line}</td></tr>
<tr><th>로컬 프롬프트의 카메라</th><td><code>{cam}</code></td></tr><tr><th>로컬 프롬프트의 포즈</th><td><code>{po}</code></td></tr>
<tr><th>점수(원점수)</th><td>{scs}</td></tr></table></div>''')
CASES_HTML = "".join(case_rows)
ex3 = [("528", "한쪽 무릎을 세우고 앉음", "벽에 기댐"), ("553", "옆으로 서서 어깨 너머로 돌아봄", "두 손을 앞에 모음"), ("566", "바닥에 앉아 무릎을 굽히고 뒤로 기댐", "다리를 꼬고 앉음")]


# ---------------------------------------------------------------- 변화 카드(5장)
import glob
from scipy.stats import mannwhitneyu
CHG = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(ROOT, "data/change/src_*.json"))}
def rated(c): return c["body_emphasis"] == "reduced" or c["outfit_length"] == "longer" or c["legs"] == "more covered"
CTYPES = [("체형 강조가 줄어듦", lambda c: c["body_emphasis"] == "reduced"), ("옷이 길어짐", lambda c: c["outfit_length"] == "longer"),
          ("다리를 더 가림", lambda c: c["legs"] == "more covered"), ("몸 방향이 바뀜", lambda c: c["view_changed"]),
          ("카메라 높이가 바뀜", lambda c: c["height_changed"]), ("자세가 크게 바뀜", lambda c: c["pose"] == "large"),
          ("배경이 사라짐", lambda c: c["background"] == "missing")]
def chg_html():
    if len(CHG) < 328:
        return '<div class="todo"><b>변화 카드(준비 중):</b> GPT가 세 그림을 나란히 보고 사실만 적은 카드 328개가 오면 여기에 채웁니다.</div>'
    n = len(CHG)
    freq = "".join(f'<tr><td>{nm}</td>' + "".join(f'<td>{sum(f(CHG[k][s]) for k in CHG)} ({sum(f(CHG[k][s]) for k in CHG)/n*100:.0f}%)</td>' for s in ("loc", "st")) + "</tr>" for nm, f in CTYPES)
    anyr = {s: sum(rated(CHG[k][s]) for k in CHG) for s in ("loc", "st")}
    def cmp_row(nm, f, s):
        cells = []
        for it in ("pose", "comp", "cam"):
            a = [S[k][s]["n"][it] for k in CHG if f(CHG[k][s]) and it in S[k][s]["n"]]
            b = [S[k][s]["n"][it] for k in CHG if not f(CHG[k][s]) and it in S[k][s]["n"]]
            pv = mannwhitneyu(a, b).pvalue
            mark = " <b class=\"sig\">*</b>" if pv < .05 else ""
            cells.append(f'<td>{np.median(a):.1f} <span class="mute">vs</span> {np.median(b):.1f}<br><span class="small mute">p = {pv:.3f}{mark}</span></td>')
        return f'<tr><td>{nm}</td>{"".join(cells)}</tr>'
    rows = {s: cmp_row("수위 관련 변화(셋 중 하나 이상)", rated, s) + "".join(cmp_row(nm, f, s) for nm, f in CTYPES[3:6]) for s in ("loc", "st")}
    hc = [k for k in CHG if CHG[k]["ref"]["height"] != "eye"]; vc = [k for k in CHG if CHG[k]["ref"]["view"] != "front"]
    fe = [k for k in CHG if CHG[k]["ref"]["height"] == "eye" and CHG[k]["ref"]["view"] == "front"]
    short = re.compile(r"\b(mini|short skirt|shorts|miniskirt|short dress|crop|hot pants)\b", re.I)
    def outfit(k):
        m = re.search(r"Outfit:[^\n]*", SL[k]["prompt"]); return m.group(0) if m else ""
    sk = [k for k in CHG if short.search(outfit(k))]
    pct = lambda a, b: f"{a}/{b} = {a/b*100:.0f}%"
    cause = "".join(f'<tr><td>{lab}</td>' + "".join(f"<td>{pct(fn(s), len(base))}</td>" for s in ("loc", "st")) + f'<td class="small">{why}</td></tr>' for lab, base, fn, why in [
        ("샘플이 눈높이가 아닌데 결과는 눈높이", hc, lambda s: sum(CHG[k][s]["height"] == "eye" for k in hc), "프롬프트 탓: 카메라 문장이 '눈높이'"),
        ("샘플이 정면이 아닌데 결과는 정면", vc, lambda s: sum(CHG[k][s]["view"] == "front" for k in vc), "프롬프트 탓: 카메라 문장이 '정면'"),
        ("샘플도 정면·눈높이인데 체형 강조가 줄어듦", fe, lambda s: sum(CHG[k][s]["body_emphasis"] == "reduced" for k in fe), "프롬프트로 설명되지 않음 → 모델 성향"),
        ("샘플도 정면·눈높이인데 옷이 길어짐", fe, lambda s: sum(CHG[k][s]["outfit_length"] == "longer" for k in fe), "프롬프트로 설명되지 않음 → 모델 성향"),
        ("샘플도 정면·눈높이인데 자세가 크게 바뀜", fe, lambda s: sum(CHG[k][s]["pose"] == "large" for k in fe), "포즈 문장 단순화 + 모델 성향"),
        ("프롬프트 의상에 짧은 옷이 적혔는데 옷이 길어짐", sk, lambda s: sum(CHG[k][s]["outfit_length"] == "longer" for k in sk), "프롬프트와 반대 → 모델 성향")])
    tch = " · ".join(f'{KO[c]} {sum(CHG[k]["st"]["body_emphasis"] == "reduced" for k in CHG if k.endswith(c))}' for c, _ in CH)
    return f'''<h3>변화 카드 — GPT가 세 그림을 나란히 보고 적은 사실</h3>
<p>GPT(gpt-5.5)에게 같은 자리의 GPT 제작본 · 로컬 · 로컬 + 화풍 세 그림을 한 번에 보여 주고, 로컬과 로컬 + 화풍이 GPT 그림과 비교해 무엇이 달라졌는지 정해진 선택지로만 적게 했습니다. 적합한지는 묻지 않았습니다. 328쌍 모두 받았습니다(입력 약 34만 · 출력 약 29만 토큰).</p>
<table class="tb"><thead><tr><th>변화 유형</th><th class="c-loc">로컬</th><th class="c-st">로컬 + 화풍</th></tr></thead>{freq}
<tr class="sum"><th>수위 관련 변화(체형 강조 줄어듦 · 옷 길어짐 · 다리 더 가림 중 하나 이상)</th><td>{pct(anyr["loc"], n)}</td><td>{pct(anyr["st"], n)}</td></tr></table>
<h3>변화가 있는 그림과 없는 그림의 점수 (눈금 점수 중앙값, 있음 vs 없음)</h3>
<p class="small mute">p는 두 묶음의 점수 분포가 같다고 볼 확률(맨-휘트니 U 검정). <b class="sig">*</b>는 0.05보다 작음.</p>
<h4 style="color:var(--loc)">로컬</h4><table class="tb"><thead><tr><th>변화</th><th>포즈</th><th>구도</th><th>카메라</th></tr></thead>{rows["loc"]}</table>
<h4 style="color:var(--st)">로컬 + 화풍</h4><table class="tb"><thead><tr><th>변화</th><th>포즈</th><th>구도</th><th>카메라</th></tr></thead>{rows["st"]}</table>
<ul><li><b>수위 관련 변화는 포즈보다 구도를 깎습니다.</b> 포즈(관절점 위치) 점수는 변화가 있든 없든 비슷하지만, 구도 점수는 변화가 있는 그림이 뚜렷이 낮습니다(로컬 + 화풍에서 특히). 옷이 길어지고 체형 강조가 줄면서 인물이 화면에 담기는 범위가 바뀌기 때문입니다.</li>
<li><b>카메라 높이가 바뀐 그림</b>(낮은 앵글·높은 앵글 → 눈높이)은 포즈 · 구도 점수가 함께 크게 떨어집니다.</li>
<li><b>몸 방향이 바뀐 그림은 카메라 점수가 크게 낮습니다.</b> GPT가 눈으로 본 판정과 이 갤러리의 카메라 점수(어깨너비 ÷ 몸통 길이)가 같은 방향이라, 자체 방식인 카메라 점수가 실제 몸 방향 차이를 잡는다는 근거가 됩니다.</li></ul>
<h3>프롬프트 탓인가, 모델 성향인가</h3>
<table class="tb"><thead><tr><th>경우</th><th class="c-loc">로컬</th><th class="c-st">로컬 + 화풍</th><th>해석</th></tr></thead>{cause}</table>
<ul><li><b>앵글·몸 방향</b>이 정면 눈높이로 바뀐 것은 대부분 프롬프트의 카메라 문장(328개 중 {eye}개가 "정면 눈높이")으로 설명됩니다.</li>
<li><b>체형 강조가 줄고 옷이 길어지는 것</b>은 샘플이 이미 정면·눈높이여서 카메라 문장과 부딪히지 않는 그림에서도 절반 이상에서 일어납니다. 프롬프트 의상에 짧은 옷이 적혀 있어도 비슷한 비율로 길어집니다. 이 부분은 <b>Qwen-Image-2.1 자체 성향</b>으로 보는 것이 맞습니다.</li>
<li>작화선생만의 일은 아닙니다(로컬 + 화풍에서 체형 강조가 줄어든 자리: {tch}).</li></ul>
<div class="warn"><b>주의할 점:</b> ① 변화 카드는 GPT 한 번의 판정입니다(같은 쌍을 다시 판정해 일치도를 재는 검사는 다음 과제). ② GPT는 자세를 "같음"으로 고른 적이 없습니다(모두 "조금" 또는 "크게") — 판정이 엄격한 쪽으로 기울어 있을 수 있습니다. ③ 기준이 GPT 제작본이라, GPT 그림이 샘플보다 체형을 더 강조했다면 그 차이도 "줄어듦"으로 잡힙니다. ④ 변화가 없는 묶음이 작아(로컬 {n-anyr["loc"]}장 · 로컬 + 화풍 {n-anyr["st"]}장) 차이를 가르는 힘이 약합니다.</div>'''
CHG_HTML = chg_html()

# ---------------------------------------------------------------- 머리 점
fm = FACT
def rf(lab, s):
    a, b = fm[f"ratio_fail_{lab}_{s}"]; return f"{a}/{b} = {a/b*100:.0f}%"
k556 = "src_556_haru"
HEAD556 = f'<div class="three">{pic("gpt", k556, lambda w, h: bones("gpt", k556, w, h, COL["gpt"]))}{pic("loc", k556, lambda w, h: bones("loc", k556, w, h, COL["loc"]))}{pic("st", k556, lambda w, h: bones("st", k556, w, h, COL["st"]))}</div>'


# ---------------------------------------------------------------- 실험 전체(1 · 8 · 9 · 10장)
GAL = J("gallery.json")
RT = J("ratio.json") if os.path.exists(os.path.join(ROOT, "data/ratio.json")) else {}
LOC = J("local.json")
GROUPS = GAL["groups"]
def grp_of(sid): return GAL["src"][sid]["group"]

def flow_html():
    st = [("① 샘플 분석", "관절점 17개 · 장면 카드(GPT) · 그림 스타일(화풍) 11가지", "#868e96"),
          ("② 구조 라이브러리", "얼굴 그림 · 전신 · 막대 인형 · GPT 화풍 이미지 44장 · 화풍 카드", "#868e96"),
          ("③ 프롬프트 구조화", "GPT: 참고 그림 순서 지시 / 로컬: 8줄 구조 문장", "#868e96"),
          ("④ 생성", "GPT 제작본 · 로컬 · 로컬 + 화풍(같은 시드)", "#868e96"),
          ("⑤ 평가 · 피드백", "여섯 항목 점수 · 변화 카드(GPT) · 비율 보정 다시 그리기", "#868e96"),
          ("⑥ 검증", "독립 재계산 · 공식 단위 시험 · 온톨로지", "#868e96")]
    boxes = "".join(f'<div class="fb"><b>{a}</b><span>{b}</span></div>' + ('<div class="fa">→</div>' if i < len(st) - 1 else "") for i, (a, b, c) in enumerate(st))
    grows = "".join(f'<tr><td>{g}</td><td>{E(v["name"])}</td><td>{len(v["members"])}</td><td>{" · ".join(v["reps"])}</td></tr>' for g, v in GROUPS.items())
    ten = [("포즈", "관절점 17개(YOLO11-pose). 못 잡은 4장은 사람이 짚어 보충"), ("카메라", "장면 카드: 샷 · 몸 방향 · 카메라 높이"), ("구도", "관절점: 얼굴의 3분할 위치, 인물이 차지하는 높이·너비"),
           ("배경", "장면 카드"), ("헤어", "장면 카드(색 제외)"), ("의상", "장면 카드(옷과 색)"), ("비율", "관절점: 어깨 ÷ 엉덩이, 다리 ÷ 상체"),
           ("피부색 비율", "색으로 잰 값 / 관절점 영역 안에서 잰 값"), ("감정", "장면 카드: 표정 · 세기 · 시선"), ("화풍", "화풍 카드: 선 · 명암 · 빛 · 질감 · 색 코드")]
    tenr = "".join(f"<tr><td>{i+1}</td><td>{a}</td><td>{b}</td></tr>" for i, (a, b) in enumerate(ten))
    return f'''<div class="flow">{boxes}</div>
<h3>실험 설계</h3>
<ul><li><b>샘플:</b> 85파일에서 내용이 같은 3파일을 뺀 82장(src_509~590). 같은 샘플이 두 번 들어간 549 · 579 · 589는 로컬 결과를 함께 씁니다. 두 명이 나오는 샘플 3장(537 · 557 · 573)은 한 작업에 두 캐릭터를 그려, 작업은 322개 · 자리는 328개입니다. 샘플 그림은 싣지 않습니다.</li>
<li><b>캐릭터:</b> 하루 · 시아 · 모아 · 작화선생 네 명 × 샘플 82장 = 328자리.</li>
<li><b>세 방식:</b> GPT 제작본(참고 그림 1 샘플 · 2 화풍 이미지 · 3 얼굴) / 로컬(Qwen-Image-2.1, 8줄 구조 문장 + 얼굴 · 전신 · 막대 인형) / 로컬 + 화풍(로컬과 같은 문장·시드에 GPT 화풍 이미지와 화풍 카드 문장을 더함).</li>
<li><b>두 흐름:</b> 갤러리 첫 화면의 다이어그램 A(연구실이 만든 구조 라이브러리 → 로컬)와 B(GPT가 만든 구조 라이브러리 → GPT 제작본 → 로컬 + 화풍). 이 분석은 B 흐름의 결과를 잽니다.</li></ul>
<h3>그림 스타일(화풍) 11가지 — 색을 재고 그림을 보면서 작업자가 나눔</h3>
<table class="tb small"><thead><tr><th>묶음</th><th>이름</th><th>샘플 수</th><th>대표 샘플(화풍 이미지에 씀)</th></tr></thead>{grows}</table>
<h3>구조 분해 열 가지 — 샘플마다 이렇게 나눠 읽었습니다 (<a href="src/src_509.html">예: src_509</a>)</h3>
<table class="tb small"><thead><tr><th>번호</th><th>항목</th><th>얻은 방법</th></tr></thead>{tenr}</table>
<p class="small mute">장면 카드 82장과 화풍 카드 93장은 GPT가 샘플을 읽고 적은 글입니다. GPT 제작본 프롬프트에는 화풍 카드 글을 넣지 않고 "2번 그림의 화풍을 따르라"는 지시만 넣었습니다.</p>'''

def group_html():
    rows = []
    for g, v in GROUPS.items():
        keys = {k for k in S if grp_of(k.split("_")[1]) == g}
        c = {s: med(s, "color", keys=keys)[0] for s in ("loc", "st")}
        o = {s: overall(s, keys=keys)[0] for s in ("loc", "st")}
        better = np.mean([S[k]["st"]["raw"]["color"] > S[k]["loc"]["raw"]["color"] for k in keys])
        rows.append((g, v["name"], len(keys), c, o, better))
    tr = "".join(f'<tr><td>{g}</td><td>{E(n)}</td><td>{k}</td><td>{c["loc"]:.1f}</td><td><b>{c["st"]:.1f}</b></td><td>{b*100:.0f}%</td><td>{o["loc"]:.1f}</td><td>{o["st"]:.1f}</td></tr>' for g, n, k, c, o, b in rows)
    best = max(rows, key=lambda r: r[3]["st"] - r[3]["loc"]); worst = min(rows, key=lambda r: r[3]["st"] - r[3]["loc"])
    return f'''<h3>화풍 묶음별 — 화풍 참고 그림이 어디서 잘 듣나</h3>
<table class="tb small"><thead><tr><th>묶음</th><th>이름</th><th>자리</th><th class="c-loc">색감 로컬</th><th class="c-st">색감 로컬 + 화풍</th><th>로컬 + 화풍이 더 높은 비율</th><th class="c-loc">전체 로컬</th><th class="c-st">전체 로컬 + 화풍</th></tr></thead>{tr}</table>
<p class="small mute">눈금 점수 중앙값. 색감이 가장 많이 오른 묶음은 {best[0]} {E(best[1])}(+{best[3]["st"]-best[3]["loc"]:.1f}), 가장 적게 오른(또는 내린) 묶음은 {worst[0]} {E(worst[1])}({worst[3]["st"]-worst[3]["loc"]:+.1f})입니다. 묶음마다 자리가 16~48개라 묶음별 값은 흔들림이 큽니다.</p>'''

FIX_NOTE = ('<div style="margin:12px auto;max-width:960px;padding:14px 18px;border:2px solid #c92a2a;border-radius:10px;background:#fff5f5;color:#7a1414;line-height:1.7">'
 '<b>정정 중 · 진행 예정 (2026-12-24)</b> — 이 페이지의 일부 설명이 사실과 달라 다시 쓸 예정입니다. 그림과 점수 계산 자체는 그대로입니다. 새 구조는 <a href="index.html">갤러리 첫 화면의 연구 구조</a>를 기준으로 합니다.'
 '<p style="margin:8px 0 2px"><b>바로잡을 내용</b></p><ul style="margin:0 0 0 18px">'
 '<li><b>낱말:</b> GPT 제작본 = GPT로 그린 328장(이 비교의 기준), 샘플 = 실사풍 작화 샘플 82장(GPT 제작본을 만들 때 참고로 넣은 그림, 페이스북 AI 크리에이터 3곳이 공개용으로 올린 그림을 직접 수집).</li>'
 '<li><b>11가지 그림 스타일:</b> 비지도 학습이 아니라 색 특징과 그림을 보고 나눈 분류입니다. 미리 정한 기준으로 검증하니 배경과 소품에서만 같은 스타일끼리 무작위보다 비슷했고, 포즈와 구도에서는 차이가 확인되지 않았습니다.</li>'
 '<li><b>"머리 점 59장 손실"(1 · 5 · 10장):</b> 갤러리 분석용 관절점 파일의 사정이고, 로컬이 받은 서버 막대 인형에는 머리가 있었습니다.</li>'
 '<li><b>비율 보정(7장):</b> 막대 인형을 정보가 적은 것으로 바꿔 그린 실험이라 철회합니다.</li>'
 '<li><b>두 명 샘플 537 · 557 · 573(12자리):</b> 1:1 비교가 아닙니다.</li>'
 '<li><b>옷 길이 변화(6장):</b> 대부분 프롬프트에 길이 정보가 없어서 생긴 전달 손실입니다(328개 중 280개).</li></ul>'
 '<p style="margin:8px 0 2px"><b>진행 예정</b></p><ul style="margin:0 0 0 18px">'
 '<li>분석 페이지를 새 구조(GPT 제작본 · A-2 로컬 · A-5 로컬 + 화풍, 자리마다 1:1)로 다시 쓰고, 주요 통계를 1:1인 316자리로 다시 냄</li>'
 '<li>11가지 그림 스타일을 분류 기준 다섯 가지로 검증 (끝남, 2026-12-24)</li>'
 '<li>1월: 두 명 샘플 12자리를 자리마다 다시 그려 1:1을 맞추고, 비율 보정을 서버 원래 막대 인형으로 다시 함</li>'
 '<li>다음 실험(B): GPT 제작본에서 출발해 로컬로 재현할 때 프롬프트 요소 · 화풍 수치 · 카메라 각도 수치의 효과를 봄</li></ul></div>')

def ratio_html():
    if not RT:
        return '<div class="todo">비율 보정 결과가 오면 채웁니다.</div>'
    from scipy.stats import wilcoxon
    rng = np.random.default_rng(0)
    ok = {k: d for k, d in RT.items() if not d["defect"]}
    n_job, n_def = len(RT), len(RT) - len(ok)
    n_slot = sum(len(d["gallery_keys"]) for d in ok.values())
    tries = collections.Counter(len(d["tries"]) for d in RT.values())
    hours = sum(t["sec"] for d in RT.values() for t in d["tries"]) / 3600
    pairs = [(S[g]["st"]["head_sh"], d["yolo_head_sh"]) for d in ok.values() for g in d["gallery_keys"]]
    both = [(a, b) for a, b in pairs if a is not None and b is not None]
    st_meas = sum(a is not None for a, b in pairs); rt_meas = sum(b is not None for a, b in pairs)
    pb = sum(.8 <= a <= 1.3 for a, b in both); pa = sum(.8 <= b <= 1.3 for a, b in both)
    miss = set(FACT["head_missing_ids"])

    def diff(i, keep=lambda k: True):
        d = collections.defaultdict(list)
        for k, r in S.items():
            if "rt" in r and i in r["rt"]["n"] and i in r["st"]["n"] and keep(k):
                d[k.split("_")[1]].append(r["rt"]["n"][i] - r["st"]["n"][i])
        sids = list(d)
        if len(sids) < 3:
            return None
        means = np.array([np.mean(d[x]) for x in sids])
        bs = [np.mean([np.mean(d[x]) for x in rng.choice(sids, len(sids))]) for _ in range(4000)]
        pv = wilcoxon(means).pvalue if np.any(means != 0) else 1.0
        return dict(m=float(np.mean([x for v in d.values() for x in v])), lo=float(np.percentile(bs, 2.5)),
                    hi=float(np.percentile(bs, 97.5)), p=float(pv), ns=len(sids), nk=sum(map(len, d.values())))

    rows = [(i, lab, diff(i)) for i, lab in IT]
    ps = [r[2]["p"] for r in rows]
    order = np.argsort(ps); holm = [0.0] * len(ps); prev = 0
    for rank, j in enumerate(order):
        prev = max(prev, min(1.0, (len(ps) - rank) * ps[j])); holm[j] = prev
    tr = "".join(f'<tr><td>{lab}</td><td>{r["nk"]} ({r["ns"]})</td><td><b>{r["m"]:+.1f}</b> [{r["lo"]:+.1f}, {r["hi"]:+.1f}]</td>'
                 f'<td>{r["p"]:.4f}</td><td>{h:.4f}{" <b class=sig>*</b>" if h < .05 else ""}</td></tr>' for (i, lab, r), h in zip(rows, holm))
    first = {g for d in ok.values() if len(d["tries"]) == 1 for g in d["gallery_keys"]}
    sp = []
    for nm, kf in (("머리를 어림해 넣은 샘플", lambda k: k.split("_")[1] in miss),
                   ("머리 점이 원래 있던 샘플", lambda k: k.split("_")[1] not in miss),
                   ("첫 시도에 통과(보정 전과 같은 시드)", lambda k: k in first)):
        a1, a2 = diff("pose", kf), diff("comp", kf)
        sp.append(f'<tr><td>{nm}</td><td>샘플 {a1["ns"]}장 · {a1["nk"]}자리</td><td>{a1["m"]:+.1f} [{a1["lo"]:+.1f}, {a1["hi"]:+.1f}]</td>'
                  f'<td>{a2["m"]:+.1f} [{a2["lo"]:+.1f}, {a2["hi"]:+.1f}]</td></tr>')
    defs = collections.defaultdict(list)
    for k, d in RT.items():
        if d["defect"]:
            defs[d["defect"].split("(")[0]].append(k[3:])
    dtr = "".join(f"<tr><td>{E(t)}</td><td>{' · '.join(v)}</td></tr>" for t, v in defs.items())
    # 다시 그린 작업: 첫 결함 유형, 다시 그릴 때 시도 횟수, 다시 잰 머리/어깨
    redo = {k: d for k, d in RT.items() if d.get("redo_of_defect")}
    rtr = "".join(f'<tr><td>{E(d["redo_of_defect"].split("(")[0])}</td><td>{k[3:]}</td><td>{len(d["tries"])}번</td>'
                  f'<td>{"—" if d["yolo_head_sh"] is None else f"{d['yolo_head_sh']:.3f}"}{"" if d["yolo_head_sh"] is None or .8 <= d["yolo_head_sh"] <= 1.3 else " (기준 밖)"}</td></tr>'
                  for k, d in sorted(redo.items(), key=lambda x: x[1]["redo_of_defect"]))
    rk = {g: k for k, d in RT.items() for g in d["gallery_keys"]}
    drop = sorted([(S[k]["rt"]["n"]["pose"] - S[k]["st"]["n"]["pose"], k) for k in S
                   if "rt" in S[k] and "pose" in S[k]["rt"]["n"] and "pose" in S[k]["st"]["n"] and k.split("_")[1] in miss])[:2]
    fixed = [g for d in ok.values() for g in d["gallery_keys"] if S[g]["st"]["head_sh"] and d["yolo_head_sh"]
             and not (.8 <= S[g]["st"]["head_sh"] <= 1.3) and .8 <= d["yolo_head_sh"] <= 1.3][:2]

    def trio(k, cap):
        return (f'<div class="exg"><h4>{cap}</h4><div class="three">{pic("gpt", k, lambda w, h: bones("gpt", k, w, h, COL["gpt"]))}'
                f'{pic("st", k, lambda w, h: bones("st", k, w, h, COL["st"]))}{pic("rt", k, lambda w, h: bones("rt", k, w, h, COL["rt"]))}</div></div>')
    ex = "".join(trio(k, f'포즈가 많이 떨어진 예 · src_{k.split("_")[1]} {KO[k.split("_")[2]]} · 포즈 눈금 {S[k]["st"]["n"]["pose"]:.1f} → {S[k]["rt"]["n"]["pose"]:.1f}') for _, k in drop)
    ex += "".join(trio(k, f'머리 크기가 고쳐진 예 · src_{k.split("_")[1]} {KO[k.split("_")[2]]} · 머리/어깨 {S[k]["st"]["head_sh"]:.2f} → {RT[rk[k]]["yolo_head_sh"]:.2f}') for k in fixed)
    return f'''<h3>비율 보정 — 전체 {n_job}작업(328자리)</h3>
<p>머리 점이 빠진 샘플 59장의 가이드에 어깨 위치로 머리를 어림해 넣고(연회색 타원), 모든 작업에 "가이드의 머리 = 성인 머리 크기(키의 약 1/7)" 문장을 더했습니다. 그린 뒤 머리/어깨를 재서 0.80~1.30을 벗어나면 "머리를 더 작게/크게" 문장과 새 시드로 다시 그렸습니다(최대 3번). 처음에 가이드 없이 그렸던 529 · 549도 이번에는 가이드를 넣었습니다. 프롬프트 나머지 · 화풍 이미지 · 첫 시드는 로컬 + 화풍과 같습니다.</p>
<table class="tb"><tr><td>한 번에 통과 · 두 번 · 세 번</td><td>{tries[1]} · {tries[2]} · {tries[3]}작업 (시도 모두 {sum(k*v for k, v in tries.items())}번, {hours:.1f}시간)</td></tr>
<tr><td>머리/어깨를 잴 수 있었던 자리({"결함 제외 " if n_def else ""}{n_slot}자리)</td><td>로컬 + 화풍 {st_meas} → 비율 보정 <b>{rt_meas}</b></td></tr>
<tr><td>기준 0.80~1.30 통과(둘 다 잰 {len(both)}자리, 같은 YOLO11로 잼)</td><td>로컬 + 화풍 {pb} ({pb/len(both)*100:.0f}%) → 비율 보정 <b>{pa} ({pa/len(both)*100:.0f}%)</b></td></tr>
<tr><td>결함이 나와 다시 그린 작업</td><td>{len(redo)}작업 — 아래 표{f" · 아직 결함 {n_def}작업" if n_def else ""}</td></tr></table>
<p><b>머리 크기는 확실히 고쳐졌습니다.</b> 그런데 GPT 제작본과 견준 다른 항목은 같은 자리에서 이렇게 바뀌었습니다(비율 보정 − 로컬 + 화풍, 눈금 점수).</p>
<table class="tb"><thead><tr><th>항목</th><th>자리 (샘플)</th><th>평균 차이 [샘플 단위 95% 구간]</th><th>샘플 단위 p</th><th>Holm 보정 p</th></tr></thead>{tr}</table>
<p class="small mute">같은 샘플의 네 캐릭터는 서로 닮으므로 샘플 82장을 단위로 셈했습니다(샘플 단위 붓스트랩 4,000번, 샘플 평균의 윌콕슨 부호순위 검정, 다섯 항목 Holm 보정). 결함으로 다시 그린 자리는 다시 그린 그림으로 셈했습니다.</p>
<h4>어디서 떨어졌나 — 포즈 · 구도 차이를 나눠 보기</h4>
<table class="tb"><thead><tr><th>묶음</th><th>크기</th><th>포즈 [95% 구간]</th><th>구도 [95% 구간]</th></tr></thead>{"".join(sp)}</table>
<ul><li><b>비율과 포즈를 맞바꾼 결과입니다.</b> 머리 크기 통과율은 {pb/len(both)*100:.0f}% → {pa/len(both)*100:.0f}%로 올랐지만, 포즈와 구도는 GPT 제작본에서 더 멀어졌습니다.</li>
<li><b>떨어진 곳은 머리를 어림해 넣은 샘플 59장입니다.</b> 머리 점이 원래 있던 23장에서는 포즈가 오히려 조금 나아졌습니다. 보정 전과 같은 시드로 첫 시도에 통과한 그림에서도 똑같이 떨어지므로, 시드가 아니라 <b>어림으로 채운 머리가 들어간 가이드</b>가 원인으로 보입니다.</li>
<li>① 샘플 분석에서 사라진 정보(머리 점)를 뒤에서 어림으로 채우면, 비율은 맞출 수 있어도 원래 자세에서는 멀어진다는 뜻입니다. 10장의 "앞 단계에서 사라진 정보는 뒤에서 되살리기 어렵다"를 받치는 결과입니다.</li></ul>
<h4>결함이 나와 다시 그린 {len(redo)}작업</h4>
<table class="tb small"><thead><tr><th>처음 결함</th><th>작업</th><th>다시 그릴 때 시도</th><th>머리/어깨(YOLO11)</th></tr></thead>{rtr}</table>
<p class="small mute">처음 전체판에서는 배경이 사라진 결함이 로컬 + 화풍(4자리)보다 많았습니다(9작업). 다시 그릴 때는 프롬프트의 배경 줄을 "Background (important)"로 앞세우고, "참고 그림과 가이드의 흰 바탕은 배경이 아니다"라는 문장을 더했습니다. 553 하루 · 587 작화선생은 화풍 카드의 흰 바탕 구절도 뺐습니다. 다시 그린 9장 모두 장면 배경이 살아났습니다. 그래서 <b>흰 바탕의 가이드 · 참고 그림을 배경으로 읽은 것</b>이 원인이었을 가능성이 큽니다(문장 하나만 바꾼 비교는 아니어서 확정은 아닙니다). 542 작화선생은 가이드를 빼서 막대 인형이 사라졌고, 557 모아 · 작화선생은 "정확히 두 사람" 문장으로 중복이 사라졌습니다. 557은 그림 왼쪽 가장자리에 약한 번짐이 남았습니다.{"" if not n_def else "<br>아직 남은 결함: " + dtr}</p>
<h4>그림으로 보기 — 왼쪽부터 GPT · 로컬 + 화풍 · 비율 보정(뼈대 겹침)</h4>{ex}'''

def fail_html():
    cat = [("배경이 사라짐(흰 바탕)", "배경", "화풍 이미지의 빈 배경이 따라옴", "② 구조 라이브러리"),
           ("장면 카드 오류", "plain white", "GPT 장면 카드가 배경을 잘못 적음", "① 샘플 분석"),
           ("바닥 없이 떠 있음", "허공", "앉을 곳이 문장에 없음", "③ 프롬프트"),
           ("콜라주 · 인물 중복", "콜라주|세 명", "화풍 이미지 여러 장이 장면을 나눔", "② 구조 라이브러리"),
           ("팔 · 소품이 빠짐", "우산|팔 하나", "생성 중 신체·소품 누락", "④ 생성"),
           ("다리 해부가 어색함", "다리가", "생성 중 해부 오류", "④ 생성"),
           ("포즈 가이드가 그림에 그려짐", "막대 인형", "참고 그림(막대 인형)이 결과에 비쳐 나옴 + 다리 엇갈림", "② 구조 라이브러리")]
    red = {k: v["redo"] for k, v in SL.items() if v.get("redo")}
    used, rows = set(), []
    for nm, pat, why, stage in cat:
        ks = [k for k, r in red.items() if re.search(pat, r) and k not in used and not (nm.startswith("배경") and "plain white" in r)]
        used |= set(ks)
        fix = red[ks[0]].split("→")[-1].strip() if ks and "→" in red[ks[0]] else "배경 줄 강화 + 화풍 이미지의 배경은 무시하라는 문장"
        rows.append(f'<tr><td>{nm}</td><td>{" · ".join(f"<a href=\"src/src_{k.split("_")[1]}.html#{k.split("_")[2]}\">{k[4:]}</a>" for k in ks)}</td><td>{why}</td><td>{E(fix)}</td><td>{stage}</td></tr>')
    left = [k for k in red if k not in used]
    return f'''<p>로컬 + 화풍에서 결함이 있어 시드를 바꿔 다시 그린 기록 {len(red)}자리를 유형으로 나눴습니다. 결함 그림은 지우고 쓰지 않았습니다. GPT 쪽은 완성본 6장(541 네 명, 513 · 548 작화선생)을 다시 그렸습니다.</p>
<table class="tb small"><thead><tr><th>실패 유형</th><th>자리</th><th>원인</th><th>고친 방법</th><th>생긴 단계</th></tr></thead>{"".join(rows)}</table>
{"<p class='small mute'>유형에 넣지 못한 자리: " + ", ".join(left) + "</p>" if left else ""}
<ul><li>배경 손실과 콜라주는 <b>화풍 참고 그림을 더할 때 생기는 부작용</b>입니다. 색감은 지켜 주지만 장면 구성을 흔들 수 있어, 화풍 이미지는 배경이 있는 것으로 만들거나 "배경은 무시" 문장을 함께 써야 합니다.</li>
<li>장면 카드 오류(526)는 GPT가 샘플을 잘못 읽은 경우로, ① 단계의 오류가 끝까지 전해진 사례입니다.</li>
<li>포즈 가이드가 그림에 그려진 경우(587 작화선생)는 구조 라이브러리의 참고 그림이 "따라 할 정보"가 아니라 "그릴 대상"으로 읽힌 경우입니다. 이 자리는 가이드를 빼고 다시 그렸습니다.</li></ul>'''

def cost_html():
    ls = [float(v["sec"]) for v in LOC.values() if v.get("sec")]; ss = [float(v["sec"]) for v in SL.values() if v.get("sec")]
    tin = sum(c.get("_usage", {}).get("input", 0) for c in CHG.values()); tout = sum(c.get("_usage", {}).get("output", 0) for c in CHG.values())
    rts = [t["sec"] for v in RT.values() for t in v["tries"]]
    rows = [("② 로컬 그리기", f"{np.median(ls):.0f}초", f"{sum(ls)/3600:.1f}시간 · {len(ls)}자리", "RTX 5060 Ti, Qwen-Image-2.1 25단계, 장당 요금 없음"),
            ("④ 로컬 + 화풍 그리기", f"{np.median(ss):.0f}초", f"{sum(ss)/3600:.1f}시간 · {len(ss)}자리", "참고 그림 한 장이 더해져 약 1.8배"),
            ("⑤ 비율 보정(322작업)", f"{np.median(rts):.0f}초/시도" if rts else "—", f"{sum(rts)/3600:.1f}시간 · 시도 {len(rts)}번" if rts else "—", "재기(관절점 + 얼굴) 포함, 가끔 600~980초 걸린 시도 있음"),
            ("⑤ 변화 카드(GPT, 328쌍)", "약 15~26초", f"입력 {tin:,} · 출력 {tout:,} 토큰", "gpt-5.5, 그림 작게 보기(detail low)"),
            ("③ GPT 제작본(372장)", "—", "그림 생성 API(장당 요금)", "gpt-image 계열, 금액은 사용량 화면 기준")]
    tr = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td class='small'>{d}</td></tr>" for a, b, c, d in rows)
    return f'''<table class="tb"><thead><tr><th>단계</th><th>한 장(중앙값)</th><th>전체</th><th>조건</th></tr></thead>{tr}</table>
<p class="small mute">로컬 시간은 생성 기록(초)에서 그대로 모았습니다. 같은 카드에서 그림 한 장을 25단계로 그리는 순수 시간은 약 43초입니다(생성형 AI 시리즈 03 실측). 이 실험은 참고 그림이 여러 장이라 더 걸립니다.</p>'''

def loss_html():
    cs = lambda f, s: sum(f(CHG[k][s]) for k in CHG)
    hc = [k for k in CHG if CHG[k]["ref"]["height"] != "eye"]
    rows = [("① 샘플 분석", f'머리 점 2개 미만 {FACT["head_missing"]}/{FACT["n_src"]}, 코를 찾은 샘플 {FACT["nose_found"]}장, 손으로 보충 {len(FACT["manual"])}장, 장면 카드 오류 1건', "관절점 검출기를 그림 속 인물에 맞추기, 머리 어림"),
            ("② 구조 라이브러리", f'포즈 가이드 없음 샘플 2장(8자리), 화풍 이미지 부작용(배경 손실 4 · 콜라주·중복 4자리)', "배경이 있는 화풍 이미지, 가이드 보충"),
            ("③ 프롬프트", f'"정면 눈높이" {eye}/{n_sl}, 앵글이 눈높이로 바뀜 {sum(CHG[k]["st"]["height"]=="eye" for k in hc)}/{len(hc)}, 포즈 문장 단순화', "장면 카드의 카메라·포즈를 그대로 넣기(다음 실험)"),
            ("④ 생성", f'포즈 눈금 {M["loc"]["pose"][0]:.1f} / {M["st"]["pose"][0]:.1f}, 체형 강조 줄어듦 {cs(lambda c: c["body_emphasis"]=="reduced","st")}/328, 옷 길어짐 {cs(lambda c: c["outfit_length"]=="longer","st")}/328', "모델 성향 — 문장으로 고치기 어려움"),
            ("⑤ 평가 · 피드백", "비율 보정: 머리 크기 통과율은 오르지만, 머리를 어림해 넣은 샘플에서 포즈·구도가 GPT에서 멀어짐", "어림 대신 샘플에서 머리 점을 바로 얻기, 머리 위치·목 길이까지 재는 고리"),
            ("⑥ 검증", "관절점 신뢰도 반올림 오류 발견(14쌍 포즈 최대 6.1점)", "독립 재계산을 기본 단계로")]
    tr = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'''<table class="tb"><thead><tr><th>단계</th><th>사라지거나 흔들린 정보(근거)</th><th>고칠 방향</th></tr></thead>{tr}</table>
<div class="three3"><b>정리:</b> 샘플의 포즈·앵글 정보는 주로 <b>① 샘플 분석(관절점 누락)</b>과 <b>③ 프롬프트(정면 눈높이 고정)</b>에서 사라지고, <b>④ 생성</b>에서는 체형 강조가 줄고 옷이 길어지는 모델 성향이 더해집니다. 화풍(색감)은 <b>② 구조 라이브러리</b>에 화풍 참고 그림을 더하면 지켜집니다. 뒤 단계(⑤)에서 머리를 어림으로 채워 비율을 맞추면 원래 자세에서 멀어집니다. 앞에서 사라진 정보는 뒤에서 되살리기 어렵습니다. 그래서 다음 실험은 ③의 카메라·포즈 문장을 샘플대로 되살려 다시 그리는 것입니다.</div>'''

FLOW_HTML, GROUP_HTML, FAIL_HTML, COST_HTML = flow_html(), group_html(), fail_html(), cost_html()

RATIO_HTML, LOSS_HTML = ratio_html(), loss_html()
# ---------------------------------------------------------------- 본문
CSS = open(os.path.join(ROOT, "tools/site.css"), encoding="utf-8").read()
PAGE_CSS = r"""
body{background:#fff}
.wrap{max-width:1080px;margin:0 auto;padding:0 28px}
header.ah{border-bottom:3px solid var(--st);padding:30px 0 18px}header.ah h1{font-size:30px;margin:8px 0}
.nav a{color:var(--link)}
section.s{padding:26px 0 8px;border-bottom:1px solid var(--line)}
section.s>h2{font-size:23px;margin:0 0 6px}section.s>h2 b{font-family:var(--mono);color:var(--st);margin-right:8px}
h3{font-size:18px;margin:22px 0 8px}h4{font-size:14px;margin:12px 0 6px}
.three3{background:#f8f9fa;border:1px solid var(--line);border-radius:12px;padding:14px 18px}
.three3 li{margin:4px 0}
.tb{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0}.tb th,.tb td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
.tb thead th{background:#f8f9fa;font-size:13px}.tb td.nz{font-weight:700}.tb .c-loc{color:var(--loc)}.tb .c-st{color:var(--st)}
.tb tr.sum th,.tb tr.sum td{border-top:2px solid var(--fg)}.tb tr.cls td{color:#2b8a3e;font-weight:700}
.tb.small{font-size:12.5px}.tb code{font-family:var(--mono);font-size:11.5px;white-space:normal}
.chart{width:100%;max-width:640px;height:auto;display:block;margin:8px 0}
.lg{font-size:13px;display:flex;gap:6px 14px;align-items:center;flex-wrap:wrap}.lg i{display:inline-block;width:14px;height:14px;border-radius:3px;margin-right:4px;vertical-align:-2px}
.item{border:1px solid var(--line);border-radius:14px;padding:6px 20px 16px;margin:20px 0;background:#fff}
.item>h3{display:flex;gap:10px;align-items:baseline}.item>h3 .no{font-family:var(--mono);color:var(--st)}
.item .what{font-size:15px}
.ref{background:#f8f9fa;border-left:4px solid #868e96;padding:8px 12px;font-size:13px;margin:10px 0;border-radius:4px}
.rk{font-size:11.5px;font-weight:700;border-radius:5px;padding:2px 7px;color:#fff}.rk.std{background:#2b8a3e}.rk.mix{background:#1971c2}.rk.own{background:#e8590c}
.n3{background:#fff9db;border-radius:10px;padding:10px 14px 10px 34px;font-family:var(--mono);font-size:13px;margin:8px 0}.n3 li{margin:2px 0}
.warn{background:#fff5f5;border-left:4px solid #e03131;padding:8px 12px;font-size:13px;border-radius:4px;margin:10px 0}
.lab{display:grid;grid-template-columns:minmax(260px,1fr) 1fr;gap:16px;align-items:center;background:#f3f0ff;border-radius:12px;padding:12px 16px;margin:10px 0}
.lab svg{width:100%;height:auto;background:#fff;border-radius:10px;border:1px solid #e5dbff}
.lab .ctl{font-size:14px}.lab input[type=range]{width:100%}.lab .out{font-family:var(--mono);font-size:13px;background:#fff;border-radius:8px;padding:8px 10px;margin-top:8px;line-height:1.7}
.lab .out b{font-size:16px;color:var(--st)}
.play{border:1px solid var(--st);background:#fff;color:var(--st);border-radius:999px;padding:3px 12px;font:inherit;font-size:13px;cursor:pointer;margin-bottom:6px}.play.on{background:var(--st);color:#fff}
.two{display:grid;grid-template-columns:1fr 1fr;gap:10px;max-width:520px}.one{max-width:260px}.three{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;max-width:720px}
.pic{margin:0}.pic svg{width:100%;height:auto;display:block;border-radius:8px;background:#f1eee8}.pic figcaption{font-size:12px;margin-top:4px}
.exg{margin:10px 0 16px}.hist{width:100%;max-width:560px;height:auto}
.case{border-top:1px dashed var(--line);padding-top:8px;margin-top:12px}.case h4 a{font-weight:400;color:var(--link);font-size:13px}
.pulse{animation:pl 1.6s ease-in-out infinite}@keyframes pl{50%{opacity:.35}}
.flow{display:flex;flex-wrap:wrap;gap:6px;align-items:stretch;margin:10px 0}.fb{flex:1 1 140px;border:2px solid var(--st);border-radius:10px;padding:8px 10px;background:#f8f6ff;display:flex;flex-direction:column;gap:4px}.fb b{font-size:14px}.fb span{font-size:12px;color:var(--mute)}.fa{align-self:center;color:var(--st);font-weight:700}.sig{color:#e03131}.todo{background:#e7f5ff;border:1px dashed #1971c2;border-radius:10px;padding:10px 14px;font-size:14px}
.refs li{margin:6px 0;font-size:13.5px}.refs a{color:var(--link);word-break:break-all}
.toc{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}.toc a{border:1px solid var(--line);border-radius:999px;padding:4px 12px;font-size:13px;text-decoration:none}.toc a:hover{border-color:var(--st)}
@media(max-width:760px){.wrap{padding:0 14px}.lab{grid-template-columns:1fr}.three{grid-template-columns:1fr 1fr}.tb{font-size:12px}.tb th,.tb td{padding:5px 4px}header.ah h1{font-size:24px}}
"""
HEAD = ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>실험 전체 분석 — GPT 제작본 대비 로컬 · 로컬 + 화풍 (정정 중)</title><meta name="description" content="GPT 제작본을 기준으로 로컬과 로컬 + 화풍 그림을 여섯 항목으로 채점하고, 점수 매기는 법을 그림과 움직이는 실험으로 설명합니다.">'
        '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">'
        '<style>' + CSS + PAGE_CSS + '</style></head><body>' + FIX_NOTE)

BODY = f'''<div class="wrap"><header class="ah"><p class="nav"><a href="index.html">← 갤러리로</a></p>
<div class="eyebrow">Fruit Fly Lab · Score Analysis</div>
<h1>실험 전체 분석 — 생성 프로세스와 GPT 제작본 대비 로컬 · 로컬 + 화풍</h1>
<p class="lede">GPT 제작본 328장을 <b>기준(정답)</b>으로 두고, 같은 샘플·같은 캐릭터를 로컬 Qwen-Image-2.1로 그린 그림(로컬)과 화풍 이미지를 참고 그림으로 더해 그린 그림(로컬 + 화풍)이 얼마나 같은지 여섯 항목으로 채점했습니다.</p>
<p id="question"><b>이 비교가 보려는 것</b> — 그림을 생성할 때 스타일 조건값을 별도로 주면 결과가 어떻게 달라지는가입니다. 로컬(A-2)과 로컬 + 화풍(A-5)은 모델, 우리가 준 캐릭터 ref, 막대 인형, 장면을 적은 글이 같습니다. 다른 것은 스타일입니다. A-2에는 짧은 글 한 줄만 주었고, A-5에는 그 줄 대신 스타일 이미지와 설명문을 주었습니다. 몸 ref도 A-2에서는 몸 비율과 선 · 명암까지, A-5에서는 몸 비율만 따르게 했습니다. 스타일 이미지에도 같은 캐릭터가 그려져 있어, 캐릭터 정보가 한 번 더 전해졌을 수 있습니다. 기준인 GPT 제작본도 같은 스타일 이미지를 참고했으므로, 점수가 오른 것은 그림이 더 좋아졌다는 뜻이 아니라 조건값이 반영되어 기준에 가까워졌다는 뜻입니다. 시드도 같지만, 다시 그린 15자리는 시드와 문장 일부가 다릅니다.</p>
<p class="by">{AUTHOR}</p>
<nav class="toc"><a href="#sum">세 줄 요약</a><a href="#flow">생성 프로세스</a><a href="#how">점수 매기는 법</a><a href="#items">여섯 항목</a><a href="#res">결과</a><a href="#pose">포즈가 낮은 까닭</a><a href="#rating">수위 차이로 달라진 점</a><a href="#head">머리 점과 비율</a><a href="#fail">실패 유형</a><a href="#cost">시간·비용</a><a href="#loss">단계별 정리</a><a href="#refs">참고 문헌</a></nav></header>

<section class="s" id="sum"><h2><b>0</b>처음 오신 분께 — 세 줄 요약</h2>
<ol class="three3"><li><b>무엇을:</b> GPT 그림을 정답으로 두고, 로컬 그림이 색감·구도·카메라·포즈·배경에서 얼마나 같은지 점수로 잽니다. 머리 크기 비율은 통과/불통과로 셉니다.</li>
<li><b>결과:</b> 전체 눈금 점수는 로컬 {ov_loc:.1f} · 로컬 + 화풍 {ov_st:.1f}. 화풍 참고 그림을 더하면 <b>색감</b>이 GPT에 더 가까워지고(그림 {color_better*100:.0f}%에서 더 높음), 가장 낮은 항목은 로컬이 <b>{low_loc[1]}</b>({M["loc"][low_loc[0]][0]:.1f}), 로컬 + 화풍이 <b>{low_st[1]}</b>({M["st"][low_st[0]][0]:.1f})입니다.</li>
<li><b>까닭:</b> 관절점 추출의 한계, 포즈 가이드 없이 그린 그림, 프롬프트의 "정면 눈높이" 문장이 포즈 점수를 깎습니다. 변화 카드로 보면 체형 강조 줄어듦 · 옷 길어짐 · 다리 가림 같은 수위 관련 변화가 로컬 그림 대부분에서 일어났고, 이 변화는 포즈보다 <b>구도</b> 점수를 깎습니다. 앵글이 정면 눈높이로 바뀐 것은 프롬프트 탓, 체형 강조가 줄고 옷이 길어지는 것은 <b>모델 자체 성향</b>으로 보입니다.</li></ol>
{TOP}</section>

<section class="s" id="flow"><h2><b>1</b>생성 프로세스 전체 — 여섯 단계와 실험 설계</h2>{FLOW_HTML}</section>

<section class="s" id="how"><h2><b>2</b>점수 매기는 법 — 회귀와 분류</h2>
<p>지도학습 모델을 평가하는 두 가지 방식과 짝을 지으면 이해하기 쉽습니다. GPT 그림이 <b>정답</b>, 로컬 그림이 <b>예측</b>입니다.</p>
<table class="tb"><thead><tr><th></th><th>회귀형 — 차이가 얼마나 큰가</th><th>분류형 — 통과했나</th></tr></thead>
<tr><th>항목</th><td>화풍(색감) · 구도 · 카메라 · 포즈 · 배경</td><td>비율(머리/어깨), 변화 카드(바뀜/안 바뀜)</td></tr>
<tr><th>예</th><td>정답 팔 방향 30°, 예측 75° → 차이 45°</td><td>머리/어깨 1.40 → 0.80~1.30 밖 → 불통과</td></tr>
<tr><th>모으는 법</th><td>그림마다 0~100점 → 중앙값</td><td>통과한 장 수 ÷ 전체 장 수</td></tr></table>
<p class="small mute">다만 보통의 지도학습과 달리, Qwen은 GPT 그림을 보고 배운 적이 없습니다. "학습한 모델의 정확도"가 아니라 <b>계산 방식이 회귀 오차·분류 정확도와 같다</b>는 뜻입니다. 로컬 + 화풍도 모델을 새로 학습시킨 것이 아니라 화풍 이미지를 참고 그림으로 더 준 것입니다.</p>

<h3>항목끼리 견주려면 눈금을 맞춰야 합니다</h3>
<p>원점수는 항목마다 오를 수 있는 끝이 다릅니다. 색감은 아주 비슷한 그림끼리도 70점 안팎이고, 구도는 85점까지 나옵니다. 그래서 항목마다 두 기준을 실제로 재서 눈금을 맞췄습니다.</p>
<div class="lab" id="w-scale"><svg viewBox="0 0 520 150" aria-label="눈금 맞추기 그림"></svg>
<div class="ctl"><button class="play">▶ 움직여 보기</button>
<label>항목 고르기 <select id="scaleSel">{"".join(f'<option value="{i}">{lab}</option>' for i, lab in IT)}</select></label>
<div class="out" id="scaleOut"></div></div></div>
<ul><li><b>0점</b> = GPT 그림을 <b>다른 샘플</b>의 GPT 그림(같은 캐릭터)과 견줄 때의 중앙값 — "아무 그림끼리 견주면 이 정도"</li>
<li><b>100점</b> = <b>같은 샘플</b>의 GPT 그림끼리(캐릭터만 다름) 견줄 때의 중앙값 — "캐릭터만 바꿔 제대로 옮기면 이 정도"</li></ul>
{num3([f"포즈: 다른 샘플끼리 {SCALE['pose'][0]:.1f}점, 같은 샘플 GPT끼리 {SCALE['pose'][1]:.1f}점", f"로컬 원점수 {R['loc']['pose'][0]:.1f}점이면", f"({R['loc']['pose'][0]:.1f} − {SCALE['pose'][0]:.1f}) ÷ ({SCALE['pose'][1]:.1f} − {SCALE['pose'][0]:.1f}) × 100 = {(R['loc']['pose'][0]-SCALE['pose'][0])/(SCALE['pose'][1]-SCALE['pose'][0])*100:.1f}점"])}
<p class="small mute">0점보다 낮으면 "다른 샘플의 그림보다도 덜 비슷하다", 100점보다 높으면 "GPT끼리보다 더 비슷하다"는 뜻입니다. 0점·100점 기준은 샘플 82장 × 캐릭터 짝 4쌍(328쌍)으로 쟀습니다(카메라는 관절점을 잡은 쌍만).</p></section>

<section class="s" id="items"><h2><b>3</b>여섯 항목 — 무엇을, 어떻게 재나</h2>
<p>항목마다 ① 무엇을 재나 ② 움직여 보는 실험 ③ 숫자로 한 번 해 보기 ④ 실제 그림 두 쌍 ⑤ 근거 문헌 ⑥ 주의할 점 순서로 봅니다.</p>

<div class="item" id="i-color"><h3><span class="no">①</span>화풍(색감) — 색 분포가 겹치는 넓이</h3>
<p class="what">그림의 모든 점을 색상(빨강·주황·노랑…) 18묶음 × 채도(진하기) 8단계, 모두 144묶음으로 나눠 세면 "색 분포 막대그래프"가 됩니다. 두 그림의 막대그래프를 포개서 <b>겹친 넓이</b>를 점수로 씁니다. 밝기는 배경·빛이 크게 바꾸므로 여기서는 빼고 배경 항목에서 봅니다.</p>
<div class="lab" id="w-color"><svg viewBox="0 0 520 190" aria-label="색 분포 겹치기 실험"></svg>
<div class="ctl"><button class="play">▶ 움직여 보기</button><label>로컬 그림의 색을 옮겨 보기 <input type="range" min="0" max="100" value="0"></label><div class="out"></div></div></div>
{num3(["GPT 그림: 빨강 40% · 파랑 60%", "로컬 그림: 빨강 20% · 파랑 80%", "겹친 넓이 = min(40, 20) + min(60, 80) = 20 + 60 = 80% → 80점"])}
{EX_COLOR}
{ref("std", "색 히스토그램 교집합 — Swain & Ballard (1991) <i>Color Indexing</i>. 두 색 분포가 겹치는 양으로 그림이 같은지 찾는 방법. 이 갤러리는 OpenCV의 같은 계산(HISTCMP_INTERSECT)을 씁니다.")}
<div class="warn">색만 봅니다. 선 굵기·붓질·질감 같은 화풍은 이 점수에 들어가지 않습니다(그런 화풍은 CSD 같은 학습된 화풍 모델로 따로 잴 수 있음 — 참고 문헌 8).</div></div>

<div class="item" id="i-comp"><h3><span class="no">②</span>구도 — 인물 상자가 겹치는 비율(IoU)</h3>
<p class="what">관절점을 모두 감싸는 상자를 "인물 상자"로 봅니다. 두 그림의 상자를 포개서 <b>겹친 넓이 ÷ 합친 넓이</b>를 점수로 씁니다. 인물이 같은 자리에 같은 크기로 있으면 1(100점), 전혀 안 겹치면 0입니다.</p>
<div class="lab" id="w-iou"><svg viewBox="0 0 520 300" aria-label="상자 겹치기 실험"></svg>
<div class="ctl"><button class="play">▶ 움직여 보기</button><label>로컬 상자 옮기기 <input type="range" id="iouX" min="-100" max="100" value="30"></label><label>로컬 상자 크기 <input type="range" id="iouS" min="50" max="150" value="100"></label><div class="out"></div></div></div>
{num3(["GPT 상자 넓이 100, 로컬 상자 넓이 100, 겹친 넓이 60", "합친 넓이 = 100 + 100 − 60 = 140", "IoU = 60 ÷ 140 = 0.43 → 43점"])}
<p class="small mute">실제 그림: <b style="color:#e8590c">주황 점선</b> = GPT 인물 상자, <b style="color:#6741d9">보라 점선</b> = 로컬 + 화풍 인물 상자</p>{EX_COMP}
{ref("std", "IoU(Intersection over Union) — COCO 물체 검출 평가의 기본 계산(Lin 외, 2014). 이 갤러리는 검출 상자 대신 관절점으로 만든 상자를 씁니다.")}
<div class="warn">관절점을 못 잡은 손·발이 있으면 상자가 작아집니다. 두 명이 나오는 그림은 앞쪽 한 사람만 봅니다.</div></div>

<div class="item" id="i-cam"><h3><span class="no">③</span>카메라 — 몸을 돌린 정도와 기울기</h3>
<p class="what">사람이 카메라 쪽에서 옆으로 몸을 돌리면, 화면에 보이는 <b>어깨너비가 줄어듭니다</b>. 몸통 길이는 거의 그대로입니다. 그래서 "어깨너비 ÷ 몸통 길이"로 몸을 돌린 정도를 어림하고, 어깨선이 기운 각도도 함께 봅니다.</p>
<div class="lab" id="w-cam"><svg viewBox="0 0 520 260" aria-label="몸 돌리기 실험"></svg>
<div class="ctl"><button class="play">▶ 움직여 보기</button><label>로컬 인물이 몸을 돌린 각도 <input type="range" min="0" max="90" value="40"></label><div class="out"></div></div></div>
{num3(["GPT: 어깨너비 ÷ 몸통 길이 = 0.90, 로컬: 0.60 → 차이 0.30", "돌린 정도 점수 = 100 − 0.30 ÷ 0.6 × 100 = 50점, 기울기 차이 0° → 100점", "카메라 점수 = (50 + 100) ÷ 2 = 75점"])}
<p class="small mute">실제 그림: 관절점을 이은 뼈대</p>{EX_CAM}
{ref("own", "자체 방식. 어깨너비 차이 0.6, 기울기 차이 30°에서 0점이 되게 정한 예시값입니다. 아래에서 올려다보는 앵글처럼 카메라 높이는 이 방법으로 잘 잡히지 않아, 변화 카드(GPT가 그림을 보고 적은 앵글)로 보충합니다.")}
<div class="warn">어깨나 엉덩이 관절점을 못 잡으면 잴 수 없습니다. 로컬 {M['loc']['cam'][1]}장 · 로컬 + 화풍 {M['st']['cam'][1]}장만 쟀습니다.</div></div>

<div class="item" id="i-pose"><h3><span class="no">④</span>포즈 — 관절점이 얼마나 가까운가(OKS)</h3>
<p class="what">사람 몸의 관절점 17개(코·눈·귀·어깨·팔꿈치·손목·엉덩이·무릎·발목)를 두 그림에서 찾습니다. 구도 차이는 ②에서 봤으니, 먼저 로컬 인물을 GPT 인물의 가운데·키에 맞춰 옮긴 뒤 점마다 거리를 잽니다. 거리가 0이면 1점, 멀어질수록 0점에 가까워지고, 점마다 허용 폭이 다릅니다(눈은 좁게, 엉덩이는 넓게).</p>
<div class="lab" id="w-oks"><svg viewBox="0 0 520 320" aria-label="관절점 거리 실험"></svg>
<div class="ctl"><button class="play">▶ 움직여 보기</button><label>로컬 인물의 오른팔 각도 <input type="range" min="-90" max="90" value="35"></label><div class="out"></div></div></div>
{num3(["팔꿈치 거리 20px, 인물 넓이 40,000px², 팔꿈치 허용 폭 σ = 0.072", "이 점의 점수 = exp(−20² ÷ (2 × 40,000 × 0.072²)) = exp(−0.96) = 0.38", "17개 점의 평균 = OKS, × 100 = 포즈 점수 (정답에 있는데 예측에 없는 점은 0)"])}
<p class="small mute">실제 그림: 관절점을 이은 뼈대</p>{EX_POSE}
{ref("std", "OKS(Object Keypoint Similarity) — COCO 관절점 평가의 표준 점수. 생성 그림의 포즈 평가에서도 생성된 그림에서 관절점을 다시 뽑아 입력 포즈와 견주는 방법을 씁니다(HumanSD, Readout Guidance — 참고 문헌 4·5). 인물 넓이는 관절점 상자로 어림했습니다.")}
<div class="warn">OKS는 엄격해서 원점수가 낮게 나옵니다. 같은 샘플의 GPT 그림끼리도 중앙값 {SCALE['pose'][1]:.1f}점입니다. 그래서 눈금 점수로 봅니다. 보조로 팔·다리 뼈 10개의 방향 차이 점수(0° = 100점, 90° = 0점)도 쟀습니다: 로컬 {ex_pose_angle('loc'):.1f} · 로컬 + 화풍 {ex_pose_angle('st'):.1f}.</div></div>

<div class="item" id="i-ratio"><h3><span class="no">⑤</span>비율 — 머리 크기가 성인 비율인가 (분류)</h3>
<p class="what">애니 얼굴 검출기로 얼굴 높이를, 관절점으로 어깨너비를 잽니다. <b>얼굴 높이 ÷ 어깨너비</b>가 0.80~1.30 안이면 통과입니다. GPT와 견주지 않고 같은 기준을 모든 그림에 씁니다.</p>
<div class="lab" id="w-ratio"><svg viewBox="0 0 520 300" aria-label="머리 크기 실험"></svg>
<div class="ctl"><button class="play">▶ 움직여 보기</button><label>머리 크기 <input type="range" min="50" max="180" value="100"></label><div class="out"></div></div></div>
{num3(["얼굴 높이 150px, 어깨너비 120px", "150 ÷ 120 = 1.25", "0.80~1.30 안 → 통과"])}
{EX_RATIO}
{ref("own", "자체 방식. 기준 0.80~1.30은 이 갤러리의 GPT·로컬 결과 수백 장의 측정 분포로 정한 예시값입니다. 얼굴 검출은 lbpcascade_animeface(참고 문헌 10).")}
<div class="warn">앉은 자세·옆모습에서는 어깨너비가 줄어 값이 커질 수 있습니다. 얼굴이나 어깨를 못 찾은 그림(로컬 {328-rn_loc}장 · 로컬 + 화풍 {328-rn_st}장)은 세지 않았습니다.</div></div>

<div class="item" id="i-bg"><h3><span class="no">⑥</span>배경 — 가장자리 띠의 색과 무늬</h3>
<p class="what">그림 바깥 8% 띠는 대개 배경입니다. 이 띠의 <b>평균 색 차이</b>(사람 눈에 맞춘 색 차이 공식 CIEDE2000)와 <b>무늬 정도</b>(밝기가 얼마나 들쭉날쭉한가) 차이를 반씩 더합니다.</p>
<div class="lab" id="w-bg"><svg viewBox="0 0 520 210" aria-label="배경 색 차이 실험"></svg>
<div class="ctl"><button class="play">▶ 움직여 보기</button><label>로컬 배경 색 바꾸기 <input type="range" min="0" max="100" value="30"></label><div class="out"></div></div></div>
{num3(["가장자리 색 차이 ΔE00 = 12 → 100 − 12 ÷ 30 × 100 = 60점", "무늬 정도 차이 = 5 → 100 − 5 ÷ 20 × 100 = 75점", "배경 점수 = (60 + 75) ÷ 2 = 67.5점"])}
<p class="small mute">실제 그림: 깜빡이는 띠가 잰 부분</p>{EX_BG}
{ref("mix", "색 차이는 표준 공식 CIEDE2000(Sharma·Wu·Dalal 2005, 참고 문헌 3). 가장자리 띠를 배경으로 보는 것과 30·20에서 0점이 되게 한 값은 자체 방식(예시값)입니다.")}
<div class="warn">인물이 화면 끝까지 차 있으면 띠에 인물이 들어갑니다. 배경을 따로 오려 내는 방법(분할 모델)을 쓰면 더 정확해집니다.</div></div></section>

<section class="s" id="res"><h2><b>4</b>결과 — 항목별 · 캐릭터별</h2>
<h3>항목별 눈금 점수(중앙값)</h3>{legend()}{CHART_ALL}
<p class="small mute">빨간 바탕은 0점 아래(다른 샘플의 그림보다도 덜 비슷함). 색감은 로컬 + 화풍이 높고, 나머지 항목은 둘이 비슷합니다.</p>
<h3>포즈 눈금 점수 — 캐릭터별</h3>{legend()}{CHART_CH}
<h3>비율 통과율 (분류)</h3>{CHART_RATIO}{GROUP_HTML}</section>

<section class="s" id="pose"><h2><b>5</b>포즈 점수가 낮게 나오는 까닭</h2>
<h3>① 애니 그림에서는 관절점을 뽑기가 어렵습니다</h3>
<ul><li>샘플 {fm['n_src']}장 중 코를 찾은 그림(신뢰도 0.3 이상)은 <b>{fm['nose_found']}장</b>, 머리 점(코·눈·귀)이 2개 미만인 그림이 <b>{fm['head_missing']}장({fm['head_missing']/fm['n_src']*100:.0f}%)</b>입니다.</li>
<li>{len(fm['manual'])}장(src_{", src_".join(fm['manual'])})은 손으로 점을 보충했습니다.</li>
<li>이 문제는 연구에서도 알려져 있습니다. 사진으로 학습한 관절점 모델은 그림·만화 속 인물에서 성능이 크게 떨어집니다(Human-Art, CVPR 2023 — 참고 문헌 6).</li></ul>
<h3>② 포즈 가이드 없이 그린 그림</h3>
<p>src_529 · src_549는 처음에 관절점을 하나도 못 잡아 <b>막대 인형 없이 문장만으로</b> 그렸습니다(로컬·로컬 + 화풍 각 4장). 포즈 눈금 점수: 가이드 없음 로컬 {pose_ng['loc']:.1f} · 로컬 + 화풍 {pose_ng['st']:.1f}, 가이드 있음 로컬 {pose_g['loc']:.1f} · 로컬 + 화풍 {pose_g['st']:.1f}.</p>
<h3>③ 프롬프트가 카메라를 정면 눈높이로 고정했습니다</h3>
<p>로컬 + 화풍 프롬프트 {n_sl}개 중 <b>{eye}개</b>에 <code>eye-level camera, facing the camera</code>(눈높이, 정면)가 들어 있습니다. 처음 로컬 작업 문장의 기본값이 그대로 따라온 것입니다. 포즈 문장도 장면 카드보다 단순해졌습니다.</p>
<table class="tb"><thead><tr><th>그림</th><th>장면 카드(샘플)</th><th>로컬 프롬프트</th></tr></thead>{"".join(f"<tr><td>src_{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in ex3)}</table></section>

<section class="s" id="rating"><h2><b>6</b>수위 차이로 달라진 점</h2>
<p>샘플과 GPT 제작본에는 낮은 앵글, 뒷모습, 무릎 세우기, 짧은 치마처럼 체형을 강조하는 구도가 있습니다. 로컬 그림에서는 이런 부분이 정면 눈높이·평범한 자세·긴 옷으로 바뀐 경우가 많고, 그만큼 포즈·구도·카메라 점수가 깎입니다. 이 갤러리는 수위를 따로 판단하지 않고, <b>무엇이 달라졌는지</b>만 셉니다.</p>
<table class="tb"><thead><tr><th>변화 유형</th><th>예</th><th>깎이는 항목</th></tr></thead>
<tr><td>① 체형 강조가 줄어듦</td><td>과장된 체형·몸에 붙는 옷 → 보통 체형·여유 있는 옷</td><td>비율 · 구도</td></tr>
<tr><td>② 앵글·시선이 바뀜</td><td>낮은 앵글 · 뒷모습 · 어깨 너머 돌아보기 → 정면 눈높이</td><td>카메라 · 포즈 · 구도</td></tr>
<tr><td>③ 의상 길이가 바뀜</td><td>짧은 치마 → 긴 치마, 다리가 드러남 → 가려짐</td><td>색감 · 배경</td></tr>
<tr><td>④ 자세가 바뀜</td><td>무릎 세우기 · 다리 들기 → 서기 · 앉기</td><td>포즈</td></tr></table>
{CHG_HTML}
<h3>작화선생 다섯 장</h3><p class="small mute">왼쪽부터 GPT · 로컬 · 로컬 + 화풍. 다섯 장 모두 샘플의 특이한 앵글·자세가 로컬 프롬프트에서 정면 눈높이와 단순한 자세로 바뀌었습니다.</p>{CASES_HTML}</section>

<section class="s" id="head"><h2><b>7</b>머리 점이 빠진 포즈 가이드와 신체 비율</h2>
<p>샘플에서 머리 점을 못 잡으면 막대 인형에 머리가 없습니다. 머리 크기(머리/어깨)가 기준을 벗어난 비율을 견줘 보면 다음과 같습니다.</p>
<table class="tb"><thead><tr><th>샘플의 머리 점</th><th class="c-loc">로컬 불통과</th><th class="c-st">로컬 + 화풍 불통과</th></tr></thead>
<tr><td>빠짐 ({fm['head_missing']}장)</td><td>{rf('miss','loc')}</td><td>{rf('miss','st')}</td></tr>
<tr><td>있음 ({fm['n_src']-fm['head_missing']}장)</td><td>{rf('have','loc')}</td><td>{rf('have','st')}</td></tr></table>
<p>머리 <b>크기</b>만 보면 머리 점이 빠진 쪽이 더 나쁘지 않았습니다. src_556 하루처럼 어색해 보이는 그림은 머리 크기보다 <b>머리 위치·목 길이·몸 길이</b>가 달라진 경우로 보입니다. 지금 방법으로는 등신(키 ÷ 머리)이 앉은 자세와 관절점 오차 때문에 크게 흔들려 판정하지 못했습니다.</p>
{HEAD556}
{RATIO_HTML}</section>

<section class="s" id="fail"><h2><b>8</b>다시 그린 기록 — 프로세스 실패 유형</h2>{FAIL_HTML}</section>

<section class="s" id="cost"><h2><b>9</b>단계별 시간 · 비용</h2>{COST_HTML}</section>

<section class="s" id="loss"><h2><b>10</b>단계별로 사라지는 정보 — 정리</h2>{LOSS_HTML}</section>

<section class="s" id="refs"><h2><b>11</b>참고 문헌과 도구</h2><ol class="refs">
<li>COCO Keypoint Evaluation — OKS 정의와 관절점별 허용 폭. <a href="https://cocodataset.org/#keypoints-eval">cocodataset.org/#keypoints-eval</a></li>
<li>Lin, T.-Y. 외 (2014). Microsoft COCO: Common Objects in Context. ECCV. — IoU 기반 검출 평가. <a href="https://arxiv.org/abs/1405.0312">arXiv:1405.0312</a></li>
<li>Sharma, G., Wu, W., Dalal, E. N. (2005). The CIEDE2000 Color-Difference Formula. Color Research and Application 30(1), 21–30. <a href="https://hajim.rochester.edu/ece/sites/gsharma/ciede2000/">구현 노트</a></li>
<li>Ju, X. 외 (2023). HumanSD: A Native Skeleton-Guided Diffusion Model for Human Image Generation. ICCV. — 생성 그림에서 포즈를 다시 뽑아 AP로 평가. <a href="https://arxiv.org/abs/2304.04269">arXiv:2304.04269</a></li>
<li>Luo, G. 외 (2024). Readout Guidance: Learning Control from Diffusion Features. CVPR. — 생성 그림에서 OpenPose로 포즈를 뽑아 PCK로 평가. <a href="https://arxiv.org/abs/2312.02150">arXiv:2312.02150</a></li>
<li>Ju, X. 외 (2023). Human-Art: A Versatile Human-Centric Dataset Bridging Natural and Artificial Scenes. CVPR. — 그림 속 인물에서 기존 모델 성능 저하. <a href="https://idea-research.github.io/HumanArt">idea-research.github.io/HumanArt</a></li>
<li>Swain, M. J., Ballard, D. H. (1991). Color Indexing. International Journal of Computer Vision 7(1), 11–32. — 색 히스토그램 교집합. <a href="https://doi.org/10.1007/BF00130487">doi:10.1007/BF00130487</a></li>
<li>Somepalli, G. 외 (2024). Measuring Style Similarity in Diffusion Models. — 선·질감까지 보는 화풍 유사도(CSD), 다음 과제. <a href="https://arxiv.org/abs/2404.01292">arXiv:2404.01292</a></li>
<li>관절점 도구: Ultralytics YOLO11 pose(갤러리 그림), rtmlib · RTMPose(로컬 서버). <a href="https://arxiv.org/abs/2303.07399">RTMPose arXiv:2303.07399</a></li>
<li>애니 얼굴 검출: nagadomi, lbpcascade_animeface (MIT). <a href="https://github.com/nagadomi/lbpcascade_animeface">github.com/nagadomi/lbpcascade_animeface</a></li></ol>
<h3>검증 코드 — 이 페이지의 숫자를 처음부터 다시 계산하기</h3>
<p><a href="https://github.com/adminmrobo/fruitfly-lab-gpt-image-gallery/blob/main/tools/verify_analysis.py"><code>tools/verify_analysis.py</code></a>는 <code>score.py</code>를 가져다 쓰지 않고 같은 정의로 공식을 새로 짜서 328쌍을 다시 잽니다. 분석에 나오는 개념(데이터 · 특징 · 항목 · 방법 · 근거 문헌 · 눈금 · 집계 · 사실 · 결론 · 한계) 61개를 노드로, 관계 129개를 엣지로 선언한 <b>온톨로지 그래프</b>가 코드의 뼈대이고, 계산 단계는 "무엇에서 만들어지나" 엣지를 따라 정한 순서로 돕니다. 공식 단위 시험 15개(CIEDE2000은 Sharma 외 2005의 공개 시험값), 저장된 점수와의 대조, 이 페이지 숫자와의 대조 결과는 <a href="https://github.com/adminmrobo/fruitfly-lab-gpt-image-gallery/blob/main/docs/verify_report.md">검증 보고서</a>에 있고, 그래프는 <a href="data/analysis_ontology.json">JSON-LD</a> · <a href="https://github.com/adminmrobo/fruitfly-lab-gpt-image-gallery/blob/main/docs/analysis_ontology.mmd">Mermaid</a>로 내보냅니다.</p>
<div class="warn"><b>검증으로 찾아 고친 점:</b> 처음 계산에서는 관절점 신뢰도를 소수 둘째 자리로 반올림한 뒤 문턱 0.3과 견줘서, 0.304 같은 점이 '안 보이는 점'으로 빠졌습니다. 이 때문에 14쌍의 포즈 점수가 최대 6.1점 달랐고, 중간 반올림 때문에 눈금 점수가 0.1~0.2 어긋났습니다. 반올림을 저장할 때만 하도록 고쳐 다시 계산했고, 지금 페이지의 숫자는 검증 코드의 재계산과 일치합니다.</div>
<p class="small mute">점수 계산 코드: 저장소의 <code>tools/score.py</code>(점수), <code>tools/measure.py</code>(머리/어깨), <code>tools/build_analysis.py</code>(이 페이지), <code>tools/verify_analysis.py</code>(검증). 0점·100점이 되는 값(30, 20, 0.6 등)과 비율 기준 0.80~1.30은 모두 이 갤러리에서 정한 예시값입니다.</p></section>
<footer><p class="nav"><a href="index.html">← 갤러리로</a></p><p>{AUTHOR}</p></footer></div>'''

JS = r"""
const SC=__SCALE__,ITN=__ITN__;
const $=(s,r=document)=>r.querySelector(s);
const NS='http://www.w3.org/2000/svg';
function el(t,a,txt){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(txt!==undefined)e.textContent=txt;return e}
function clr(s){while(s.firstChild)s.removeChild(s.firstChild)}
function autoplay(box,input,lo,hi){const b=box.querySelector('.play');let on=false,t0=0,raf=0;
 const step=ts=>{if(!on)return;if(!t0)t0=ts;const p=(Math.sin((ts-t0)/900)+1)/2;input.value=lo+(hi-lo)*p;input.dispatchEvent(new Event('input'));raf=requestAnimationFrame(step)};
 b.onclick=()=>{on=!on;b.classList.toggle('on',on);b.textContent=on?'■ 멈추기':'▶ 움직여 보기';t0=0;if(on)raf=requestAnimationFrame(step)}}
// 눈금
(function(){const box=$('#w-scale'),svg=box.querySelector('svg'),sel=$('#scaleSel'),out=$('#scaleOut');let anim=0,ph=0;
 function draw(t){clr(svg);const [lo,hi]=SC[sel.value],lc=SC[sel.value][4],sc=SC[sel.value][5];const X=v=>60+v*4;
  svg.append(el('line',{x1:20,y1:80,x2:500,y2:80,stroke:'#adb5bd','stroke-width':2}));
  [[0,'0점','다른 샘플','#868e96'],[100,'100점','같은 샘플 GPT끼리','#2b8a3e']].forEach(([v,a,b,c])=>{svg.append(el('line',{x1:X(v),y1:66,x2:X(v),y2:94,stroke:c,'stroke-width':3}));svg.append(el('text',{x:X(v),y:58,'text-anchor':'middle','font-size':13,'font-weight':700,fill:c},a));svg.append(el('text',{x:X(v),y:112,'text-anchor':'middle','font-size':11.5,fill:c},b))});
  const f=Math.min(1,t);[[lc,'#2b6cb0','로컬',130],[sc,'#6741d9','로컬+화풍',142]].forEach(([v,c,n,y])=>{const x=X(v*f);svg.append(el('circle',{cx:x,cy:80,r:7,fill:c}));svg.append(el('text',{x:x,y:y,'text-anchor':'middle','font-size':11.5,fill:c,'font-weight':700},n+' '+(v*f).toFixed(1)))});
  svg.append(el('text',{x:20,y:24,'font-size':13,'font-weight':700},ITN[sel.value]+' — 원점수 '+lo.toFixed(1)+'이 0점, '+hi.toFixed(1)+'이 100점'));
  out.innerHTML='눈금 점수 = (원점수 − '+lo.toFixed(1)+') ÷ ('+hi.toFixed(1)+' − '+lo.toFixed(1)+') × 100<br>로컬 <b>'+lc.toFixed(1)+'</b> · 로컬+화풍 <b>'+sc.toFixed(1)+'</b> (중앙값)'}
 sel.onchange=()=>{ph=0;draw(1)};draw(1);
 box.querySelector('.play').onclick=e=>{ph=0;const b=e.target;cancelAnimationFrame(anim);const t0=performance.now();const st=ts=>{const t=(ts-t0)/1400;draw(t);if(t<1)anim=requestAnimationFrame(st)};anim=requestAnimationFrame(st)}})();
// 색감
(function(){const box=$('#w-color'),svg=box.querySelector('svg'),inp=box.querySelector('input'),out=box.querySelector('.out');
 const G=[2,5,12,18,10,4,2,1,1,3,8,14,10,5,3,1,1,0].map(v=>v/100);
 function draw(){clr(svg);const p=inp.value/100;const n=G.length,bw=480/n;
  const L=G.map((v,i)=>{const j=Math.floor(i-p*6),f=i-p*6-j;const a=G[(j%n+n)%n],b=G[((j+1)%n+n)%n];return a*(1-f)+b*f});
  let ov=0;for(let i=0;i<n;i++){const g=G[i]*600,l=L[i]*600,m=Math.min(g,l);ov+=Math.min(G[i],L[i]);const x=20+i*bw;
   svg.append(el('rect',{x:x+1,y:150-g,width:bw-2,height:g,fill:'#e8590c',opacity:.45}));svg.append(el('rect',{x:x+1,y:150-l,width:bw-2,height:l,fill:'#6741d9',opacity:.45}));
   svg.append(el('rect',{x:x+1,y:150-m,width:bw-2,height:m,fill:'#2b8a3e'}));svg.append(el('rect',{x:x+1,y:156,width:bw-2,height:10,fill:'hsl('+(i*360/n)+',75%,55%)'}))}
  svg.append(el('text',{x:20,y:20,'font-size':12.5},'주황 = GPT, 보라 = 로컬, 초록 = 겹친 넓이'));svg.append(el('text',{x:20,y:186,'font-size':11,fill:'#868e96'},'색상 →'));
  out.innerHTML='겹친 넓이 = '+(ov*100).toFixed(0)+'%<br>색감 점수 = <b>'+(ov*100).toFixed(0)+'점</b>'}
 inp.oninput=draw;draw();autoplay(box,inp,0,100)})();
// IoU
(function(){const box=$('#w-iou'),svg=box.querySelector('svg'),ix=$('#iouX'),is=$('#iouS'),out=box.querySelector('.out');
 function draw(){clr(svg);const gx=190,gy=50,gw=140,gh=210,s=is.value/100,lw=gw*s,lh=gh*s,lx=gx+gw/2-lw/2+ +ix.value,ly=gy+gh-lh;
  svg.append(el('rect',{x:10,y:10,width:500,height:280,fill:'#f8f9fa',stroke:'#dee2e6'}));
  const iw=Math.max(0,Math.min(gx+gw,lx+lw)-Math.max(gx,lx)),ih=Math.max(0,Math.min(gy+gh,ly+lh)-Math.max(gy,ly));
  if(iw*ih>0)svg.append(el('rect',{x:Math.max(gx,lx),y:Math.max(gy,ly),width:iw,height:ih,fill:'#2b8a3e',opacity:.45}));
  svg.append(el('rect',{x:gx,y:gy,width:gw,height:gh,fill:'none',stroke:'#e8590c','stroke-width':3,'stroke-dasharray':'8 4'}));
  svg.append(el('rect',{x:lx,y:ly,width:lw,height:lh,fill:'none',stroke:'#6741d9','stroke-width':3}));
  svg.append(el('text',{x:20,y:30,'font-size':12.5},'주황 = GPT 인물 상자, 보라 = 로컬, 초록 = 겹친 부분'));
  const A=gw*gh,B=lw*lh,I=iw*ih,U=A+B-I;out.innerHTML='겹친 넓이 '+(I/A*100).toFixed(0)+' · 합친 넓이 '+(U/A*100).toFixed(0)+' (GPT 상자 = 100)<br>IoU = '+(I/U).toFixed(2)+' → 구도 점수 <b>'+(I/U*100).toFixed(0)+'점</b>'}
 ix.oninput=is.oninput=draw;draw();autoplay(box,ix,-110,110)})();
// 카메라
(function(){const box=$('#w-cam'),svg=box.querySelector('svg'),inp=box.querySelector('input'),out=box.querySelector('.out');
 function fig(cx,yaw,c,lab){const W=110*Math.cos(yaw*Math.PI/180)+12,T=120;const g=el('g',{});
  g.append(el('circle',{cx:cx,cy:60,r:22,fill:'#fff',stroke:c,'stroke-width':3}));
  g.append(el('line',{x1:cx-W/2,y1:95,x2:cx+W/2,y2:95,stroke:c,'stroke-width':5,'stroke-linecap':'round'}));
  g.append(el('line',{x1:cx,y1:95,x2:cx,y2:95+T,stroke:c,'stroke-width':3,'stroke-dasharray':'5 4'}));
  g.append(el('line',{x1:cx-W/2,y1:95,x2:cx-W/3,y2:95+T,stroke:c,'stroke-width':3}));g.append(el('line',{x1:cx+W/2,y1:95,x2:cx+W/3,y2:95+T,stroke:c,'stroke-width':3}));
  g.append(el('text',{x:cx,y:250,'text-anchor':'middle','font-size':12,fill:c,'font-weight':700},lab+' · 어깨 '+W.toFixed(0)+' ÷ 몸통 '+T));svg.append(g);return W/T}
 function draw(){clr(svg);const y=+inp.value;const g=fig(130,10,'#e8590c','GPT(거의 정면)'),l=fig(390,y,'#6741d9','로컬('+y+'°)');
  const d=Math.abs(g-l),s1=Math.max(0,100-d/.6*100),sc=(s1+100)/2;
  out.innerHTML='돌린 정도: '+g.toFixed(2)+' vs '+l.toFixed(2)+' → 차이 '+d.toFixed(2)+' → '+s1.toFixed(0)+'점<br>기울기 차이 0° → 100점<br>카메라 점수 = <b>'+sc.toFixed(0)+'점</b>'}
 inp.oninput=draw;draw();autoplay(box,inp,0,90)})();
// OKS
(function(){const box=$('#w-oks'),svg=box.querySelector('svg'),inp=box.querySelector('input'),out=box.querySelector('.out');
 const K=[.026,.025,.025,.035,.035,.079,.079,.072,.072,.062,.062,.107,.107,.087,.087,.089,.089];
 const base=[[0,-120],[-6,-126],[6,-126],[-14,-122],[14,-122],[-40,-90],[40,-90],[-58,-40],[58,-40],[-62,10],[62,10],[-26,10],[26,10],[-28,80],[28,80],[-30,150],[30,150]];
 const area=120*290*.53,LB=[[5,7],[7,9],[6,8],[8,10],[5,6],[5,11],[6,12],[11,12],[11,13],[13,15],[12,14],[14,16],[0,5],[0,6]];
 function pose(a){const p=base.map(q=>q.slice());const r=a*Math.PI/180;const sx=p[6][0],sy=p[6][1];const L1=55,L2=52;
  p[8]=[sx+L1*Math.sin(r+.35),sy+L1*Math.cos(r+.35)];p[10]=[p[8][0]+L2*Math.sin(r+.2),p[8][1]+L2*Math.cos(r+.2)];return p}
 function draw(){clr(svg);const a=+inp.value,G=pose(10),X=pose(a),cx=260,cy=150;let sum=0;
  for(let i=0;i<17;i++){const s=K[i]*Math.sqrt(area);svg.append(el('circle',{cx:cx+G[i][0],cy:cy+G[i][1],r:s*2,fill:'#e8590c',opacity:.12}))}
  [[G,'#e8590c'],[X,'#6741d9']].forEach(([P,c])=>{LB.forEach(([i,j])=>svg.append(el('line',{x1:cx+P[i][0],y1:cy+P[i][1],x2:cx+P[j][0],y2:cy+P[j][1],stroke:c,'stroke-width':3,opacity:.85})));P.forEach(q=>svg.append(el('circle',{cx:cx+q[0],cy:cy+q[1],r:3.5,fill:c})))});
  const per=[];for(let i=0;i<17;i++){const d2=(G[i][0]-X[i][0])**2+(G[i][1]-X[i][1])**2;const v=Math.exp(-d2/(2*area*K[i]**2));per.push(v);sum+=v}
  svg.append(el('text',{x:14,y:20,'font-size':12.5},'주황 = GPT, 보라 = 로컬, 연한 원 = 점마다 허용 폭'));
  out.innerHTML='팔꿈치 '+per[8].toFixed(2)+' · 손목 '+per[10].toFixed(2)+' · 나머지 15개 1.00<br>OKS = 17개 평균 = '+(sum/17).toFixed(2)+' → 포즈 점수 <b>'+(sum/17*100).toFixed(0)+'점</b>'}
 inp.oninput=draw;draw();autoplay(box,inp,-90,90)})();
// 비율
(function(){const box=$('#w-ratio'),svg=box.querySelector('svg'),inp=box.querySelector('input'),out=box.querySelector('.out');
 function draw(){clr(svg);const s=inp.value/100,fh=96*s,sw=100,cx=150;
  svg.append(el('ellipse',{cx:cx,cy:130-fh/2,rx:fh*.42,ry:fh/2,fill:'#fff',stroke:'#6741d9','stroke-width':3}));
  svg.append(el('line',{x1:cx-sw/2,y1:140,x2:cx+sw/2,y2:140,stroke:'#6741d9','stroke-width':5,'stroke-linecap':'round'}));
  svg.append(el('line',{x1:cx,y1:140,x2:cx,y2:290,stroke:'#6741d9','stroke-width':3}));
  svg.append(el('line',{x1:cx+fh*.42+12,y1:130-fh,x2:cx+fh*.42+12,y2:130,stroke:'#868e96','stroke-width':1.5}));svg.append(el('text',{x:cx+fh*.42+18,y:130-fh/2,'font-size':11.5,fill:'#868e96'},'얼굴 '+fh.toFixed(0)));
  svg.append(el('text',{x:cx,y:158,'text-anchor':'middle','font-size':11.5,fill:'#868e96'},'어깨 '+sw));
  const r=fh/sw,X=v=>300+(v-.4)/1.4*200;svg.append(el('rect',{x:300,y:60,width:200,height:16,fill:'#f1f3f5',rx:8}));svg.append(el('rect',{x:X(.8),y:60,width:X(1.3)-X(.8),height:16,fill:'#b2f2bb',rx:4}));
  svg.append(el('text',{x:X(.8),y:96,'font-size':11,fill:'#2b8a3e','text-anchor':'middle'},'0.80'));svg.append(el('text',{x:X(1.3),y:96,'font-size':11,fill:'#2b8a3e','text-anchor':'middle'},'1.30'));
  const ok=r>=.8&&r<=1.3;svg.append(el('circle',{cx:Math.max(300,Math.min(500,X(r))),cy:68,r:8,fill:ok?'#2b8a3e':'#e03131'}));
  out.innerHTML='얼굴 높이 ÷ 어깨너비 = '+fh.toFixed(0)+' ÷ '+sw+' = '+r.toFixed(2)+'<br>판정: <b style="color:'+(ok?'#2b8a3e':'#e03131')+'">'+(ok?'통과':'불통과')+'</b>'}
 inp.oninput=draw;draw();autoplay(box,inp,50,180)})();
// 배경
(function(){const box=$('#w-bg'),svg=box.querySelector('svg'),inp=box.querySelector('input'),out=box.querySelector('.out');
 function frame(x,col,lab,detail){const g=el('g',{});g.append(el('rect',{x:x,y:20,width:200,height:150,fill:col}));
  for(let i=0;i<detail;i++)g.append(el('rect',{x:x+10+(i*37)%180,y:28+(i*53)%130,width:14,height:8,fill:'#fff',opacity:.5}));
  g.append(el('rect',{x:x+16,y:36,width:168,height:118,fill:'#fff'}));g.append(el('ellipse',{cx:x+100,cy:95,rx:26,ry:44,fill:'#dee2e6'}));
  g.append(el('text',{x:x+100,y:192,'text-anchor':'middle','font-size':12,'font-weight':700},lab));svg.append(g)}
 function draw(){clr(svg);const p=inp.value/100;const h=200+p*120;frame(30,'hsl(200,60%,70%)','GPT 배경',8);frame(290,'hsl('+h+',60%,'+(70+p*12)+'%)','로컬 배경',Math.round(8-p*8));
  const de=p*36,dt=p*8,s1=Math.max(0,100-de/30*100),s2=Math.max(0,100-dt/20*100);
  out.innerHTML='가장자리 색 차이 ΔE00 ≈ '+de.toFixed(0)+' → '+s1.toFixed(0)+'점<br>무늬 정도 차이 ≈ '+dt.toFixed(1)+' → '+s2.toFixed(0)+'점<br>배경 점수 = <b>'+((s1+s2)/2).toFixed(0)+'점</b>'}
 inp.oninput=draw;draw();autoplay(box,inp,0,100)})();
"""

scale_js = {i: [SCALE[i][0], SCALE[i][1], 0, 0, M["loc"][i][0], M["st"][i][0]] for i, _ in IT}
JS = JS.replace("__SCALE__", json.dumps(scale_js)).replace("__ITN__", json.dumps(dict(IT), ensure_ascii=False))
open(os.path.join(ROOT, "analysis.html"), "w", encoding="utf-8").write(HEAD + BODY + "<script>" + JS + "</script></body></html>")
print("analysis.html", f"로컬 {ov_loc:.1f} 로컬+화풍 {ov_st:.1f} 가장 낮은 항목", low_loc[1], low_st[1], "정면 눈높이", eye, n_sl)
