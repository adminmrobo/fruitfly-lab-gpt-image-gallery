# -*- coding: utf-8 -*-
"""fruitfly-lab-expressions-for-image-prompt/tools/make_pages.py 의 분석 도구를 그대로 옮김."""
import html, math
import numpy as np
E = html.escape
SHOT = {"bust": "가슴 위", "waist": "허리 위", "thigh": "허벅지 위", "knee": "무릎 위", "full": "전신", "long": "롱(배경 넓게)"}
LIMBS = [(5, 7), (7, 9), (6, 8), (8, 10), (5, 6), (5, 11), (6, 12), (11, 12), (11, 13), (13, 15), (12, 14), (14, 16), (0, 1), (0, 2), (1, 3), (2, 4), (0, 5), (0, 6)]
COL = ["#e03131", "#f76707", "#f59f00", "#fab005", "#94d82d", "#40c057", "#12b886", "#15aabf", "#228be6", "#4c6ef5", "#7950f2", "#be4bdb",
       "#e64980", "#e64980", "#868e96", "#868e96", "#adb5bd", "#adb5bd"]
def skin_ratio(img, people):
    """색만으로 잰 값 / 관절점 영역 안에서 잰 값(부위별). 원본 크기 그대로 계산, 숫자만 남긴다."""
    a = np.asarray(img.convert("YCbCr")).astype(np.int16)
    Y, Cb, Cr = a[..., 0], a[..., 1], a[..., 2]
    skin = (Cr >= 138) & (Cr <= 170) & (Cb >= 80) & (Cb <= 125) & (Y > 60)
    h, w = skin.shape
    tot = h * w
    colour_only = skin.sum() / tot * 100
    if not people:
        return colour_only, None, {}
    yy, xx = np.mgrid[0:h, 0:w]
    parts = {}

    def seg(p, q, r):
        px, py = p; qx, qy = q
        dx, dy = qx - px, qy - py; L2 = dx * dx + dy * dy or 1
        t = np.clip(((xx - px) * dx + (yy - py) * dy) / L2, 0, 1)
        return (xx - (px + t * dx)) ** 2 + (yy - (py + t * dy)) ** 2 <= r * r

    union = np.zeros_like(skin)
    for k in people:
        ok = lambda i: k[i][2] > 0.3
        P = lambda i: (k[i][0], k[i][1])
        if not (ok(5) and ok(6)):
            continue
        sw = max(20.0, math.dist(P(5), P(6)))
        reg = {}
        if ok(0):
            reg["얼굴"] = (xx - k[0][0]) ** 2 + (yy - k[0][1]) ** 2 <= (0.42 * sw) ** 2
            reg["목"] = seg(P(0), ((k[5][0] + k[6][0]) / 2, (k[5][1] + k[6][1]) / 2), 0.16 * sw)
        arms = np.zeros_like(skin); hands = np.zeros_like(skin)
        for s_, e_, w_ in ((5, 7, 9), (6, 8, 10)):
            if ok(s_) and ok(e_): arms |= seg(P(s_), P(e_), 0.12 * sw)
            if ok(e_) and ok(w_): arms |= seg(P(e_), P(w_), 0.10 * sw)
            if ok(w_): hands |= (xx - k[w_][0]) ** 2 + (yy - k[w_][1]) ** 2 <= (0.16 * sw) ** 2
        reg["팔"] = arms; reg["손"] = hands
        if ok(11) and ok(12):
            poly = np.array([P(5), P(6), P(12), P(11)])
            from matplotlib.path import Path as MP
            reg["몸통"] = MP(poly).contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(h, w)
            legs = np.zeros_like(skin)
            for hp, kn, an in ((11, 13, 15), (12, 14, 16)):
                if ok(hp) and ok(kn): legs |= seg(P(hp), P(kn), 0.16 * sw)
                if ok(kn) and ok(an): legs |= seg(P(kn), P(an), 0.12 * sw)
            reg["다리"] = legs
        for n, m in reg.items():
            m = m & ~union
            parts[n] = parts.get(n, 0) + (m & skin).sum() / tot * 100
            union |= m
    inside = sum(parts.values())
    return colour_only, inside, parts


def stick_svg(pose, W, H, vw=108):
    vh = round(vw * H / W)
    sc = vw / W
    s = f'<svg viewBox="0 0 {vw} {vh}" aria-label="막대 인형"><rect width="{vw}" height="{vh}" fill="none" stroke="currentColor" stroke-opacity=".25"/>'
    for k in pose:
        for (a, b), c in zip(LIMBS, COL):
            if k[a][2] > 0.3 and k[b][2] > 0.3:
                s += f'<line x1="{k[a][0]*sc:.1f}" y1="{k[a][1]*sc:.1f}" x2="{k[b][0]*sc:.1f}" y2="{k[b][1]*sc:.1f}" stroke="{c}" stroke-width="2.4" stroke-linecap="round"/>'
        for x, y, c in k:
            if c > 0.3:
                s += f'<circle cx="{x*sc:.1f}" cy="{y*sc:.1f}" r="1.6" fill="currentColor"/>'
    return s + "</svg>", vh


