# 실루엣 카드 4판: 서버 막대 인형 실루엣 + X1·X2·X3 몸 색, 얼굴은 관절점(코·어깨) 자리에 사람마다 얹는다
import sys, os, json, cv2, numpy as np
import make_card2 as C
P = json.load(open("/home/claude/fruitfly-lab-gpt-image-gallery/data/pose.json"))
NAVY = np.array([58, 26, 27], np.float32); EDGE = (230, 80, 140)
def head(i):
    im = cv2.imread(f"/tmp/fle/refs/qwen_local/x{i}/x{i}_full.png")
    m = (cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) < 235).astype(np.uint8)
    ys, xs = np.nonzero(m); y0, y1 = ys.min(), ys.max(); hh = int((y1 - y0) * .25)
    r = m[y0:y0+hh]; cx = np.nonzero(r.any(0))[0]
    return im[y0:y0+hh, cx.min():cx.max()+1], m[y0:y0+hh, cx.min():cx.max()+1] * 255
HEADS = [head(i) for i in (1, 2, 3)]
def card(sid, start=0, W=240, H=360):
    out = C.card(sid, W, H); g = C.guide(sid)
    ink = (cv2.cvtColor(g, cv2.COLOR_BGR2GRAY) < 235).astype(np.uint8) * 255
    ys, xs = np.nonzero(ink); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    pad = int(.12 * max(x1 - x0, y1 - y0)); cx0, cy0 = max(0, x0-pad), max(0, y0-pad)
    crop = ink[cy0:y1+pad, cx0:x1+pad]
    sc = min(W*.9/crop.shape[1], (H-40)*.92/crop.shape[0]); cw, ch = int(crop.shape[1]*sc), int(crop.shape[0]*sc)
    crop = cv2.resize(crop, (cw, ch), interpolation=cv2.INTER_AREA)
    crop = cv2.copyMakeBorder(crop, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=0)
    k = max(7, int(min(cw, ch)*.085)) | 1
    crop = cv2.dilate(crop, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    cs, hi = cv2.findContours(crop, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    for i, cn in enumerate(cs):
        if hi[0][i][3] >= 0: cv2.drawContours(crop, [cn], -1, 255, -1)
    f = 1.0; cw, ch = crop.shape[1], crop.shape[0]
    if cw > W or ch > H-30:
        f = min(W/cw, (H-30)/ch); crop = cv2.resize(crop, (int(cw*f), int(ch*f)), interpolation=cv2.INTER_AREA); cw, ch = crop.shape[1], crop.shape[0]
    ox, oy = (W-cw)//2, (H-30-ch)//2
    T = lambda x, y: (((x - cx0)*sc + 20)*f + ox, ((y - cy0)*sc + 20)*f + oy)   # 막대 인형 좌표 → 카드 좌표
    mask = np.zeros((H, W), np.uint8); mask[oy:oy+ch, ox:ox+cw] = (crop > 127) * 255
    nn, lab, st2, _ = cv2.connectedComponentsWithStats(mask)
    if nn > 2:
        big = st2[1:, 4].max()
        for i in range(1, nn):
            if st2[i, 4] < .15*big: mask[lab == i] = 0
    out = C.card(sid, W, H, draw=False)
    edge = cv2.dilate(mask, np.ones((5, 5), np.uint8)) - mask; out[edge > 0] = EDGE
    a = cv2.GaussianBlur(mask, (3, 3), 0).astype(np.float32)[..., None] / 255
    out = (out.astype(np.float32)*(1-a) + NAVY*a).astype(np.uint8)
    # 얼굴: 관절점 파일(pose.json)의 어깨로 사람을 찾고, 머리 자리는 서버 막대 인형의 검은 점(머리 점)에서 고른다
    pp = P[sid]; ls = min(g.shape[1]/pp["w"], g.shape[0]/pp["h"]); lx, ly = (g.shape[1]-pp["w"]*ls)/2, (g.shape[0]-pp["h"]*ls)/2
    G2 = lambda x, y: (x*ls + lx, y*ls + ly)                          # 관절점 → 막대 인형 좌표(가운데 맞춤)
    gray = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY); hsv = cv2.cvtColor(g, cv2.COLOR_BGR2HSV)
    n, _, st, cen = cv2.connectedComponentsWithStats(((gray < 90) & (hsv[..., 1] < 80)).astype(np.uint8))
    dots = np.array([cen[i] for i in range(1, n) if st[i, 4] > 40]).reshape(-1, 2)
    heads = []
    for kp in pp["people"]:
        if not (kp[5][2] > .3 and kp[6][2] > .3): continue
        (ax, ay), (bx, by) = G2(*kp[5][:2]), G2(*kp[6][:2]); mx, my, sw = (ax+bx)/2, (ay+by)/2, max(abs(ax-bx), 1)
        c = dots[(dots[:, 1] < my - .15*sw) & (np.hypot(dots[:, 0]-mx, dots[:, 1]-my) < 1.6*sw)] if len(dots) else dots
        hx_, hy_ = (c[:, 0].mean(), c[:, 1].mean()) if len(c) else (mx, my - .9*sw)
        heads.append((hx_, hy_, sw))
    NEED = {"537": 2, "557": 2, "573": 2}.get(sid, 1)
    if len(heads) < NEED:                                             # 관절점이 놓친 사람: 남은 실루엣 덩어리 맨 위
        yy, xx = np.nonzero(ink); cut = np.median(xx); hx0 = [h[0] for h in heads]
        far = np.ones_like(xx, bool)
        for h in heads: far &= np.abs(xx - h[0]) > .9*h[2]
        ty = yy[far].min(); tx = xx[far][yy[far] < ty + .04*(y1-y0)].mean()
        sw = heads[0][2] if heads else .18*(x1-x0)
        heads.append((tx, ty + .08*(y1-y0), sw))
    heads.sort(key=lambda h: h[0])
    for j, (hx_, hy_, sw) in enumerate(heads):
        (cxh, cyh) = T(hx_, hy_); swc = sw*sc*f
        hx, hm = HEADS[(start + j) % 3]
        hw = int(np.clip(max(swc * 1.2, .2*ch), 34, 110)); hh = int(hx.shape[0]*hw/hx.shape[1])
        X = int(cxh - hw/2); Y = int(cyh - hh*.6)
        X0, Y0 = max(0, X), max(0, Y); X1, Y1 = min(W, X+hw), min(H-30, Y+hh)
        if X1 <= X0 or Y1 <= Y0: continue
        hx2 = cv2.resize(hx, (hw, hh), interpolation=cv2.INTER_AREA)[Y0-Y:Y1-Y, X0-X:X1-X]
        aa = cv2.resize(hm, (hw, hh), interpolation=cv2.INTER_AREA)[Y0-Y:Y1-Y, X0-X:X1-X].astype(np.float32)[..., None]/255
        out[Y0:Y1, X0:X1] = (out[Y0:Y1, X0:X1]*(1-aa) + hx2*aa).astype(np.uint8)
    return out
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for k, sid in enumerate(sys.argv[2:]): cv2.imwrite(f"{o}/card_{sid}.png", card(sid, k))
