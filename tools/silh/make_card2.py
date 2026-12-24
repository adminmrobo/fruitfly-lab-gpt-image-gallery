# 실루엣 카드 2판: 서버 원래 막대 인형(점 약 16개, 머리 포함)을 굵게 부풀려 실루엣으로, 바탕은 샘플 대표색
import json, sys, os, cv2, numpy as np
D = "/home/claude/fruitfly-lab-gpt-image-gallery/data"
S = json.load(open(f"{D}/style_groups.json")); M = S["measured"]; G = {m: g for g, v in S["groups"].items() for m in v["members"]}
MAP = {v.split("_")[1]: k for k, v in json.load(open("/home/claude/gd/map.json")).items()}   # 번호 → 로컬 번호
def guide(sid):
    for p in (f"/home/claude/gd/p1/src_{MAP.get(sid,'x')}.png", f"/home/claude/in4/pose/src_{sid}.png"):
        if os.path.exists(p):
            g = cv2.imread(p)
            if g.mean() < 128:                                   # 검은 바탕 가이드(손으로 보충한 529 · 549)는 흰 바탕으로 바꿈
                g = g.copy(); g[g.max(2) < 60] = 255
            return g
def card(sid, W=240, H=360, draw=True):
    m = M[sid]; pal = m["palette"]; sh = np.array(m["share"], float); sh /= sh.sum()
    bg = np.zeros((H, W, 3), np.uint8); y = 0
    for h, p in zip(pal, sh):
        hh = int(round(H * p)); bg[y:y+hh] = [int(h[i:i+2], 16) for i in (5, 3, 1)]; y += hh
    if y < H: bg[y:] = bg[y-1]
    bg = cv2.addWeighted(bg, .65, np.full_like(bg, 255), .35, 0)
    g = guide(sid)
    if g is not None and draw:
        ink = (cv2.cvtColor(g, cv2.COLOR_BGR2GRAY) < 235).astype(np.uint8) * 255
        ys, xs = np.nonzero(ink)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        pad = int(.12 * max(x1 - x0, y1 - y0)); crop = ink[max(0,y0-pad):y1+pad, max(0,x0-pad):x1+pad]
        sc = min(W * .9 / crop.shape[1], (H - 40) * .92 / crop.shape[0]); cw, ch = int(crop.shape[1]*sc), int(crop.shape[0]*sc)
        crop = cv2.resize(crop, (cw, ch), interpolation=cv2.INTER_AREA)
        crop = cv2.copyMakeBorder(crop, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=0)   # 부풀릴 때 잘리지 않게
        k = max(7, int(min(cw, ch) * .085)) | 1          # 팔다리 굵기
        crop = cv2.dilate(crop, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        cs, hi = cv2.findContours(crop, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)   # 닫힌 고리(몸통 · 얼굴) 안을 채움
        for i, cn in enumerate(cs):
            if hi[0][i][3] >= 0: cv2.drawContours(crop, [cn], -1, 255, -1)
        cw, ch = crop.shape[1], crop.shape[0]
        if cw > W or ch > H - 30:
            f = min(W / cw, (H - 30) / ch); crop = cv2.resize(crop, (int(cw*f), int(ch*f)), interpolation=cv2.INTER_AREA); cw, ch = crop.shape[1], crop.shape[0]
        crop = cv2.GaussianBlur(crop, (5, 5), 0)
        ox, oy = (W - cw) // 2, (H - 30 - ch) // 2
        a = (crop.astype(np.float32) / 255 * .9)[..., None]
        roi = bg[oy:oy+ch, ox:ox+cw].astype(np.float32)
        bg[oy:oy+ch, ox:ox+cw] = (roi * (1 - a) + np.array([34, 28, 31]) * a).astype(np.uint8)
    cv2.rectangle(bg, (0, H - 30), (W, H), (250, 250, 250), -1)
    cv2.putText(bg, f"src_{sid}  {G[sid]}", (10, H - 10), cv2.FONT_HERSHEY_SIMPLEX, .5, (30, 30, 30), 1, cv2.LINE_AA)
    return bg
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for sid in sys.argv[2:]: cv2.imwrite(f"{out}/card_{sid}.png", card(sid))
