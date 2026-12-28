# -*- coding: utf-8 -*-
"""맨 위 장수 표기와 장수 인포그래픽(7개 언어).
build.py가 한국어판에서 badge()와 section()을 부르고, 이 파일을 직접 실행하면 index 7개 언어판에 넣는다(여러 번 실행해도 한 번만 들어감)."""
import os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# b: 장수 표기(가운데가 GPT 더하기 화풍) / h: 제목 / r: 줄 이름 3개 / n: 장 / k: 막대 풀이(비교하는 그림·화풍 이미지·모자란 자리)
# s: 화풍 상자(제목, 설명, 막대 안 이름) / p: 두 명 상자(제목, 설명, GPT 4장, 로컬 2장, 셈) / f: 마지막 줄 / a: 그림 설명
T = {
"ko": dict(h="GPT 372장, 로컬 322장 — 왜 50장이 다를까?", n="{}장", r=["GPT", "로컬", "로컬 + 화풍"], k=["비교하는 그림", "화풍 이미지", "모자란 6장"],
 s=["화풍 이미지", "스타일 11가지 × 캐릭터 4명. 스타일을 알려 주려고 GPT로만 만든 참고 그림입니다. 로컬에 없는 것이 맞습니다."],
 p=["두 명이 나오는 샘플 3장", "537 · 557 · 573번입니다. GPT는 주인공을 바꿔 가며 4장, 로컬은 두 명씩 묶어 2장만 그렸습니다.", "GPT 4장", "로컬 2장", "샘플마다 2장 차이 × 3 = 6장"],
 f="로컬 + 화풍도 322장으로 같습니다. 나머지 샘플 79장(316자리)은 GPT와 로컬이 한 장씩 짝을 이룹니다.", a="573번"),
"en": dict(h="GPT 372, local 322 — why the 50-image gap?", n="{}", r=["GPT", "Local", "Local + style"], k=["Images compared", "Style images", "6 fewer"],
 s=["Style images", "11 styles × 4 characters. These are reference images made only with GPT to show each style, so local is not meant to have them."],
 p=["3 samples with two people", "Nos. 537 · 557 · 573. GPT drew 4 images, changing the lead each time. Local drew only 2, with two characters in each.", "GPT: 4", "Local: 2", "2 fewer per sample × 3 = 6"],
 f="Local + style also has 322. For the other 79 samples (316 slots), GPT and local match one to one.", a="No. 573"),
"ja": dict(h="GPT 372枚、ローカル 322枚 — なぜ50枚違う？", n="{}枚", r=["GPT", "ローカル", "ローカル+画風"], k=["比べる絵", "画風画像", "足りない6枚"],
 s=["画風画像", "スタイル11種 × キャラクター4人。スタイルを伝えるためにGPTだけで作った参考画像です。ローカルにないのが正しい状態です。"],
 p=["2人が登場するサンプル3枚", "537・557・573番です。GPTは主役を替えながら4枚、ローカルは2人ずつまとめて2枚だけ描きました。", "GPT 4枚", "ローカル 2枚", "サンプルごとに2枚差 × 3 = 6枚"],
 f="ローカル+画風も同じ322枚です。残りのサンプル79枚（316か所）は、GPTとローカルが1枚ずつ対応しています。", a="573番"),
"zh": dict(h="GPT 372张，本地 322张——为什么差50张？", n="{}张", r=["GPT", "本地", "本地+画风"], k=["用来比较的图", "画风图像", "少的6张"],
 s=["画风图像", "11种风格 × 4个角色。这是为了说明风格、只用GPT制作的参考图，本地没有是正常的。"],
 p=["有两个人的3张样本", "编号537、557、573。GPT轮流换主角，画了4张；本地把两人画在一起，只画了2张。", "GPT 4张", "本地 2张", "每个样本差2张 × 3 = 6张"],
 f="本地+画风同样是322张。其余79张样本（316个位置）中，GPT与本地都是一张对一张。", a="573号"),
"uz": dict(h="GPT 372 ta, mahalliy 322 ta — nega 50 ta farq bor?", n="{} ta", r=["GPT", "Mahalliy", "Mahalliy + uslub"], k=["Taqqoslanadigan rasmlar", "Uslub rasmlari", "Yetishmagan 6 ta"],
 s=["Uslub rasmlari", "11 uslub × 4 qahramon. Uslubni ko‘rsatish uchun faqat GPT bilan yaratilgan namuna rasmlar. Mahalliyda ular bo‘lmasligi to‘g‘ri."],
 p=["Ikki kishi tasvirlangan 3 ta namuna", "537, 557 va 573-raqamlar. GPT bosh qahramonni almashtirib 4 ta, mahalliy esa ikki kishini birga joylab atigi 2 ta rasm chizgan.", "GPT 4 ta", "Mahalliy 2 ta", "Har namunada 2 ta farq × 3 = 6 ta"],
 f="Mahalliy + uslub ham 322 ta. Qolgan 79 ta namunada (316 o‘rin) GPT va mahalliy rasmlar bittadan mos keladi.", a="573-raqam"),
"ru": dict(h="GPT — 372, локально — 322. Откуда разница в 50?", n="{}", r=["GPT", "Локально", "Локально + стиль"], k=["Сравниваемые рисунки", "Стилевые изображения", "Не хватает 6"],
 s=["Стилевые изображения", "11 стилей × 4 персонажа. Это образцы стиля, созданные только в GPT. В локальном наборе их и не должно быть."],
 p=["3 образца с двумя персонажами", "№ 537, 557 и 573. GPT нарисовал 4 рисунка, меняя главную героиню. Локально сделано только 2, по две героини на каждом.", "GPT: 4", "Локально: 2", "На 2 меньше в каждом × 3 = 6"],
 f="В наборе «локально + стиль» тоже 322. Для остальных 79 образцов (316 позиций) рисунки GPT и локальные соответствуют один к одному.", a="№ 573"),
"vi": dict(h="GPT 372 ảnh, local 322 ảnh — vì sao lệch 50?", n="{} ảnh", r=["GPT", "Local", "Local + phong cách"], k=["Ảnh dùng để so sánh", "Ảnh phong cách", "Thiếu 6 ảnh"],
 s=["Ảnh phong cách", "11 phong cách × 4 nhân vật. Đây là ảnh tham khảo chỉ làm bằng GPT để cho thấy phong cách, nên local không có là đúng."],
 p=["3 mẫu có hai người", "Số 537, 557 và 573. GPT vẽ 4 ảnh, mỗi ảnh đổi nhân vật chính. Local vẽ chung hai người nên chỉ có 2 ảnh.", "GPT 4 ảnh", "Local 2 ảnh", "Mỗi mẫu lệch 2 ảnh × 3 = 6 ảnh"],
 f="Local + phong cách cũng có 322 ảnh. Với 79 mẫu còn lại (316 vị trí), GPT và local khớp nhau từng ảnh một.", a="Số 573"),
}
# 맨 위 표기: 'GPT 372장'을 '328장 + 화풍 이미지 44장'으로 나눠 적는다
BADGE = {"ko": ("372장", "328장 + 화풍 이미지 44장"), "en": ("372 images", "328 images + 44 style images"), "ja": ("372枚", "328枚 + 画風画像 44枚"),
 "zh": ("372张", "328张 + 画风图像 44张"), "uz": ("372 ta", "328 ta + uslub rasmi 44 ta"), "ru": ("372 изображения", "328 изображений + 44 стилевых"), "vi": ("372 ảnh", "328 ảnh + 44 ảnh phong cách")}