def comp(pose, W, H):
    pts = [(x, y) for k in pose for x, y, c in k if c > 0.3]
    if not pts:
        return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    k = pose[0]
    face = (k[0][0], k[0][1]) if k[0][2] > 0.3 else (sum(xs) / len(xs), min(ys))
    col = ["왼쪽", "가운데", "오른쪽"][min(2, int(face[0] / W * 3))]
    row = ["위쪽", "가운데", "아래쪽"][min(2, int(face[1] / H * 3))]
    return dict(x0=min(xs), x1=max(xs), y0=min(ys), y1=max(ys), face=face, col=col, row=row,
                hcov=(max(ys) - min(ys)) / H * 100, wcov=(max(xs) - min(xs)) / W * 100, head=face[1] / H * 100)


def comp_svg(c, pose, W, H, vw=108):
    vh = round(vw * H / W); sc = vw / W
    s = f'<svg viewBox="0 0 {vw} {vh}" aria-label="구도 격자"><rect width="{vw}" height="{vh}" fill="none" stroke="currentColor" stroke-opacity=".3"/>'
    for x in (vw / 3, vw * 2 / 3):
        s += f'<line x1="{x:.1f}" y1="0" x2="{x:.1f}" y2="{vh}" stroke="#1d6fd8" stroke-dasharray="2 2"/>'
    for y in (vh / 3, vh * 2 / 3):
        s += f'<line x1="0" y1="{y:.1f}" x2="{vw}" y2="{y:.1f}" stroke="#1d6fd8" stroke-dasharray="2 2"/>'
    if c:
        s += f'<rect x="{c["x0"]*sc:.1f}" y="{c["y0"]*sc:.1f}" width="{(c["x1"]-c["x0"])*sc:.1f}" height="{(c["y1"]-c["y0"])*sc:.1f}" fill="none" stroke="#d9480f" stroke-width="1.2"/>'
        fx, fy = c["face"][0] * sc, c["face"][1] * sc
        s += f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="5" fill="none" stroke="#d9480f" stroke-width="1.5"/><text x="{min(fx+7, vw-18):.1f}" y="{fy:.1f}" font-size="6" fill="#d9480f">얼굴</text>'
    return s + "</svg>"


def cam_svg(yaw, pitch, shot):
    yaw, pitch = int(yaw), int(pitch)
    a = math.radians(yaw)
    cx, cy = 80 + 44 * math.sin(a), 80 + 44 * math.cos(a)
    side = "정면" if abs(yaw) < 30 else "3/4" if abs(yaw) < 70 else "옆" if abs(yaw) <= 105 else "뒤"
    ch = max(30, min(122, 92 - pitch * 1.4))
    lab = f"{abs(pitch)}° 올려다봄" if pitch < 0 else f"{pitch}° 내려다봄" if pitch > 0 else "눈높이"
    return (f'<svg viewBox="0 0 320 150" aria-label="카메라 위치 도식"><g font-size="11" fill="currentColor"><text x="10" y="14">위에서 본 모습 (옆 회전 {yaw}°)</text>'
            f'<text x="170" y="14">옆에서 본 모습 (위아래 {pitch}°)</text></g>'
            f'<circle cx="80" cy="80" r="44" fill="none" stroke="var(--line)" stroke-dasharray="3 3"/><circle cx="80" cy="80" r="9" fill="var(--ac2)"/>'
            f'<text x="72" y="60" font-size="10" fill="currentColor">인물</text><line x1="80" y1="80" x2="80" y2="128" stroke="var(--line)"/>'
            f'<text x="62" y="146" font-size="10" fill="var(--mute)">정면 0°</text><line x1="80" y1="80" x2="{cx:.1f}" y2="{cy:.1f}" stroke="var(--ac)" stroke-width="2"/>'
            f'<rect x="{cx-8:.1f}" y="{cy-5:.1f}" width="16" height="11" rx="2" fill="var(--ac)"/><text x="{min(cx+10, 140):.1f}" y="{min(cy+4, 140):.1f}" font-size="10" fill="var(--ac)">{side}</text>'
            f'<line x1="180" y1="132" x2="310" y2="132" stroke="var(--line)"/><rect x="262" y="58" width="10" height="74" rx="4" fill="var(--ac2)"/><circle cx="267" cy="50" r="8" fill="var(--ac2)"/>'
            f'<rect x="190" y="{ch-6:.1f}" width="18" height="12" rx="2" fill="var(--ac)"/><line x1="208" y1="{ch:.1f}" x2="262" y2="86" stroke="var(--ac)" stroke-width="2"/>'
            f'<text x="186" y="{ch-12 if ch > 44 else ch+22:.1f}" font-size="10" fill="var(--ac)">{lab}</text><text x="182" y="146" font-size="10" fill="var(--mute)">샷: {SHOT.get(shot, shot)}</text></svg>')


def bar(label, v, mx, unit="", color=None):
    pct = 0 if not mx else min(100, v / mx * 100)
    st = f";background:{color}" if color else ""
    return f'<div><span>{E(label)}</span><div class="bar"><i style="width:{pct:.0f}%{st}"></i></div><span>{v:.1f}{unit}</span></div>' if isinstance(v, float) else \
           f'<div><span>{E(label)}</span><div class="bar"><i style="width:{pct:.0f}%{st}"></i></div><span>{v}{unit}</span></div>'


