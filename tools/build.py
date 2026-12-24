# -*- coding: utf-8 -*-
"""GPT 이미지 갤러리 빌드: index.html + src/src_NNN.html
    python3 tools/build.py
그림은 img/full/src_NNN_<캐릭터>.webp, img/style/GNN_<캐릭터>.webp 이름으로 두면 자동으로 보이고,
아직 없는 그림은 '그림 준비 중' 자리로 보인다(cards/*.json 이 있으면 화풍 카드도 채운다)."""
import html, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis as A

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, "data/gallery.json"), encoding="utf-8"))
PF_PATH = os.path.join(ROOT, "data/pose_full.json")
PF = json.load(open(PF_PATH, encoding="utf-8")) if os.path.exists(PF_PATH) else {}
PL_PATH = os.path.join(ROOT, "data/pose_local.json")
PL = json.load(open(PL_PATH, encoding="utf-8")) if os.path.exists(PL_PATH) else {}
LOC_PATH = os.path.join(ROOT, "data/local.json")
LOC = json.load(open(LOC_PATH, encoding="utf-8")) if os.path.exists(LOC_PATH) else {}
PS_PATH = os.path.join(ROOT, "data/pose_style_local.json")
PS = json.load(open(PS_PATH, encoding="utf-8")) if os.path.exists(PS_PATH) else {}
PR_PATH = os.path.join(ROOT, "data/pose_ratio.json")
PR = json.load(open(PR_PATH, encoding="utf-8")) if os.path.exists(PR_PATH) else {}
RAT = json.load(open(os.path.join(ROOT, "data/ratio.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "data/ratio.json")) else {}
RAT_BY = {g: (k, d) for k, d in RAT.items() for g in d["gallery_keys"]}
SL_PATH = os.path.join(ROOT, "data/style_local.json")
SL = json.load(open(SL_PATH, encoding="utf-8")) if os.path.exists(SL_PATH) else {}
# 변화 카드(GPT가 GPT · 로컬 · 로컬 + 화풍 세 그림을 보고 적은 사실)와 점수 — 구조 분해 페이지에 캐릭터별로 붙인다
import glob as _glob
CHG = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8")) for f in _glob.glob(os.path.join(ROOT, "data/change/src_*.json"))}
SCO = json.load(open(os.path.join(ROOT, "data/scores.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "data/scores.json")) else {}
KV = {"front": "정면", "three-quarter": "비스듬히", "side": "옆", "back": "뒤", "over-shoulder": "어깨 너머",
      "eye": "눈높이", "low": "낮은 앵글", "high": "높은 앵글", "same": "같음", "small": "조금 다름", "large": "크게 다름",
      "closer": "더 가까이", "wider": "더 넓게", "longer": "길어짐", "shorter": "짧아짐", "more covered": "더 가림",
      "less covered": "덜 가림", "reduced": "줄어듦", "increased": "늘어남", "similar": "비슷함", "different": "다름", "missing": "사라짐"}
def _kv(v):
    v = str(v); return KV.get(v.split(" (")[0], v)
def chg_block(sid, c):
    key = f"src_{sid}_{c}"; d = CHG.get(key)
    if not d:
        return ""
    ref = d["ref"]
    def cell(s, f, flag=None):
        v = d[s].get(f); t = _kv(v); bad = flag and flag(v)
        return f'<td{" class=\"chg-on\"" if bad else ""}>{E(t)}</td>'
    rows = [("몸 방향", "view", lambda v: v != ref["view"]), ("카메라 높이", "height", lambda v: str(v).split(" (")[0] != str(ref["height"]).split(" (")[0]),
            ("자세", "pose", lambda v: v == "large"), ("화면에 담긴 범위", "framing", lambda v: v != "same"),
            ("옷 길이", "outfit_length", lambda v: v == "longer"), ("다리가 보이는 정도", "legs", lambda v: v == "more covered"),
            ("체형 강조", "body_emphasis", lambda v: v == "reduced"), ("배경", "background", lambda v: v in ("missing", "different"))]
    tr = "".join(f'<tr><th>{lab}</th>{cell("loc", f, fl)}{cell("st", f, fl)}</tr>' for lab, f, fl in rows)
    notes = "".join(f'<tr><th>GPT 메모 · {lab}</th><td colspan="2" class="small">{E(d["loc"].get(f, ""))}<br><span style="color:#6741d9">{E(d["st"].get(f, ""))}</span></td></tr>' for lab, f in (("자세", "pose_note"), ("의상", "outfit_note"), ("기타", "note")))
    sc = SCO.get(key, {})
    def sco(s):
        n = sc.get(s, {}).get("n", {})
        return " · ".join(f'{lab} {n[i]:.0f}' for i, lab in (("color", "색감"), ("comp", "구도"), ("cam", "카메라"), ("pose", "포즈"), ("bg", "배경")) if i in n)
    return f'''<details class="chg"><summary>변화 카드 — GPT 제작본(기준: {_kv(ref["view"])} · {_kv(ref["height"])})과 견주어 달라진 점</summary>
<table class="ht"><tr><th></th><th style="color:#2b6cb0">로컬</th><th style="color:#6741d9">로컬 + 화풍</th></tr>{tr}{notes}
<tr><th>눈금 점수</th><td class="small">{sco("loc")}</td><td class="small">{sco("st")}</td></tr></table>
<p class="small mute">GPT(gpt-5.5)가 세 그림을 나란히 보고 정해진 선택지로 적은 사실입니다(적합한지는 판단하지 않음). 빨간 바탕은 기준과 달라진 곳. 눈금 점수는 0 = 다른 번호의 GPT 제작본끼리, 100 = 같은 번호의 GPT 제작본끼리(캐릭터만 다름). 자세한 풀이는 <a href="../analysis.html#rating">분석 페이지 6장</a>.</p></details>'''

POSE = json.load(open(os.path.join(ROOT, "data/pose.json"), encoding="utf-8"))
E = html.escape
CH = [("haru", "하루"), ("sia", "시아"), ("moa", "모아"), ("teacher", "작화선생")]
AUTHOR = '글 · 안상선 ((주)M-Robo 대표) · <a href="https://adminmrobo.github.io/who_am_i/who_am_i.html">저자 소개</a>'
SRC_SITE = "https://adminmrobo.github.io/fruitfly-lab-expressions-for-image-prompt/prompts/"


def card(sid):
    p = os.path.join(ROOT, "data/cards", f"src_{sid}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


BONES = [(5,7),(7,9),(6,8),(8,10),(5,6),(5,11),(6,12),(11,12),(11,13),(13,15),(12,14),(14,16),(0,1),(0,2),(1,3),(2,4)]


def bone_svg(key, src=None):
    d = (src if src is not None else PF).get(key)
    if not d or not d["people"]:
        return ""
    W, H = d["w"], d["h"]; r = max(W, H) / 120
    o = [f'<svg class="bone" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">']
    for k in d["people"]:
        for a, b in BONES:
            if k[a][2] > .3 and k[b][2] > .3:
                o.append(f'<line x1="{k[a][0]}" y1="{k[a][1]}" x2="{k[b][0]}" y2="{k[b][1]}" stroke="#e64980" stroke-width="{r*.55:.1f}" stroke-linecap="round"/>')
        for x, y, c in k:
            if c > .3:
                o.append(f'<circle cx="{x}" cy="{y}" r="{r*.75:.1f}" fill="#22b8cf" stroke="#fff" stroke-width="{r*.25:.1f}"/>')
    return "".join(o) + "</svg>"


def fig(src, bones, who, lab, cls, meta):
    if src.startswith("../") and not os.path.exists(os.path.join(ROOT, src[3:])):
        return (f'<figure class="rfig none"><div class="rimg"><span class="who">{E(who)}</span><span class="wait">그림 없음</span></div>'
                f'<figcaption><span class="lb {cls}">{E(lab)}</span> {meta}</figcaption></figure>')
    return (f'<figure class="rfig"><div class="rimg"><img loading="lazy" src="{src}" alt="{E(who)} · {E(lab)}" onerror="this.closest(\'.rfig\').classList.add(\'none\')">{bones}'
            f'<span class="who">{E(who)}</span><span class="wait">그림 없음</span></div>'
            f'<figcaption><span class="lb {cls}">{E(lab)}</span> {meta}</figcaption></figure>')


def rt_meta(sid, c):
    return '<b style="color:#c92a2a">막대 인형을 서버 것보다 정보가 적은 것으로 바꿔 그린 실험이라 철회 — 1월에 다시 함</b> · ' + _rt_meta(sid, c)


def _rt_meta(sid, c):
    k, d = RAT_BY.get(f"src_{sid}_{c}", (None, None))
    if not d:
        return "비율 보정 기록 없음"
    if d.get("defect"):
        return f'<b style="color:#c92a2a">결함({E(d["defect"])}) — 다시 그리는 중</b>'
    t = d["tries"]; fin = next(x for x in t if x["chosen"])
    hs = d.get("yolo_head_sh")
    if d.get("redo_of_defect"):  # 결함으로 다시 그린 자리
        return (f'rx{E(k[2:])} · 처음 결함({E(d["redo_of_defect"])})을 고쳐 다시 그림 · 시도 {len(t)}번'
                + (f' · 머리/어깨 {hs:.2f}' if hs else '') + f' · 시드 {fin["seed"]}')
    return (f'{E(k)} · 시도 {len(t)}번' + (f' · 머리/어깨 {hs:.2f}' if hs else '') + f' · 시드 {fin["seed"]}'
            + (' (보정 전과 같음)' if fin["try"] == 1 else ' (다시 그림 · 시드 다름)'))


def loc_meta(sid, c):
    d = LOC.get(f"src_{sid}_{c}")
    if not d:
        return '<span class="mute">로컬 생성 실패(시간 초과) — 그림 없음</span>'
    t = f'{E(d["key"])} · 시드 {E(d["seed"])}' + (f' · {E(d["sec"])}초' if d["sec"] != '-' else '')
    if d["pair"]:
        t += " · 두 명을 한 장에 함께 그림"
    if not any("refs/pose/" in r for r in d["refs"]):
        t += " · 포즈 가이드 없이 그림"
    return t


def loc_prompt(sid, c):
    d = LOC.get(f"src_{sid}_{c}")
    if not d:
        return '<p class="mute">로컬 생성에 실패해 프롬프트 결과가 없습니다.</p>'
    refs = " · ".join(E(r) for r in d["refs"])
    LT = [(("One ", "Exactly "), "인물", "t1"), (("Local rules",), "참고 그림·포즈 가이드", "t5"), (("Camera",), "카메라·빛", "t2"),
          (("Pose",), "포즈", "t2"), (("Outfit",), "의상", "t4"), (("Hair",), "헤어", "t4"), (("Expression",), "감정", "t6"),
          (("Style",), "화풍·배경", "t7")]
    def tag(l):
        for pre, n, cl in LT:
            if l.startswith(pre) or (pre == ("Hair",) and "'s hair:" in l[:40]):
                return n, cl
        return "기타", "t0"
    lines = "".join(f'<div class="pb"><span class="tg {tag(l)[1]}">{tag(l)[0]}</span><code>{E(l)}</code></div>' for l in d["prompt"].split("\n") if l.strip())
    note = ('<p class="small mute">수위 장치: 수위 기준선·옷 바꾸기·치마·구도·글자 금지·작화선생 나이 문구는 모두 끔(OFF). '
            '첫 줄의 "Adult body proportions only, about 7 heads tall" 문장은 수위 장치가 아니라, 로컬 결과에서 캐릭터 신체 비율이 맞지 않아 넣은 비율 보정 문장입니다(make_jobs.py 프리셋 one).</p>') + f'<p class="small mute">로컬 작업 번호 src_{d["local_id"]}' + (f' (같은 샘플의 중복 번호 {", ".join("src_"+x for x in d["dupes"])}는 생략)' if d["dupes"] else "") + "</p>"
    return f'<p class="refs">참고 그림: {refs}</p>{lines}{note}<button class="cp" data-l="{c}">프롬프트 복사</button>'


def st_meta(sid, c):
    d = SL.get(f"src_{sid}_{c}")
    if not d:
        return '<span class="mute">그림 없음</span>'
    if d.get("removed"):
        return '<span class="mute">하자가 있어 지움 — 다시 만드는 중</span>'
    t = f'{E(d["key"])} · 시드 {d["seed"]}' + (' (다시 만든 그림 · 시드 다름)' if d.get("redo") else ' (로컬과 같음)') + (f' · {E(d["sec"])}초' if d.get("sec") else '') + f' · 화풍 {E(d["group"])}'
    if d["pair"]:
        t += " · 두 명을 한 장에 함께 그림"
    return t


def st_prompt(sid, c):
    d = SL.get(f"src_{sid}_{c}")
    if not d:
        return '<p class="mute">그림이 없습니다.</p>'
    refs = " · ".join(E(r) for r in d["refs"])
    LT = [(("One ", "Exactly "), "인물", "t1"), (("Local rules",), "참고 그림·화풍 이미지·포즈", "t5"), (("Camera",), "카메라·빛", "t2"),
          (("Pose",), "포즈", "t2"), (("Outfit",), "의상", "t4"), (("Hair",), "헤어", "t4"), (("Expression",), "감정", "t6"), (("Style",), "화풍 카드·배경", "t7")]
    def tag(l):
        for pre, n, cl in LT:
            if l.startswith(pre) or (pre == ("Hair",) and "'s hair:" in l[:40]):
                return n, cl
        return "기타", "t0"
    lines = "".join(f'<div class="pb"><span class="tg {tag(l)[1]}">{tag(l)[0]}</span><code>{E(l)}</code></div>' for l in d["prompt"].split("\n") if l.strip())
    redo = f'<p class="pnote">다시 만든 그림: {E(d["redo"])}</p>' if d.get("redo") else ""
    note = redo + ('<p class="small mute">로컬 프롬프트와 달라진 곳: ① 참고 그림에 GPT 화풍 이미지(refs/style) 추가 ② 화풍 줄을 GPT 화풍 카드 문장으로 교체 '
            '③ 라이브러리 그림에서는 비율만 가져오게 함. 시드·나머지 줄은 로컬과 같습니다(수위 프리셋 one).</p>')
    return f'<p class="refs">참고 그림: {refs}</p>{lines}{note}<button class="cp" data-s="{c}">프롬프트 복사</button>'


def scard(sid):
    p = os.path.join(ROOT, "data/scene", f"src_{sid}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


AGE = {"t": "10대풍 차림 — 성인 20대로", "y": "20대 캐주얼", "a": "30대 이상 정장·오피스"}
SW = '<p class="mute">GPT 장면 카드가 오면 채웁니다.</p>'


def nine(sid):
    pd = POSE[sid]; W, H = pd["w"], pd["h"]; ppl = pd["people"]; sc = scard(sid)
    v = lambda k: E(str(sc.get(k, ""))) if sc else ""
    line = lambda t, k: f'<p><small>{t}:</small> {v(k)}</p>' if sc else ""
    if ppl:
        st, _ = A.stick_svg(ppl, W, H)
        note = ("포즈 모델이 사람을 찾지 못해 사람이 눈으로 위치를 짚어 보완한 관절점입니다(수동 추정, 검출 모델 결과 아님)." if pd.get("manual")
                else f"CPU 포즈 모델(YOLO11-pose)로 뽑은 관절점 17개(사람 {len(ppl)}명). 애니 그림에서는 근사값입니다.")
    else:
        st, note = '<p class="mute">사람을 찾지 못해 막대 인형이 없습니다.</p>', ""
    c = A.comp(ppl, W, H) if ppl else None
    compp = (f"얼굴이 가로 <b>{c['col']}</b>, 세로 <b>{c['row']}</b> 3분의 1 구역에 있습니다. 인물이 화면 높이의 <b>{c['hcov']:.0f}%</b>, 너비의 <b>{c['wcov']:.0f}%</b>를 차지하고, 얼굴은 위에서 {c['head']:.0f}% 지점입니다."
             if c else "관절점이 없어 구도를 계산하지 못했습니다.")
    rat = '<p class="mute">관절점이 없어 비율을 계산하지 못했습니다.</p>'
    if ppl:
        k = ppl[0]; ok = lambda i: k[i][2] > 0.3; d = lambda a, b: math.dist(k[a][:2], k[b][:2])
        vals = []
        if ok(5) and ok(6): vals.append(("어깨너비", d(5, 6)))
        if ok(11) and ok(12): vals.append(("엉덩이 너비", d(11, 12)))
        if ok(5) and ok(6) and ok(11) and ok(12):
            vals.append(("어깨→엉덩이", math.dist(((k[5][0]+k[6][0])/2, (k[5][1]+k[6][1])/2), ((k[11][0]+k[12][0])/2, (k[11][1]+k[12][1])/2))))
        legs = [d(11, 13)+d(13, 15) for _ in [0] if ok(11) and ok(13) and ok(15)] + [d(12, 14)+d(14, 16) for _ in [0] if ok(12) and ok(14) and ok(16)]
        if legs: vals.append(("다리(엉덩이→발목)", max(legs)))
        if vals:
            mx = max(x for _, x in vals); tv = dict(vals); notes = []
            rat = '<div class="rows">' + "".join(A.bar(n, round(x), mx, "px") for n, x in vals) + "</div>"
            if "어깨너비" in tv and tv.get("엉덩이 너비"): notes.append(f"어깨너비 ÷ 엉덩이 너비 = <b>{tv['어깨너비']/tv['엉덩이 너비']:.2f}</b>")
            if "다리(엉덩이→발목)" in tv and tv.get("어깨→엉덩이"): notes.append(f"다리 ÷ 상체 = <b>{tv['다리(엉덩이→발목)']/tv['어깨→엉덩이']:.2f}</b>")
            rat += "<p>" + (" · ".join(notes) or "잘린 샷이라 다리 길이를 잴 수 없습니다.") + "</p>"
    sk = pd["skin"]
    skh = '<div class="rows">' + A.bar("색만으로 잰 값", sk["colour"], 100, "%", "#adb5bd")
    if sk["inside"] is not None:
        pp = " · ".join(f"{n} {x:.1f}" for n, x in sk["parts"].items() if x >= 0.05)
        skh += A.bar("관절점 영역 안", sk["inside"], 100, "%") + f'</div><p>색만으로 재면 배경·머리·옷의 비슷한 색까지 잡힙니다. 얼굴·목·팔·손·몸통·다리 영역 안에서만 재면 <b>{sk["inside"]:.1f}%</b>({pp}).</p>'
    else:
        skh += '</div><p>관절점이 없어 영역 안 값은 계산하지 못했습니다.</p>'
    pose_b = st + (line("카드", "pose") + line("손", "hand") if sc else SW) + f'<small>{note}</small>'
    cam_b = (A.cam_svg(sc.get("yaw", 0), sc.get("pitch", 0), sc.get("shot", "full")) + line("빛", "light")) if sc else SW
    bg_b = (line("배경", "bg") + line("소품", "props") + line("빛", "light")) if sc else SW
    hair_b = ((f'<p><b>{v("hair")}</b></p>' if sc else SW) + '<table class="ht"><tr><th>하루</th><td>정수리 번 2개 + 앞머리 가운데 남색 줄</td></tr><tr><th>시아</th><td>흑발, 머리 장식 없음</td></tr><tr><th>모아</th><td>흰 프릴 머리띠 + 왼쪽 귀 흰 리본</td></tr><tr><th>작화선생</th><td>남색 단발, 왼쪽 귀 연필</td></tr></table>')
    out_b = (f'<p>{v("outfit")}</p><p><small>나이 느낌:</small> {E(AGE.get(sc.get("age",""), str(sc.get("age",""))))}</p>') if sc else SW
    try: pct = int(sc.get("pct", 0)) if sc else 0
    except Exception: pct = 0
    emo_b = (f'<p><b>{v("expr")}, 세기 {pct}%</b> — 시선: {v("gaze")}</p><div class="bar"><i style="width:{pct}%;background:#f08c00"></i></div><small>세기 % 기준: 30% 이하 은은함 · 60% 이하 분명함 · 그 이상 강함</small>') if sc else SW
    G_ = "GPT 장면 카드"
    return [(1, "포즈", "관절점 + " + G_, pose_b), (2, "카메라 위치", G_, cam_b), (3, "구도", "관절점에서 계산", A.comp_svg(c, ppl, W, H) + f"<p>{compp}</p>"),
            (4, "주변 배경", G_, bg_b), (5, "헤어스타일", G_, hair_b), (6, "의상과 분위기", G_, out_b),
            (7, "신체 비율", "관절점에서 계산", rat), (8, "피부색 비율", "샘플에서 계산", skh), (9, "감정", G_, emo_b)]


def gcard(gid):
    p = os.path.join(ROOT, "data/cards", f"group_{gid}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def img(path, alt, cls="ph", strip=False):
    lab = ('<div class="vb st">로컬 + 화풍 · Qwen-Image-2.1</div>' if "stl" in cls else '<div class="vb loc">로컬 생성 · Qwen-Image-2.1</div>' if "loc" in cls else '<div class="vb gpt">GPT-6.2 Sol (ChatGPT ImageGen)</div>') if strip else ""
    return (f'<div class="{cls}"><img loading="lazy" src="{path}" alt="{E(alt)}" '
            f'onload="this.parentNode.classList.add(\'got\')" onerror="this.remove()">'
            f'<span class="wait">그림 준비 중</span></div>' + lab)


# ---------- 다이어그램 ----------
def flow(title, sub, steps, color):
    """steps: (제목, 설명, [칩...], 강조여부)"""
    W, y, out = 520, 14, []
    for i, st in enumerate(steps):
        t, d, chips, hi = st[:4]
        sc = st[4] if len(st) > 4 else color
        h = 58 + (30 if chips else 0)
        fill = sc if hi else "#fff"
        tc = "#fff" if hi else "#1d1b20"
        out.append(f'<rect x="10" y="{y}" width="{W-20}" height="{h}" rx="12" fill="{fill}" stroke="{sc}" stroke-width="1.5"/>')
        out.append(f'<text x="28" y="{y+24}" font-size="15" font-weight="700" fill="{tc}">{E(t)}</text>')
        out.append(f'<text x="28" y="{y+45}" font-size="12.5" fill="{tc}" opacity=".85">{E(d)}</text>')
        if chips:
            x = 28
            for c in chips:
                w = 14 + len(c) * 11.5
                out.append(f'<rect x="{x}" y="{y+56}" width="{w}" height="22" rx="11" fill="{"#ffffff33" if hi else "#f4f2ee"}" stroke="{"#fff" if hi else "#e2ded8"}"/>'
                           f'<text x="{x+w/2}" y="{y+71}" font-size="11.5" text-anchor="middle" fill="{tc}">{E(c)}</text>')
                x += w + 6
        y += h
        if i < len(steps) - 1:
            out.append(f'<path d="M{W/2} {y+3} v16" stroke="{color}" stroke-width="2"/><path d="M{W/2-6} {y+13} l6 8 l6 -8" fill="none" stroke="{color}" stroke-width="2"/>')
            y += 24
    return (f'<figure class="dg"><figcaption><b>{E(title)}</b><span>{E(sub)}</span></figcaption>'
            f'<svg viewBox="0 0 {W} {y+14}" role="img" aria-label="{E(title)}" font-family="IBM Plex Sans KR, system-ui, sans-serif">{"".join(out)}</svg></figure>')


# 낱말: 연구에 쓴 수집 그림 82장의 이름은 여기 한 곳에서만 정한다(2026-12-24 회원님 결정).
SAMPLE = "실사풍 작화 샘플"

# 구조도 2판(2026-12-24 확인): 샘플 82장 → A-2 로컬 / 11개 카테고리 → B-2 GPT 제작본 → A-5 로컬 + 화풍 → 자리마다 1:1 비교
def overview_svg():
    F = 'font-family="IBM Plex Sans KR, system-ui, sans-serif"'
    def box(n, x, y, w, t, d, col, fill="#fff", tc="#1d1b20"):
        return (f'<g class="nd" data-n="{n}" data-x="{x}" data-y="{y}" data-w="{w}"><rect x="{x}" y="{y}" width="{w}" height="58" rx="12" fill="{fill}" stroke="{col}" stroke-width="1.5"/>'
                f'<text x="{x+w/2}" y="{y+24}" font-size="15" font-weight="700" text-anchor="middle" fill="{tc}">{E(t)}</text>'
                f'<text x="{x+w/2}" y="{y+44}" font-size="12.5" text-anchor="middle" fill="{tc}" opacity=".85">{E(d)}</text></g>')
    def ar(d, fr, to, col="#8a8580"):
        return f'<path class="ed" data-e="{fr}-{to}" d="{d}" fill="none" stroke="{col}" stroke-width="2" marker-end="url(#ah)"/>'
    o = ['<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M1 1L9 5L1 9" fill="none" stroke="context-stroke" stroke-width="1.8"/></marker>'
         '<clipPath id="avc"><circle cx="22" cy="22" r="21"/></clipPath></defs>']
    o.append(box("sample", 250, 10, 320, f"{SAMPLE} 82장", "AI 크리에이터가 공개용으로 올린 그림을 직접 수집", "#8a8580"))
    o.append(box("cat", 470, 118, 300, "11개 카테고리", "색 · 화풍 판단 → 배경 · 소품 기준 검증됨", "#e8590c"))
    o.append(ar("M360 68 L190 214", "sample", "loc")); o.append(ar("M470 68 L590 114", "sample", "cat"))
    o.append(ar("M620 176 L620 214", "cat", "gpt", "#e8590c"))
    o.append(box("loc", 40, 218, 300, "A-2 · 로컬", "자체 이미지 구조 라이브러리 → Qwen", "#2b6cb0", "#2b6cb0", "#fff"))
    o.append(box("gpt", 470, 218, 300, "B-2 · GPT 제작본 328장", "본 연구의 기준", "#e8590c", "#e8590c", "#fff"))
    o.append(ar("M190 276 L190 352 L268 352", "loc", "st", "#2b6cb0")); o.append(ar("M620 276 L620 352 L552 352", "gpt", "st", "#e8590c"))
    o.append(box("st", 270, 324, 280, "A-5 · 로컬 + 화풍", "A-2 + 화풍 이미지 + 화풍 카드", "#6741d9", "#6741d9", "#fff"))
    o.append(ar("M410 382 L410 420", "st", "cmp"))
    o.append(ar("M40 247 L18 247 L18 452 L188 452", "loc", "cmp", "#2b6cb0")); o.append(ar("M770 247 L792 247 L792 452 L632 452", "gpt", "cmp", "#e8590c"))
    o.append(box("cmp", 190, 424, 440, "비교 — 자리마다 1:1", "GPT 제작본 ↔ A-2 로컬 ↔ A-5 로컬 + 화풍", "#1d1b20"))
    o.append('<g id="av" style="opacity:0"><circle cx="22" cy="22" r="23" fill="#fff" stroke="#1d1b20" stroke-width="1.5"/><image id="avimg" href="img/lab/doctor.webp" x="0" y="0" width="44" height="44" clip-path="url(#avc)"/></g>')
    return f'<svg id="ovsvg" viewBox="0 -24 810 516" role="img" aria-label="연구 구조도" {F}>{"".join(o)}</svg>'

TOUR = [
    ("sample", [], "doctor", "박사", f"출발점은 AI 크리에이터들이 공개용으로 올린 그림 82장이야. 우리는 이걸 <b>{SAMPLE}</b>이라고 불러. 구도 · 포즈 · 배경은 이 샘플에서 가져오고, 사람만 우리 연구실 캐릭터로 바꿔."),
    ("cat", ["sample-cat"], "fruitfly", "초파리", "82장을 색과 화풍을 보고 <b>11개 카테고리</b>로 나눴어. 처음엔 작업자 판단이었어. 나중에 기준을 미리 정해 검증해 보니 <b>배경 · 소품</b>은 같은 카테고리끼리 무작위보다 비슷했고, <b>포즈 · 구도</b>는 차이가 없었어."),
    ("gpt", ["cat-gpt"], "haru", "조수 하루", "카테고리마다 GPT로 화풍 그림을 만들고(44장), <b>샘플 + 화풍 그림 + 캐릭터 얼굴</b>을 ChatGPT에 넣어 82장 × 4명 = 328장을 그렸어요. 이게 이 연구의 기준인 <b>GPT 제작본</b>이에요."),
    ("loc", ["sample-loc"], "jupanbot", "주판봇", "로컬은 샘플 그림을 직접 안 받아! 샘플을 글로 옮긴 <b>장면 카드</b>와 포즈만 남긴 <b>막대 인형</b>으로 8줄 프롬프트를 만들고, 책상 위 RTX 5060 Ti에서 Qwen-Image-2.1이 그려. 이게 <b>A-2</b>야."),
    ("st", ["loc-st", "gpt-st"], "fruitfly", "초파리", "A-2에는 화풍이 글로만 들어가. 그래서 <b>A-5</b>는 GPT 제작본을 만들 때 쓴 것과 <b>같은 카테고리 화풍 그림</b> 한 장과 화풍 카드를 더 받아서 그렸어."),
    ("cmp", ["st-cmp", "loc-cmp", "gpt-cmp"], "doctor", "박사", "마지막으로 <b>같은 샘플 · 같은 캐릭터끼리</b> 한 장씩 맞대. GPT 제작본 ↔ A-2 ↔ A-5. 색 · 구도 · 포즈 · 배경을 0~100점으로 재고, 1:1이 아닌 두 명 샘플 12자리는 빼서 316자리로 봐."),
    ("all", ["sample-cat", "cat-gpt", "sample-loc", "loc-st", "gpt-st", "st-cmp", "loc-cmp", "gpt-cmp"], "haru", "조수 하루", "정리하면, 샘플에서 출발해 <b>GPT 제작본(기준)</b>과 <b>로컬 두 가지(A-2 · A-5)</b>를 만들고 같은 자리끼리 비교해요. 바로 아래 3번에서 한 자리를 골라 직접 돌려 볼 수 있어요!"),
]
TOUR_JS = r"""
const S=document.getElementById("ovsvg");if(!S)return;let i=-1,timer=null;
const dots=document.getElementById("tdots");dots.innerHTML=T.map((_,k)=>`<i data-k="${k}"></i>`).join("");
const btn=document.getElementById("tplay");
function stop(lbl){if(timer){clearInterval(timer);timer=null}btn.textContent=lbl}
function show(k){i=(k+T.length)%T.length;const st=T[i];
 S.classList.add("touring");
 S.querySelectorAll(".nd").forEach(g=>g.classList.toggle("on",st.n==="all"||g.dataset.n===st.n));
 S.querySelectorAll(".ed").forEach(p=>p.classList.toggle("flow",st.e.includes(p.dataset.e)));
 const av=document.getElementById("av"),img=document.getElementById("avimg");img.setAttribute("href","img/lab/"+st.c+".webp");
 const g=S.querySelector(`.nd[data-n="${st.n==="all"?"cmp":st.n}"]`);const x=+g.dataset.x + +g.dataset.w-26,y=+g.dataset.y-24;
 av.style.opacity=1;av.setAttribute("transform",`translate(${x},${y})`);av.classList.remove("pop");void av.getBBox();av.classList.add("pop");
 document.getElementById("tface").src="img/lab/"+st.c+".webp";document.getElementById("twho").textContent=st.who;
 const tx=document.getElementById("ttxt");tx.innerHTML=st.t;tx.classList.remove("fadein");void tx.offsetWidth;tx.classList.add("fadein");
 dots.querySelectorAll("i").forEach((d,k)=>d.classList.toggle("on",k===i))}
function play(){if(timer){stop("▶ 이어 듣기");return}if(i<0||i===T.length-1)i=-1;show(i+1);btn.textContent="⏸ 멈춤";
 timer=setInterval(()=>{if(i>=T.length-1){stop("▶ 다시 듣기");return}show(i+1)},7000)}
btn.onclick=play;
document.getElementById("tnext").onclick=()=>{stop("▶ 이어 듣기");show(i+1)};
document.getElementById("tprev").onclick=()=>{stop("▶ 이어 듣기");show(i<=0?0:i-1)};
dots.onclick=e=>{const d=e.target.closest("i");if(d){stop("▶ 이어 듣기");show(+d.dataset.k)}};
S.querySelectorAll(".nd").forEach(g=>{g.style.cursor="pointer";g.onclick=()=>{const k=T.findIndex(t=>t.n===g.dataset.n);if(k>=0){stop("▶ 이어 듣기");show(k)}}});
const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting&&i<0){play();io.disconnect()}})},{threshold:.5});io.observe(S);
"""
def tour_html():
    js = json.dumps([dict(n=n, e=e, c=c, who=w, t=t) for n, e, c, w, t in TOUR], ensure_ascii=False)
    return ('<div class="tour"><div class="tbub"><img id="tface" src="img/lab/doctor.webp" alt=""><div><b id="twho">박사</b><p id="ttxt">▶ 설명 듣기를 누르면 연구실 식구들이 구조도를 한 단계씩 설명합니다. 상자를 눌러도 됩니다.</p></div></div>'
            '<div class="tctl"><button id="tprev">◀ 이전</button><button id="tplay" class="on">▶ 설명 듣기</button><button id="tnext">다음 ▶</button><span id="tdots"></span></div></div>'
            '<script>(function(){const T=' + js + ';' + TOUR_JS + '})();</script>')

DG_B = flow("B-2 · GPT 제작본 만들기", "샘플의 구도·포즈·배경은 살리고 인물만 연구실 캐릭터로", [
    (f"{SAMPLE} 82장", "페이스북 AI 크리에이터 3곳이 공개용으로 올린 그림을 직접 수집 · 갤러리에는 싣지 않음", [], False),
    ("11개 카테고리", "색 · 화풍을 보고 작업자가 나눔 — 미리 정한 기준 검증에서 배경 · 소품만 지지됨", ["G01~G11"], False),
    ("GPT 화풍 이미지", "카테고리마다 대표 샘플 2장을 화풍 참고로, 캐릭터 4명", ["44장"], True),
    ("GPT 제작본 · GPT-6.2 Sol (ChatGPT ImageGen)", "참고 1 샘플 + 2 같은 카테고리 화풍 이미지 + 3 얼굴 그림(두 명 샘플은 + 4 짝 얼굴)", ["82 × 4명 = 328장", "본 연구의 기준"], True, "#e8590c")], "#e8590c")
DG_A = flow("A-2 · 로컬로 다시 그리기", "같은 샘플에서 출발 · 카테고리는 쓰지 않음", [
    ("① 서버 분석", "막대 인형(서버 검출기) + GPT 장면 카드(샷·각도·포즈·의상·헤어·표정·배경)", ["막대 인형 320자리"], False),
    ("② 자체 이미지 구조 라이브러리", "ahnboat.xyz 연구실 콘텐츠의 참고 그림", ["얼굴 그림", "전신 6가지(실사·셀 × 상반신·반신·전신)", "막대 인형"], True),
    ("③ 구조화된 프롬프트 8줄", "인물 · 참고 그림 규칙 · 카메라 · 포즈 · 의상 · 헤어 · 표정 · 화풍/배경", ["정면 눈높이 기본값 324/328", "옷 길이 없음 280/328"], False),
    ("④ Qwen-Image-2.1 · RTX 5060 Ti", "로컬 322작업 · 두 명 샘플은 짝마다 1장", ["322작업 · 328자리"], True, "#2b6cb0")], "#2b6cb0")
DG_C = flow("A-5 · 로컬 + 화풍", "A-2와 같은 프롬프트 · 참고 그림 · 시드에 화풍 정보만 더함", [
    ("+ GPT 화풍 이미지", "GPT 제작본을 만들 때 쓴 것과 같은 카테고리 화풍 이미지", ["참고 그림 1장 추가"], False),
    ("+ 카테고리 화풍 카드", "GPT가 카테고리의 샘플을 읽고 선·명암·빛·질감·눈·배경과 대표색·채도·밝기·대비로 정의", ["화풍 줄"], False),
    ("Qwen-Image-2.1", "결함으로 다시 그린 13작업은 새 시드", ["322작업 · 328자리"], True, "#6741d9")], "#6741d9")

CSS = open(os.path.join(ROOT, "tools/site.css"), encoding="utf-8").read()
HEAD = ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>{t}</title><meta name="description" content="{d}">'
        '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">'
        '<style>' + CSS + '</style></head><body>')


def page_head(t,d):
    return HEAD.replace('{t}',E(t)).replace('{d}',E(d))


def avg_palette(gid):
    out = []
    for s in D["groups"][gid]["reps"]:
        out += D["src"][s]["palette"][:3]
    return out[:6]


# ---------- 목록 ----------
def silh_strip():
    """맨 위 실루엣 카드: 샘플 82장의 포즈 · 인물 수 · 대표색만 보여 주는 시각용 카드(샘플 그림 자체는 싣지 않음)"""
    rows = []
    for g, v in D["groups"].items():
        cards = "".join(f'<a href="src/src_{s}.html" title="src_{s} 구조 분해 보기"><img src="img/silh/src_{s}.webp" alt="src_{s} 실루엣 카드" loading="lazy"><span>{s}</span></a>' for s in sorted(v["members"]))
        rows.append(f'<div class="sr"><a class="sg" href="#{g}"><span class="pid">{g}</span>{E(v["name"])}<small>{len(v["members"])}장</small></a><div class="sc">{cards}</div></div>')
    return f'''<section class="silh"><h2 class="sh">{SAMPLE} 82장 — 실루엣 카드로 한눈에</h2>
<p class="small mute">샘플 그림은 싣지 않고, 서버의 원래 막대 인형(로컬이 받은 포즈 가이드)을 굵게 칠한 실루엣에 X1 · X2 · X3가 대신 서서 포즈와 인물 수를 보여 줍니다. 바탕 띠는 샘플의 대표색 다섯 가지를 차지한 비율만큼 칠했습니다. 카테고리 이름을 누르면 그 카테고리로, 카드를 누르면 그 번호의 구조 분해로 갑니다. 보여 주기 위한 카드이며 점수 계산에는 쓰지 않습니다.</p>
{"".join(rows)}</section>'''

LAB = {"doctor": "박사", "haru": "조수 하루", "fruitfly": "초파리", "jupanbot": "주판봇"}
def lab_intro():
    """1. 연구실 버전 쉬운 설명"""
    talk = [
        ("haru", "박사님, 이 갤러리는 무엇을 하는 곳이에요?"),
        ("doctor", f"AI 크리에이터들이 공개용으로 올린 그림 82장(<b>{SAMPLE}</b>)을 보고, 구도 · 포즈 · 배경은 그대로 두고 사람만 우리 연구실 캐릭터 네 명(하루 · 시아 · 모아 · 작화선생)으로 바꿔 그려 본 기록이야."),
        ("haru", "누가 그렸어요?"),
        ("doctor", "두 곳에서 그렸어. 하나는 ChatGPT야. 이렇게 그린 328장을 <b>GPT 제작본</b>이라 부르고, 이 연구의 기준으로 삼았어. 다른 하나는 내 책상 위 컴퓨터(<b>로컬</b>, RTX 5060 Ti + Qwen-Image-2.1)야."),
        ("jupanbot", "그럼 로컬 그림이 GPT 제작본이랑 얼마나 똑같은지 점수만 매기면 끝이죠!"),
        ("fruitfly", "잠깐. 로컬은 샘플 그림을 직접 보지 못해. 샘플을 글로 옮긴 <b>장면 카드</b>와 포즈만 남긴 <b>막대 인형</b>만 받아. 옮기는 동안 빠진 정보가 있는지부터 봐야 해."),
        ("doctor", "맞아. 그래서 로컬은 두 번 그렸어. <b>A-2</b>는 장면 카드와 막대 인형만 받고, <b>A-5</b>는 같은 카테고리의 화풍 그림을 한 장 더 받아서 그렸지."),
        ("haru", "비교는 어떻게 해요?"),
        ("doctor", "같은 샘플 · 같은 캐릭터끼리 한 장씩(1:1) 맞대고 색 · 구도 · 포즈 · 배경을 0~100 점수로 쟀어. <b>0점</b>은 '다른 샘플을 그린 GPT 제작본만큼' 비슷하다, <b>100점</b>은 '같은 샘플을 그린 GPT 제작본만큼' 비슷하다는 뜻이야."),
        ("fruitfly", "아래 순서대로 보면 돼요. 2 구조도 → 3 직접 돌려 보는 과정 → 4 실제로 나온 그림 → 5 분석 결과."),
    ]
    rows = "".join(f'<div class="say s-{c}"><img src="img/lab/{c}.webp" alt="{LAB[c]}"><div><b>{LAB[c]}</b><p>{t}</p></div></div>' for c, t in talk)
    return f'<section class="lab"><h2 class="sh"><span class="no">1</span>연구실에서 쉽게 — 이 갤러리가 하는 일</h2><div class="talk">{rows}</div></section>'

EXAMPLES = [("569", "sia", "점수가 높게 나온 자리"), ("566", "sia", "중간쯤인 자리"), ("510", "haru", "카메라 각도가 사라진 자리")]
def examples_html():
    """4. 이 과정으로 나온 그림 예시(실제 결과)"""
    sc = json.load(open(os.path.join(ROOT, "data/scores.json"), encoding="utf-8"))
    K = [("color", "색"), ("comp", "구도"), ("pose", "포즈"), ("bg", "배경")]
    rows = []
    for sid, c, why in EXAMPLES:
        k = f"src_{sid}_{c}"; name = dict(CH)[c]
        def sc_line(m):
            n = (sc.get(k, {}).get(m) or {}).get("n", {})
            return " · ".join(f"{l} {round(n[x])}" for x, l in K if n.get(x) is not None)
        cells = (f'<figure><img src="img/silh/src_{sid}.webp" alt="src_{sid} 실루엣 카드" loading="lazy"><figcaption>샘플(실루엣)</figcaption></figure>'
                 f'<figure><img src="img/thumb/full/src_{sid}_{c}.webp" alt="GPT 제작본" loading="lazy"><figcaption><b class="bg-gpt">GPT 제작본</b> 기준</figcaption></figure>'
                 f'<figure><img src="img/thumb/local/src_{sid}_{c}.webp" alt="로컬 A-2" loading="lazy"><figcaption><b class="bg-loc">A-2 로컬</b><br>{sc_line("loc")}</figcaption></figure>'
                 f'<figure><img src="img/thumb/style_local/src_{sid}_{c}.webp" alt="로컬 + 화풍 A-5" loading="lazy"><figcaption><b class="bg-st">A-5 로컬 + 화풍</b><br>{sc_line("st")}</figcaption></figure>')
        rows.append(f'<div class="ex"><div class="exh"><b>src_{sid} · {name}</b><span>{why}</span><a href="src/src_{sid}.html#{c}">구조 분해 보기 →</a><a href="process.html#{sid}-{c}-loc">과정 돌려 보기 →</a></div><div class="exr">{cells}</div></div>')
    return (f'<section class="exs"><h2 class="sh"><span class="no">4</span>이 과정으로 나온 그림 — 같은 자리 1:1</h2>'
            f'<p class="small mute">세 자리를 골라 샘플(실루엣) · GPT 제작본 · A-2 · A-5를 나란히 놓았습니다. 숫자는 GPT 제작본 대비 점수(0~100)입니다. 고른 기준은 각 줄 제목에 적었고, 나머지 자리는 맨 아래 갤러리에서 모두 볼 수 있습니다.</p>{"".join(rows)}</section>')

def results_html():
    """5. 분석 결과 요약(1:1 316자리) + 카테고리 검증"""
    import statistics as _S
    sc = json.load(open(os.path.join(ROOT, "data/scores.json"), encoding="utf-8"))
    pairs = {"537", "557", "573"}
    ks = [k for k in sc if k.startswith("src_") and k.split("_")[1] not in pairs]
    K = [("color", "색"), ("comp", "구도"), ("pose", "포즈"), ("bg", "배경")]
    def m(meth, x):
        v = [sc[k][meth]["n"][x] for k in ks if isinstance(sc[k].get(meth), dict) and sc[k][meth].get("n", {}).get(x) is not None]
        return _S.mean(v), _S.median(v), len(v)
    tr = "".join(f'<tr><th>{l}</th>' + "".join(f'<td>{m(me, x)[0]:.1f} <span class="mute">(중앙값 {m(me, x)[1]:.1f})</span></td>' for me in ("loc", "st")) + '</tr>' for x, l in K)
    cv = json.load(open(os.path.join(ROOT, "data/category_validation.json"), encoding="utf-8"))
    crit = {"pose": "포즈", "background": "배경", "props": "소품", "composition": "구도"}
    cvr = " · ".join(f'{l} {"지지" if cv["criteria"][k]["supported"] else "지지 안 됨"}(z {cv["criteria"][k]["z"]:.1f})' for k, l in crit.items())
    return f"""<section class="res"><h2 class="sh"><span class="no">5</span>분석 결과 — 지금까지 확인된 것</h2>
<table class="rt"><thead><tr><th>GPT 제작본 대비 점수 (1:1인 {len(ks)}자리 평균)</th><th class="c-loc">A-2 로컬</th><th class="c-st">A-5 로컬 + 화풍</th></tr></thead><tbody>{tr}</tbody></table>
<ul class="small">
<li><b>읽는 법:</b> 0점은 '다른 샘플을 그린 GPT 제작본만큼', 100점은 '같은 샘플을 그린 GPT 제작본만큼' 비슷하다는 뜻입니다. 평균이 20점 안팎이라는 것은 로컬 그림이 같은 샘플보다 다른 샘플 쪽에 훨씬 가깝게 나왔다는 뜻입니다.</li>
<li><b>화풍 이미지를 더 준 A-5</b>는 색 점수가 A-2보다 높았고(평균 {m("st","color")[0]:.1f} vs {m("loc","color")[0]:.1f}), 구도 · 포즈 · 배경은 비슷하거나 조금 낮았습니다.</li>
<li><b>정보가 사라진 곳:</b> 로컬 프롬프트 328개 중 324개가 카메라를 'eye-level'(눈높이)로 적었습니다. 샘플의 각도 정보가 프롬프트로 옮겨지지 않은 것이 포즈 · 구도 점수가 낮은 원인 후보입니다(3번 과정에서 빨간 표시로 볼 수 있음).</li>
<li><b>11개 카테고리 검증</b>(계산 전에 기준을 정해 둔 검증): {cvr}. 카테고리는 배경 · 소품이 비슷한 그림끼리 묶였고, 포즈 · 구도로 나뉜 분류는 아닙니다.</li>
<li>두 명 샘플 3장(12자리)은 1:1이 아니라 위 평균에서 뺐습니다. 분석 페이지 본문은 이 구조로 다시 쓰는 중입니다.</li>
</ul>
<a class="ana" href="analysis.html"><b>실험 전체 분석 →</b><span>항목별 통계 · 차이가 생긴 원인(전달 손실 · 반영 손실) · 실패 유형 · 시간과 비용 · 정정 기록. 본문은 새 구조로 다시 쓰는 중입니다.</span></a></section>"""

def build_index():
    G = D["groups"]
    tabs = '<button class="tab on" data-g="all">전체</button>' + "".join(
        f'<button class="tab" data-g="{g}"><span class="pid">{g}</span>{E(v["name"])}</button>' for g, v in G.items())
    chips = "".join(f'<button class="tab chr on" data-c="{c}"><img src="img/faces/{c}.webp" alt="">{k}</button>' for c, k in CH)
    secs = []
    for g, v in G.items():
        sw = "".join(f'<i style="background:{c}"></i>' for c in avg_palette(g))
        gc = gcard(g)
        style_line = E(gc.get("ko_summary", "")) if gc else '<span class="mute">화풍 카드는 GPT 결과가 오면 채웁니다.</span>'
        head = "".join(f'<div class="ch c-{c}"><img src="img/faces/{c}.webp" alt="">{k}</div>' for c, k in CH)
        srow = "".join(f'<div class="cell c-{c}">{img(f"img/thumb/style/{g}_{c}.webp", f"{v["name"]} 화풍 이미지 · {k}", strip=True)}'
                       f'<div class="cap"><b>{k}</b><span>style_{g}_{c}</span></div></div>' for c, k in CH)
        rows = []
        for s in v["members"]:
            cells = "".join(f'<a class="cell c-{c} lk" href="src/src_{s}.html#{c}" title="src_{s} · {k} 구조 분해 보기"><div class="v-gpt">{img(f"img/thumb/full/src_{s}_{c}.webp", f"src_{s} · {k} · GPT", strip=True)}</div><div class="v-loc">{img(f"img/thumb/local/src_{s}_{c}.webp", f"src_{s} · {k} · 로컬", "ph loc", strip=True)}</div><div class="v-st">{img(f"img/thumb/style_local/src_{s}_{c}.webp", f"src_{s} · {k} · 로컬+화풍", "ph stl", strip=True)}</div>'
                            f'<div class="cap"><b>{k}</b><span class="more">자세히 보기 →</span></div></a>' for c, k in CH)
            rows.append(f'<div class="row"><a class="rl go" href="src/src_{s}.html"><b>src_{s}</b><span class="gobtn">구조 분해 보기 →</span><small>열 가지 분석 · 프롬프트</small></a>{cells}</div>')
        secs.append(f'''<section class="grp" data-g="{g}" id="{g}">
<div class="gh"><h2><span class="pid">{g}</span>{E(v["name"])}</h2><div class="sw">{sw}</div><p>샘플 {len(v["members"])}장 · 대표 샘플 {", ".join("src_"+r for r in v["reps"])} · <span class="mute">GPT가 카테고리를 읽고 적은 설명:</span> {style_line}</p></div>
<div class="row hd"><div class="rl"></div>{head}</div>
<div class="row st"><div class="rl"><b>화풍 이미지</b><span>참고 그림 2번</span></div>{srow}</div>
{"".join(rows)}</section>''')
    total = 44 + 328
    body = f'''<header class="top"><div class="eyebrow">Fruit Fly Lab · Image Generation Comparison Gallery v1.0</div>
<div class="badge"><b class="bg-gpt">GPT 제작본 · GPT-6.2 Sol (ChatGPT ImageGen)</b> 372장 · <b class="bg-loc">로컬 생성 · Qwen-Image-2.1</b> 322장 · <b class="bg-st">로컬 + 화풍 · Qwen-Image-2.1</b> 322장</div>
<h1>초파리 연구실 이미지 생성 비교 갤러리 — GPT · 로컬 · 로컬 + 화풍</h1>
<p class="lede">{SAMPLE} 82장의 구도 · 포즈 · 배경 · 화풍은 살리고, 인물만 연구실이 저작권을 가진 캐릭터 네 명(하루 · 시아 · 모아 · 작화선생)으로 바꿔 그린 기록입니다. <b>GPT</b>로 그린 328장을 이 연구의 <b>GPT 제작본(기준, 논문의 '원본')</b>으로 삼고, 같은 샘플을 <b>로컬(A-2)</b>과 <b>로컬 + 화풍(A-5)</b>으로 다시 그려 자리마다 1:1로 견줍니다. {SAMPLE}은 싣지 않습니다.</p>
<div class="stats"><div><b>82</b>{SAMPLE}</div><div><b>11</b>카테고리</div><div><b>44</b>화풍 이미지(GPT)</div><div><b>328</b>GPT 제작본</div><div><b>322</b>로컬 A-2</div><div><b>322</b>로컬 + 화풍 A-5</div><div><b>1,016</b>그림 모두</div></div>
<p class="by">{AUTHOR}</p></header>
{lab_intro()}
<section class="dgs"><h2 class="sh"><span class="no">2</span>연구 구조 — GPT 제작본 만들기와 1:1 비교</h2>
<div class="dg">{overview_svg()}{tour_html()}</div>
<div class="dgw">{DG_B}{DG_A}{DG_C}</div>
<ul class="small mute">
<li><b>낱말:</b> <b>GPT 제작본</b> = GPT로 그린 328장(이 연구의 기준). <b>{SAMPLE}</b> = GPT 제작본을 만들 때 참고로 넣은 그림 82장(페이스북 AI 크리에이터 3곳이 공개용으로 올린 그림을 직접 수집).</li>
<li><b>11개 카테고리:</b> 처음에는 샘플의 색 특징과 그림을 보고 작업자가 나눴습니다. 미리 정한 기준으로 검증해 보니 <b>배경 · 소품</b>은 같은 카테고리끼리 무작위보다 비슷했고, <b>포즈 · 구도</b>는 차이가 없었습니다(아래 5번). 로컬(A-2)은 카테고리를 쓰지 않았고, GPT 제작본(B-2)과 로컬 + 화풍(A-5)이 같은 카테고리 화풍 이미지를 씁니다.</li>
<li><b>1:1 비교:</b> GPT 제작본 · A-2 · A-5를 같은 자리(번호 · 캐릭터)끼리 견줍니다. 두 명 샘플 3장(537 · 557 · 573)은 GPT 제작본이 자리마다 그 캐릭터를 앞에 두고 그렸지만 로컬은 짝마다 한 장이라, 이 12자리는 1:1이 아닙니다. 주요 통계는 1:1인 316자리로 냅니다.</li>
<li><b>1월에 할 일(노트):</b> ① 두 명 샘플 12자리를 로컬 · 로컬 + 화풍으로 자리마다 다시 그려 1:1을 맞춤 ② 비율 보정을 서버 원래 막대 인형으로 다시 함(지난번 실험은 막대 인형을 바꿔 철회).</li>
</ul></section>
<section class="gpu"><h2 class="sh"><span class="no">3</span>그림 한 장이 만들어지는 과정</h2>
<p class="small mute">위 구조도의 흐름을 실제로 돌려 봅니다. 샘플 · 캐릭터 · 흐름을 고르고 ▶ 실행을 누르면, 위쪽에는 GPU 안에서 일어나는 일(로컬 GPU · ChatGPT 클라우드 GPU)이, 아래쪽에는 자료가 들어간 순서(샘플 → 장면 카드 → 막대 인형 → 프롬프트 → 그리기 → 점수)가 같은 시계로 켜집니다.</p>
<div class="refmore"><b>로컬로 그림을 만드는 과정을 더 자세히 보려면</b><a href="https://adminmrobo.github.io/ai_series_03/">그림 한 장은 GPU 안에서 어떻게 만들어질까? (생성형 AI 시리즈 03)</a> — 잡음 걷기 · VAE · 그래픽 메모리 등 GPU 안의 원리를 처음부터 설명<a href="https://adminmrobo.github.io/drawing_lab_local_qwen21/">내 컴퓨터로 캐릭터 그리기 (드로잉 연구실 · 로컬 그림편)</a> — 설치, 명령 창에서 그리기, Qwen-Image-Edit-2511과 2.1 비교, 로컬의 한계</div>
<iframe id="gpuSim" src="process.html?embed=full#510-haru-loc" title="그림이 만들어지는 과정 시뮬레이터" loading="lazy" style="width:100%;height:1500px;border:1px solid var(--line);border-radius:12px;background:#fff"></iframe>
<script>addEventListener("message",e=>{{if(e.data&&e.data.gpuSimHeight){{document.getElementById("gpuSim").style.height=(e.data.gpuSimHeight+4)+"px"}}}})</script></section>
{examples_html()}
{results_html()}
{silh_strip()}
<nav class="bar"><div class="in"><div class="tabs">{tabs}</div><span class="sep"></span><div class="tabs">{chips}</div><span class="spacer"></span>
<div class="filters vw"><button class="on" data-v="all3">셋 다</button><button data-v="gpt">GPT</button><button data-v="loc">로컬</button><button data-v="st">로컬+화풍</button></div><div class="filters"><button class="on" data-f="all">모두</button><button data-f="got">도착한 그림</button><button data-f="wait">준비 중</button></div></div></nav>
<main><p class="hint">👆 <b>그림이나 번호의 [구조 분해 보기]를 누르면</b> 그 번호의 {SAMPLE}을 열 가지(포즈·카메라·구도·배경·헤어·의상·비율·피부색·감정·화풍)로 나눠 읽은 페이지와, GPT·로컬 결과를 나란히 놓고 실제로 돌린 프롬프트까지 볼 수 있습니다.</p>{"".join(secs)}</main>
<footer><p>원본은 GPT 이미지 생성(라벨 <span class="lb gpt">GPT-6.2 Sol (ChatGPT ImageGen)</span>)으로 그렸습니다. 참고 그림은 1 {SAMPLE} · 2 같은 카테고리의 화풍 이미지 · 3 캐릭터 얼굴 그림이고, 두 명 샘플(src_537 · 557 · 573)은 4 짝 캐릭터 얼굴 그림을 더했습니다. 색 코드 · 채도 · 밝기 · 대비는 샘플 픽셀에서 계산한 값입니다. 로컬 그림은 회원님 서버의 Qwen-Image-2.1로 그렸습니다. 앞선 508장은 <a href="{SRC_SITE}index.html">그림 한 장 구조 분해</a>에 있습니다.</p><p>{AUTHOR}</p></footer>
<script>{JS_INDEX}</script></body></html>'''
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(
        page_head(t="초파리 연구실 이미지 생성 비교 갤러리", d="실사풍 작화 샘플 82장을 연구실 캐릭터로 바꿔 그린 GPT 제작본과 로컬 · 로컬 + 화풍 그림 1,016장을 카테고리별로 견줍니다.") + body)


JS_INDEX = r"""
const $=(s,r=document)=>[...r.querySelectorAll(s)];


let G='all',F='all';const C=new Set(['haru','sia','moa','teacher']);
function apply(){$('.grp').forEach(s=>s.hidden=!(G==='all'||s.dataset.g===G));
 ['haru','sia','moa','teacher'].forEach(c=>$('.c-'+c).forEach(e=>e.hidden=!C.has(c)));
 document.body.dataset.f=F;}
$('.tab[data-g]').forEach(b=>b.onclick=()=>{G=b.dataset.g;$('.tab[data-g]').forEach(x=>x.classList.toggle('on',x===b));apply();});
$('.chr').forEach(b=>b.onclick=()=>{const c=b.dataset.c;if(C.has(c)&&C.size>1)C.delete(c);else C.add(c);b.classList.toggle('on',C.has(c));apply();});
$('.filters button[data-f]').forEach(b=>b.onclick=()=>{F=b.dataset.f;$('.filters button[data-f]').forEach(x=>x.classList.toggle('on',x===b));apply();});
document.body.classList.add('view-all3');
$('.filters button[data-v]').forEach(b=>b.onclick=()=>{['all3','gpt','loc','st'].forEach(v=>document.body.classList.toggle('view-'+v,b.dataset.v===v));$('.filters button[data-v]').forEach(x=>x.classList.toggle('on',x===b));});
"""

# ---------- 구조 분해 페이지 ----------
TAGS = [("Illustration", "형식", "t0"), ("Layout", "구도·포즈·배경(샘플)", "t2"), ("Outfit", "의상", "t4"), ("Character", "인물", "t1"),
        ("Art style", "화풍", "t7"), ("Do not copy", "얼굴 막기", "t5"), ("No text", "글자 막기", "t6")]
CARD_KEYS = [("line_art", "선"), ("shading", "명암"), ("lighting", "빛"), ("texture_rendering", "질감"), ("eyes", "눈"),
             ("background_treatment", "배경 처리"), ("saturation_contrast", "채도와 대비")]
WAIT = '<p class="mute">서버 분석 꾸러미 결과가 오면 채웁니다.</p>'


def blocks(prompt):
    out = []
    for line in prompt.split("\n"):
        tag = next(((k, c) for p, k, c in TAGS if line.startswith(p)), ("기타", "t0"))
        out.append(f'<div class="pb"><span class="tg {tag[1]}">{tag[0]}</span><code>{E(line)}</code></div>')
        if line.startswith("Art style"):
            out.append('<div class="pnote">이 실행에서는 화풍을 글로 쓰지 않고 <b>참고 그림 2번(화풍 이미지)</b>으로 넘겼습니다. 그래서 이 줄은 "2번 그림의 화풍을 따르라"는 지시만 있습니다. 위 10번 카드의 화풍 카드(선·명암·빛…)는 GPT 제작본을 만든 <b>뒤에</b> GPT가 샘플을 읽고 적은 기록이라, 이 프롬프트에는 들어가지 않았습니다.</div>')
    return "".join(out)


def build_src(sid, prev, nxt):
    s = D["src"][sid]; g = s["group"]; gv = D["groups"][g]
    w, h = s["size"]
    two = sid in ("537", "557", "573")
    cd = card(sid)
    sw = "".join(f'<div class="swc"><i style="background:{c}"></i><code>{c}</code><span>{p}%</span></div>' for c, p in zip(s["palette"], s["share"]))
    bars = "".join(f'<div class="bl"><span>{k}</span><div class="bar"><i style="width:{min(100,v):.0f}%"></i></div><span>{v}</span></div>'
                   for k, v in (("채도", s["sat"]), ("밝기", s["bright"]), ("대비", s["contrast"])))
    warm = "따뜻한 쪽" if s["warm"] > 3 else ("차가운 쪽" if s["warm"] < -3 else "중간")
    if cd:
        rows = "".join(f'<tr><th>{k}</th><td>{E(str(cd.get(key,"")))}</td></tr>' for key, k in CARD_KEYS)
        ko = E(cd.get("ko_summary", ""))
    else:
        rows = "".join(f'<tr><th>{k}</th><td class="mute">GPT 화풍 카드가 오면 채웁니다</td></tr>' for _, k in CARD_KEYS)
        ko = "GPT 화풍 카드 도착 전"
    cards = nine(sid)
    cg = "".join(f'<div class="c"><h2><b>{n}</b>{t}<span class="auto">{a}</span></h2>{b}</div>' for n, t, a, b in cards)
    c10 = f'''<div class="c wide"><h2><b>10</b>화풍<span class="auto calc">샘플에서 계산 + GPT 화풍 카드</span></h2>
<p><b>{gv["name"]}</b> 묶음({g}) — {ko}</p>
<div class="c10"><div><h3>색 5개 (면적 순)</h3><div class="sws">{sw}</div>{bars}<p class="small mute">색 온도: {warm} (빨강−파랑 {s["warm"]:+.1f})</p></div>
<div><h3>화풍 카드</h3><p class="small mute">GPT 제작본을 만든 뒤에 GPT가 샘플을 읽고 적은 기록입니다. 아래 GPT 프롬프트에는 이 글 대신 화풍 이미지(참고 그림 2번)가 쓰였습니다.</p><table class="ht">{rows}</table>{f'<details class="sp"><summary>위 항목을 프롬프트용 한 줄로 합친 문장 보기</summary><code>{E(cd["style_prompt"])}</code></details>' if cd else ""}</div></div></div>'''
    tabs, panes = [], []
    for i, (c, k) in enumerate(CH):
        j = D["jobs"][f"full_{sid}_{c}"]
        refs = " · ".join(E(r.replace("out:", "")) for r in j["refs"])
        tabs.append(f'<button class="tab{" on" if i==0 else ""}" data-p="{c}"><img src="../img/faces/{c}.webp" alt="">{k}</button>')
        panes.append(f'''<div class="pane" id="p-{c}"{"" if i==0 else " hidden"}>
<div class="res"><div class="cmp">{fig("../img/full/src_"+sid+"_"+c+".webp", bone_svg(f"src_{sid}_{c}"), k, "GPT 제작본 · GPT-6.2 Sol (ChatGPT ImageGen)", "gpt", f"full_{sid}_{c} · {j['size']}")}{fig("../img/local/src_"+sid+"_"+c+".webp", bone_svg(f"src_{sid}_{c}", PL), k, "로컬 생성 · Qwen-Image-2.1", "loc", loc_meta(sid, c))}{fig("../img/style_local/src_"+sid+"_"+c+".webp", bone_svg(f"src_{sid}_{c}", PS), k, "로컬 + 화풍 · Qwen-Image-2.1", "st", st_meta(sid, c))}{fig("../img/ratio/src_"+sid+"_"+c+".webp", bone_svg(f"src_{sid}_{c}", PR), k, "비율 보정 · 철회한 실험", "rt", rt_meta(sid, c))}</div>
<p class="small"><small>포즈:</small> {E(str((scard(sid) or {}).get("pose", "")))} <button class="bt" type="button">뼈대 끄기</button></p>
{chg_block(sid, c)}
<div class="sty">{img(f"../img/style/{g}_{c}.webp", f"{gv['name']} 화풍 이미지 · {k}")}<span class="small mute">참고 2번 — 화풍 이미지 {g} · {k}</span></div></div>
<div class="pr"><div class="ptab"><button class="pt2 on" data-w="g">GPT 프롬프트</button><button class="pt2" data-w="l">로컬 프롬프트</button><button class="pt2" data-w="s">로컬+화풍 프롬프트</button></div>
<div class="pw pw-g"><p class="refs">참고 그림: {refs}</p>{blocks(j["prompt"])}<button class="cp" data-k="{c}">프롬프트 복사</button></div>
<div class="pw pw-l" hidden>{loc_prompt(sid, c)}</div><div class="pw pw-s" hidden>{st_prompt(sid, c)}</div></div></div>''')
    prompts = json.dumps({c: D["jobs"][f"full_{sid}_{c}"]["prompt"] for c, _ in CH}, ensure_ascii=False)
    sprompts = json.dumps({c: SL.get(f"src_{sid}_{c}", {}).get("prompt", "") for c, _ in CH}, ensure_ascii=False)
    lprompts = json.dumps({c: LOC.get(f"src_{sid}_{c}", {}).get("prompt", "") for c, _ in CH}, ensure_ascii=False)
    nav = f'<a href="src_{prev}.html">← src_{prev}</a> · <a href="../index.html#{g}">갤러리</a> · <a href="src_{nxt}.html">src_{nxt} →</a>'
    body = f'''<header class="sh2"><main><p class="nav">{nav}</p><h1>{SAMPLE} 한 장을 열 가지로 나눠 읽기 — src_{sid}</h1>
<p class="mute">{SAMPLE}은 싣지 않고 분석값만 보입니다. 이 분석은 로컬(A-2) 프롬프트와 막대 인형을 만든 자료입니다. 아래에 GPT 제작본 네 장과 로컬 · 로컬 + 화풍 그림, 실제로 돌린 프롬프트를 함께 실었습니다.</p>
<div class="pills"><span>샘플 {w}×{h}</span><span>인물 {"2명" if two else "1명"}</span><span>관절점: {len(POSE[sid]["people"])}명</span><span>카테고리: {g} {gv["name"]}</span><span>결과: 4명 모두</span></div></main></header>
<main><div class="grid">{cg}{c10}</div>
<section class="ps"><h2>구조화된 프롬프트와 결과 — 실제로 돌린 그대로</h2><p class="mute small">참고 그림은 1 샘플 · 2 화풍 이미지 · 3 얼굴 그림{" · 4 짝 캐릭터 얼굴 그림" if two else ""} 순서입니다. 수위 기준선 문장은 넣지 않았습니다(GPT 자체 기준).</p>
<div class="tabs pt">{"".join(tabs)}</div>{"".join(panes)}</section>
<p class="small mute">표시: <span class="auto">카드 값</span> 서버에서 읽은 값 · <span class="auto calc">계산</span> 관절점·픽셀에서 계산한 값. 결과 그림은 모두 GPT 이미지 API로 생성했습니다.</p>
<p class="nav">{nav}</p><p class="small">{AUTHOR}</p></main>
<script>const P={prompts};
addEventListener('DOMContentLoaded',()=>{{const h=location.hash.slice(1);const b=document.querySelector('.pt .tab[data-p="'+h+'"]');if(b){{b.click();document.querySelector('.ps').scrollIntoView()}}}});const LP={lprompts};const SP={sprompts};
document.querySelectorAll('.pt2').forEach(b=>b.onclick=()=>{{const pr=b.closest('.pr');pr.querySelectorAll('.pt2').forEach(x=>x.classList.toggle('on',x===b));pr.querySelector('.pw-g').hidden=b.dataset.w!=='g';pr.querySelector('.pw-l').hidden=b.dataset.w!=='l';pr.querySelector('.pw-s').hidden=b.dataset.w!=='s'}});
document.querySelectorAll('.pt .tab').forEach(b=>b.onclick=()=>{{document.querySelectorAll('.pt .tab').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.pane').forEach(p=>p.hidden=p.id!=='p-'+b.dataset.p)}});
document.querySelectorAll('.bt').forEach(b=>b.onclick=()=>{{const on=document.body.classList.toggle('nobone');document.querySelectorAll('.bt').forEach(x=>x.textContent=on?'뼈대 켜기':'뼈대 끄기')}});
document.querySelectorAll('.cp').forEach(b=>b.onclick=()=>{{navigator.clipboard.writeText(b.dataset.s?SP[b.dataset.s]:b.dataset.l?LP[b.dataset.l]:P[b.dataset.k]).then(()=>{{b.textContent='복사했습니다';setTimeout(()=>b.textContent='프롬프트 복사',1400)}})}});</script></body></html>'''
    os.makedirs(os.path.join(ROOT, "src"), exist_ok=True)
    open(os.path.join(ROOT, "src", f"src_{sid}.html"), "w", encoding="utf-8").write(
        page_head(t=f"src_{sid} 구조 분해 — 이미지 생성 비교 갤러리", d=f"{SAMPLE} src_{sid}를 열 가지로 나눠 읽고 GPT 제작본과 로컬 그림을 함께 보여 줍니다.") + body)


build_index()
ids = sorted(D["src"])
for i, s in enumerate(ids):
    build_src(s, ids[i - 1], ids[(i + 1) % len(ids)])
print("index + src", len(ids))