CSS = """<style>.cnt{margin:22px 0 14px;padding:20px 22px;background:#fff;border:1px solid var(--line);border-radius:18px;color:var(--fg);line-height:1.55}
.cnt h2{margin:0 0 14px;font-size:21px;line-height:1.35}.cnt p{margin:0}.cnt img{display:block;border-radius:8px;object-fit:cover;object-position:50% 0;background:#eee}
.cnt .q{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:8px 12px;align-items:center;font-size:15px}.cnt .q b{white-space:nowrap}.cnt .q .t{font-size:18px;text-align:right}
.cnt .bar{display:flex;height:34px}.cnt .bar i{display:flex;align-items:center;justify-content:center;color:#fff;font-style:normal;font-weight:700;font-size:15px;min-width:0}
.cnt .g{background:#c2410c;border-radius:8px 0 0 8px}.cnt .y{background:#ffd8a8;color:#7c2d12!important;border-radius:0 8px 8px 0}.cnt .l{background:var(--loc);border-radius:8px 0 0 8px}.cnt .m{background:repeating-linear-gradient(45deg,#e03131 0 3px,#fff 3px 6px);border-radius:0 4px 4px 0}
.cnt .bar .e{background:none}.cnt:lang(ko){word-break:keep-all}
.cnt .lg{display:flex;flex-wrap:wrap;gap:4px 18px;margin:10px 0 16px;font-size:14px}.cnt .lg span{display:inline-flex;align-items:center;gap:6px}.cnt .lg u{display:inline-block;width:14px;height:14px;border-radius:3px;text-decoration:none}.cnt .lg .g2{background:linear-gradient(90deg,#c2410c 50%,var(--loc) 50%)}
.cnt .two{display:grid;grid-template-columns:1fr 1.35fr;gap:14px}.cnt .bx{border-radius:14px;padding:14px 16px;font-size:15px}.cnt .bx.a{background:#fff4e6}.cnt .bx.b{background:#fff0f0}
.cnt .bx h3{margin:0 0 6px;font-size:17px;display:flex;align-items:center;gap:10px}.cnt .bx h3 em{font-style:normal;flex:none;font-size:28px;line-height:1.1;white-space:nowrap}.cnt .a em{color:#c2410c}.cnt .b em{color:#c92a2a}
.cnt .im{display:flex;gap:6px;margin-top:10px}.cnt .im img{flex:1 1 0;min-width:0;width:100%;aspect-ratio:3/4}
.cnt .vs{display:grid;grid-template-columns:2fr 1fr;gap:12px;margin-top:10px}.cnt .vs .im{margin-top:4px}.cnt .vs b{font-size:14px}.cnt .vs .c1{color:#c2410c}.cnt .vs .c2{color:var(--loc)}
.cnt .eq{margin-top:10px;font-weight:700}.cnt .sum{margin:14px 0 8px;text-align:center;font-size:20px;font-weight:700}.cnt .ft{font-size:15px}
@media(max-width:760px){.cnt{padding:16px 14px}.cnt .two{grid-template-columns:minmax(0,1fr)}.cnt .q{gap:6px 8px;font-size:14px}.cnt .q .t{font-size:16px}.cnt .bar i{font-size:13px}}</style>"""


