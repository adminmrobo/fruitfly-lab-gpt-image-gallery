# 움직이는 과정 페이지(process.html): 샘플 한 장이 원본(GPT) · 로컬 A-2 · 로컬 + 화풍 A-5 그림이 되기까지
# 참고 형식: inference_engineering_study ... gpu_dance_simulator.html (실행 · 멈춤 · 배속, 공정 순서대로 켜짐, 사건 로그 · 해설)
import json, os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: json.load(open(os.path.join(ROOT, "data", f), encoding="utf-8"))
G = D("gallery.json"); L = D("local.json"); ST = D("style_local.json"); SC = D("scores.json"); F = D("analysis_facts.json")
SAMPLE = "실사풍 작화 샘플"
CH = [("haru", "하루"), ("sia", "시아"), ("moa", "모아"), ("teacher", "작화선생")]
MANUAL = set(F.get("no_guide", []))          # 서버 막대 인형이 없어 손으로 보충한 가이드(529 · 549)
LEN_WORDS = ["mini", "micro", "short", "knee", "midi", "mid-thigh", "thigh-length", "long", "ankle", "maxi", "floor", "cropped", "full-length"]

def line(prompt, head):
    for ln in prompt.split("\n"):
        if ln.strip().lower().startswith(head.lower()): return ln.strip()
    return ""

GARMENT = r"(dress|skirt|coat|pants|trousers|shorts|jacket|cardigan|gown|robe|kimono|hakama|jumpsuit|overalls|culottes|parka|cape|tunic|sweater|shirt)"
def lens(t):
    """옷 길이 낱말: 길이 낱말 뒤 두 낱말 안에 옷 이름이 와야 센다(소매 · 장갑 · 신발 · 리본 길이는 빼기 위해)"""
    t = t.lower(); out = []
    for w in LEN_WORDS:
        pat = r"\b" + re.escape(w) + r"(-length)?\b(?![- ]sleeve)(?:[\s-]+[a-z]+){0,2}?[\s-]+" + GARMENT + r"\b"
        if re.search(pat, t): out.append(w)
    return out

def proc(sid):
    sc = json.load(open(os.path.join(ROOT, "data/scene", f"src_{sid}.json"), encoding="utf-8"))
    s = G["src"][sid]; g = s["group"]
    out = {"sid": sid, "group": g, "gname": G["groups"][g]["name"], "palette": s["palette"], "share": s["share"],
           "scene": {k: sc.get(k) for k in ("people", "shot", "yaw", "pitch", "pose", "outfit", "bg", "props")},
           "guide": "manual" if sid in MANUAL else "server", "chars": {}}
    for c, _ in CH:
        k = f"src_{sid}_{c}"; gj = G["jobs"].get(f"full_{sid}_{c}", {}); lj = L.get(k); sj = ST.get(k); sco = SC.get(k, {})
        d = {"gpt": {"prompt": gj.get("prompt", ""), "refs": [os.path.basename(r) for r in gj.get("refs", [])]}}
        if lj: d["loc"] = {"prompt": lj["prompt"], "sec": float(lj["sec"]), "size": lj.get("size"), "pair": lj["pair"], "refs": [os.path.basename(r) for r in lj.get("refs", [])]}
        if sj: d["st"] = {"prompt": sj["prompt"], "sec": float(sj["sec"]), "size": sj.get("size") or (lj or {}).get("size"), "pair": sj["pair"], "refs": [os.path.basename(r) for r in sj.get("refs", [])]}
        d["score"] = {m: sco[m]["n"] for m in ("loc", "st") if isinstance(sco.get(m), dict) and "n" in sco[m]}
        # 정보가 사라진 곳(사실만): 장면 카드의 각도 · 옷 길이가 로컬 프롬프트에 남았나
        if lj:
            cam = line(lj["prompt"], "Camera"); outfit = line(lj["prompt"], "Outfit")
            d["loss"] = {"pitch": sc.get("pitch"), "cam": cam, "eye": "eye-level" in cam.lower(),
                         "len_scene": lens(sc.get("outfit", "")), "len_prompt": lens(outfit), "outfit": outfit}
        out["chars"][c] = d
    return out

def build():
    os.makedirs(os.path.join(ROOT, "data/proc"), exist_ok=True)
    ids = sorted(G["src"])
    for sid in ids:
        json.dump(proc(sid), open(os.path.join(ROOT, "data/proc", f"src_{sid}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    groups = {g: {"name": v["name"], "members": sorted(v["members"])} for g, v in G["groups"].items()}
    page = open(os.path.join(ROOT, "tools/process_tpl.html"), encoding="utf-8").read()
    page = page.replace("__GROUPS__", json.dumps(groups, ensure_ascii=False)).replace("__SAMPLE__", SAMPLE)
    open(os.path.join(ROOT, "process.html"), "w", encoding="utf-8").write(page)
    print("process.html +", len(ids), "proc files")

if __name__ == "__main__":
    build()
