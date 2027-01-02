"""만화 대시보드 공통 도구 — 연구실 페이지 여러 저장소가 같은 파일을 쓴다(tools/manga_kit.py).

저장소마다 tools/build_manga.py에 장면과 글(TXT)을 적고, 이 파일의 함수로 그린다.
넣은 것은 <!--MG--> … <!--/MG--> 사이에만 있다. 다시 돌리면 그 자리를 비우고 새로 채우므로 몇 번 돌려도 같다.
번역 실행기(ahnboat_translations)는 외국어판을 조립한 뒤 tools/build_manga.py를 불러 만화를 언어마다 다시 넣는다.
"""
import re
LANGS = ["ko", "en", "zh", "ja", "uz", "ru", "vi"]
BAND = {
"t": ["자세히 보기", "More detail", "查看详情", "くわしく見る", "Batafsil", "Подробнее", "Xem chi tiết"],
"j": ["다소 어려울 수도 있지만, 흥미롭습니다. 유머 감각 제로인 주판봇이 보장해요!", "It may be a little hard, but it is interesting. AbaBot, who has zero sense of humour, guarantees it!", "可能有点难，但很有意思。毫无幽默感的算盘宝向你保证！", "少し難しいかもしれませんが、面白いです。ユーモアのセンスゼロのアバボットが保証します！", "Biroz qiyin bo'lishi mumkin, lekin qiziq. Hazil tuyg'usi nolga teng AbaBot kafolat beradi!", "Может быть сложновато, зато интересно. Гарантирует АбаБот, у которого ноль чувства юмора!", "Có thể hơi khó, nhưng rất thú vị. AbaBot, kẻ không có chút khiếu hài hước nào, xin bảo đảm!"],
"o": ["펼쳐 보기|접기", "Open|Close", "展开|收起", "開く|閉じる", "Ochish|Yopish", "Открыть|Свернуть", "Mở ra|Thu gọn"],
}
CSS = """<style>
.zmg,.zcov,.zd,.zlg{--a:#c8553d;--as:#fdeee9;--i:#1d1b20;--m:#6b6670;--l:#e7e5e1;box-sizing:border-box;color:var(--i)}.zmg *,.zcov *,.zd>summary *,.zlg *{box-sizing:border-box}
.zcov{list-style:none;margin:0 0 18px;padding:0;display:grid;grid-template-columns:repeat(5,1fr);border:1px solid var(--l);border-radius:12px;background:#fff;counter-reset:z;overflow:hidden}
.zcov li{counter-increment:z;padding:13px 8px;text-align:center;font-weight:700;font-size:15px;line-height:1.35}.zcov li+li{border-left:1px solid var(--l)}.zcov li::before{content:counter(z);color:var(--a);margin-right:7px}
.zcvi{display:block;width:100%;height:auto;border-radius:12px;border:1px solid #e7e5e1;margin:16px 0 10px}
.zmg{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:12px;margin:14px 0}
.zpn{position:relative;grid-column:span 4;min-width:0;min-height:320px;border:2px solid var(--i);border-radius:6px;overflow:hidden;display:flex;flex-direction:column;background:#fff}
.zpn.w5{grid-column:span 5}.zpn.w6{grid-column:span 6}.zpn.w7{grid-column:span 7}.zpn.w12{grid-column:span 12;min-height:0}
.zpn.hero{background:repeating-conic-gradient(from 0deg at 26% 72%,#fff 0 5deg,#f6f1e4 5deg 7deg,#fff 7deg 11deg)}
.zk{position:absolute;left:10px;top:6px;color:var(--m);font-weight:700;font-size:14px}
.zbb{position:relative;z-index:1;margin:14px 14px 0 40px;align-self:flex-start;background:#fff;border:2px solid var(--i);border-radius:22px;padding:9px 16px;font-weight:600;font-size:16px;line-height:1.45;text-wrap:balance;overflow-wrap:anywhere}.zbb:lang(ko){word-break:keep-all}
.zbb::after{content:"";position:absolute;left:34px;bottom:-13px;width:18px;height:13px;background:var(--i);clip-path:polygon(0 0,100% 0,15% 100%)}.zbb::before{content:"";position:absolute;left:37px;bottom:-8px;width:12px;height:10px;background:#fff;clip-path:polygon(0 0,100% 0,15% 100%);z-index:1}
.zar{flex:1;display:flex;align-items:flex-end;gap:12px;padding:16px 12px 0 6px;min-height:200px}.zar>.zc{width:40%;max-width:200px;flex:none;display:block;align-self:flex-end;height:auto}
.zpr{flex:1;min-width:0;align-self:center;padding-bottom:12px;display:grid;gap:6px}.zpr img{display:block;width:100%;height:auto;border:1px solid #cfccc6;border-radius:4px;background:#fff}.zpr .sq{aspect-ratio:1;object-fit:cover}.zpr .pt{aspect-ratio:2/3;object-fit:cover}
.zq2{grid-template-columns:1fr 1fr}.zq3{grid-template-columns:repeat(3,1fr)}.zq4{grid-template-columns:repeat(4,1fr)}.zq6{grid-template-columns:repeat(6,1fr)}
.zfg{margin:0;text-align:center;font-size:13px;font-weight:700;line-height:1.35;min-width:0}.zfg span{display:block;margin-top:5px}.zfg .g{color:#c2410c}.zfg .l{color:#2b6cb0}.zfg .s{color:#6741d9}
.zmix{align-items:center;gap:12px 24px}.zlq{justify-self:end;grid-column:1/-1;font-size:10.5px;color:var(--m);text-align:right}
.zslip{background:#faf9f7;border:1px solid #cfccc6;border-radius:8px;padding:10px;display:grid;gap:6px;font-size:14px}.zslip i{font-style:normal;font-weight:600;background:#fff;border:1px solid var(--l);border-radius:5px;padding:4px 9px}
.zbig{font-weight:800;font-size:clamp(28px,3.6vw,50px);line-height:1.1;color:var(--a)}.zsub{font-size:14px;font-weight:600;color:var(--m)}
.zbr{display:grid;grid-template-columns:minmax(52px,auto) 1fr 48px;gap:6px 10px;align-items:center;font-size:14px;font-weight:600}.zbr i{display:block;height:13px;border-radius:3px;background:#f1efec;position:relative;overflow:hidden}.zbr i u{position:absolute;top:0;bottom:0}.zbr b{text-align:right;font-variant-numeric:tabular-nums}
.zst{align-self:center;font-weight:900;font-size:clamp(20px,2.4vw,34px);line-height:1.1;color:var(--a);border:3px solid var(--a);border-radius:10px;padding:8px 14px;transform:rotate(-7deg);background:#fff}
.zfx{position:absolute;right:14px;top:14px;z-index:2;font-weight:900;font-style:italic;font-size:clamp(22px,2.8vw,40px);line-height:1;color:#e03131;transform:rotate(8deg);-webkit-text-stroke:5px #fff;paint-order:stroke fill;text-shadow:3px 3px 0 #1d1b20}
.zcr{flex:1;display:flex;align-items:flex-end;justify-content:center;gap:1%;padding:16px 8px 0}.zcr img{display:block;width:24%;max-width:180px;height:auto}
.zgo{justify-self:start;font:inherit;font-weight:700;background:var(--i);color:#fff;border:0;border-radius:999px;padding:10px 18px;cursor:pointer}
.zd{margin:34px 0 14px;border:2px solid var(--a);border-radius:14px;background:#fff}
.zd>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:20px;padding:14px 22px 14px 150px;min-height:112px;position:relative;background:var(--as);border-radius:12px}.zd[open]>summary{border-radius:12px 12px 0 0}.zd>summary::-webkit-details-marker{display:none}
.zd .zbot{position:absolute;left:18px;bottom:0;width:112px;height:auto}.zd .ztx{flex:1;min-width:0;line-height:1.45}.ztx:lang(ko){word-break:keep-all}.ztx b{display:block;font-size:24px;line-height:1.25}.ztx span{display:block;font-size:16px;font-weight:600;margin-top:3px}.ztx small{display:block;font-size:13.5px;color:var(--m);margin-top:3px}
.zop{flex:none;background:var(--a);color:#fff;font-weight:700;font-size:16px;border-radius:999px;padding:11px 20px;white-space:nowrap}.zop i{font-style:normal}.zop i+i,.zd[open] .zop i{display:none}.zd[open] .zop i+i{display:inline}.zd>summary:hover .zop{background:var(--i)}.zd>summary:focus-visible{outline:3px solid var(--i);outline-offset:2px}.zdb{padding:16px 18px;min-width:0;overflow-wrap:anywhere}
.zlg{display:flex;align-items:flex-end;gap:14px;margin:12px 0 14px}.zlg>img{width:110px;height:auto;flex:none}.zlg>div{flex:1;min-width:0;padding-bottom:6px}.zlg .zbb{display:inline-block;margin:0 0 16px}
.zlg ol{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;counter-reset:l}.zlg li{counter-increment:l;position:relative;background:#f6f5f3;border-radius:10px;padding:9px 12px 9px 40px;font-size:14px;line-height:1.4}.zlg li b{display:block;font-size:16px}.zlg li::before{content:counter(l);position:absolute;left:15px;top:8px;color:var(--a);font-weight:700;font-size:17px}
@media(max-width:1000px){.zpn,.zpn.w5,.zpn.w7{grid-column:span 6}.zpn.w12,.zpn.f{grid-column:span 12}}
@media(max-width:1000px){.zmix.zmix{grid-template-columns:repeat(3,minmax(0,1fr))!important}.zmix>.zw{grid-column:1/-1}}
@media(max-width:640px){.zpr.zmix.z1{grid-template-columns:minmax(0,1fr)!important}.zmg{gap:8px}.zpn.zpn{grid-column:span 12;min-height:0}.zcov{grid-template-columns:1fr}.zcov li{text-align:left;padding:7px 14px}.zcov li+li{border-left:0;border-top:1px solid var(--l)}.zst{font-size:17px;padding:6px 8px}.zq6{grid-template-columns:repeat(3,1fr)}.zdb{padding:10px 8px}
.zd>summary{flex-wrap:wrap;gap:10px;padding:14px 14px 14px 96px}.zd .zbot{left:8px;width:82px}.ztx{flex:1 0 100%!important}.ztx b{font-size:20px}.ztx span{font-size:15px}.zop{padding:8px 16px;font-size:15px}
.zlg{gap:8px;align-items:flex-start;flex-wrap:wrap}.zlg>img{width:64px}.zlg>div{display:contents}.zlg .zbb{flex:1;min-width:0;font-size:15px;margin:0}.zlg ol{width:100%;grid-template-columns:1fr}}
</style>"""
# 흰 바탕 · 가는 선 · 강조색 하나. 메뉴는 첫 줄 = 가장 먼저 고르는 것(밑줄 탭), 둘째 줄 = 나머지
TIDY = """html:root{--bg:#fff;--line:#e7e5e1;--text:#1d1b20;--rule:#d9d6d1;--panel2:#f3f2f0}
body nav.bar{height:auto;overflow:visible;border-radius:0;background:rgba(255,255,255,.96);border-top:1px solid var(--line)}body nav .in{padding-top:0;padding-bottom:8px;gap:8px 12px}body nav .sep{display:none}
body nav .filters{border:0;background:#f3f2f0}body nav .filters button.on{background:#fff;color:var(--fg);box-shadow:0 1px 3px rgba(0,0,0,.12)}body nav button:focus-visible{outline:2px solid #c8553d;outline-offset:-2px}
"""