def badge(lang, html):
    a, b = BADGE[lang]
    return html.replace("</b> " + a, "</b> " + b, 1)


def section(lang):
    t = T[lang]
    n = lambda v: t["n"].format(v)
    im = lambda p, a: f'<img src="img/thumb/{p}.webp" alt="{a}">'
    ch = ["haru", "sia", "moa", "teacher"]
    st = "".join(im(f"style/{g}_{c}", f'{t["s"][0]} {g}') for g, c in zip(["G01", "G04", "G08", "G05"], ch))
    gp = "".join(im(f"full/src_573_{c}", f'{t["a"]} GPT') for c in ch)
    lo = "".join(im(f"local/src_573_{c}", f'{t["a"]} {t["r"][1]}') for c in ("haru", "moa"))
    return (f'<!-- count:start -->{CSS}<section class="cnt" id="count"><h2>{t["h"]}</h2>'
        f'<div class="q"><b>{t["r"][0]}</b><div class="bar"><i class="g" style="flex:328">328</i><i class="y" style="flex:44">44</i></div><b class="t">{n(372)}</b>'
        f'<b>{t["r"][1]}</b><div class="bar"><i class="l" style="flex:322">322</i><i class="m" style="flex:6"></i><i class="e" style="flex:44"></i></div><b class="t">{n(322)}</b></div>'
        f'<div class="lg"><span><u class="g2"></u>{t["k"][0]}</span><span><u class="y"></u>{t["k"][1]}</span><span><u class="m"></u>{t["k"][2]}</span></div>'
        f'<div class="two"><div class="bx a"><h3><em>{n(44)}</em>{t["s"][0]}</h3><p>{t["s"][1]}</p><div class="im">{st}</div></div>'
        f'<div class="bx b"><h3><em>{n(6)}</em>{t["p"][0]}</h3><p>{t["p"][1]}</p><div class="vs"><div><b class="c1">{t["p"][2]}</b><div class="im">{gp}</div></div>'
        f'<div><b class="c2">{t["p"][3]}</b><div class="im">{lo}</div></div></div><p class="eq">{t["p"][4]}</p></div></div>'
        f'<p class="sum">44 + 6 = 50 = 372 − 322</p><p class="ft">{t["f"]}</p></section><!-- count:end -->')


if __name__ == "__main__":
    for lang in T:
        p = os.path.join(ROOT, "index.html" if lang == "ko" else f"index.{lang}.html")
        h = open(p, encoding="utf-8", newline="").read()
        h = badge(lang, re.sub(r"<!-- count:start -->.*?<!-- count:end -->\n?", "", h, flags=re.S))
        assert BADGE[lang][1] in h and h.count('<p class="by">') == 1, p
        h = h.replace('<p class="by">', section(lang) + '\n<p class="by">', 1)
        open(p, "w", encoding="utf-8", newline="").write(h)
        print(os.path.basename(p))