def strip(s): return re.sub(r"<!--MG-->.*?<!--/MG-->", "", s, flags=re.S)
def mg(x): return f"<!--MG-->{x}<!--/MG-->"

class Kit:
    def __init__(self, txt, lang, art):
        for k, v in txt.items(): assert len(v) in (1, 7), k
        self.txt, self.lang, self.n, self.art = txt, lang, LANGS.index(lang), art
    def t(self, k): return self.txt[k][self.n]
    def dec(self, x, d=1): return f"{x:.{d}f}".replace(".", "," if self.lang in ("ru", "uz", "vi") else ".")
    def face(self, k): return f'<img class="zc" src="{self.art}/{k}.webp" alt="" loading="lazy">'
    def img(self, src, cls="", alt=""): return f'<img src="{src}" alt="{alt}" loading="lazy"{f" class={cls}" if cls else ""}>'
    def fig(self, src, cap, c=""): return f'<figure class="zfg">{self.img(src, "pt")}<span class="{c}">{cap}</span></figure>'
    def pn(self, no, cls, say, face, prop="", x=""):
        return f'<div class="zpn {cls}"><span class="zk">{no}</span>{x}<div class="zbb">{self.t(say)}</div><div class="zar">{self.face(face)}{prop}</div></div>'
    def board(self, *p): return f'<div class="zmg">{"".join(p)}</div>'
    def steps(self, keys): return '<ol class="zcov">' + "".join(f"<li>{self.t(k)}</li>" for k in keys) + "</ol>"
    def slip(self, *a): return '<div class="zslip">' + "".join(f"<i>{x}</i>" for x in a) + "</div>"
    def bars(self, rows, lo=-40, hi=100):
        """(이름, 값, 색) 막대. 0의 자리를 기준으로 왼쪽은 음수."""
        z = -lo / (hi - lo) * 100; o = ""
        for n, v, c in rows:
            w = abs(v) / (hi - lo) * 100; l = z - w if v < 0 else z
            o += f'<span>{n}</span><i><u style="left:{l:.1f}%;width:{w:.1f}%;background:{c}"></u></i><b>{str(v) if isinstance(v, int) else self.dec(v)}</b>'
        return f'<div class="zbr">{o}</div>'
    def fold(self, what):
        o1, o2 = BAND["o"][self.n].split("|")
        return (mg(f'<details class="zd"><summary><img class="zbot" src="{self.art}/jupanbot_E10.webp" alt=""><span class="ztx"><b>{BAND["t"][self.n]}</b><span>{BAND["j"][self.n]}</span><small>{self.t(what)}</small></span><span class="zop"><i>{o1} ▼</i><i>{o2} ▲</i></span></summary><div class="zdb">'), mg("</div></details>"))
    def guide(self, face, say, keys):
        li = "".join("<li><b>{}</b>{}</li>".format(*self.t(k).split("|")) for k in keys)
        return f'<div class="zlg"><img src="{self.art}/{face}.webp" alt="" loading="lazy"><div><div class="zbb">{self.t(say)}</div><ol>{li}</ol></div></div>'

def wrap(s, pat, before, fold=None):
    """pat = (머리)(속)(꼬리) 세 묶음. 머리 뒤에 만화를 넣고 속은 펼쳐보기로 감싼다."""
    m = re.search(pat, s, re.S); assert m, pat
    a, b = fold or ("", "")
    return s[:m.start()] + m[1] + mg(before) + a + m[2] + b + m[3] + s[m.end():]
