# index*.html 7개 언어판에 표지 아래 다섯 단계, 만화 대시보드(1 방법 · 4 분석 결과), 고르기 안내를 넣고 원래 설명은 펼쳐보기로 감싼다.
#   python3 tools/build_manga.py   (몇 번 돌려도 같다. 첫 화면을 다시 만들었으면 이것도 돌린다)
import os, re
import manga_kit as K
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TXT = {
"s1": ["샘플 82장 읽기", "Read 82 samples", "读 82 张样本", "サンプル82枚を読む", "82 ta namunani o'qish", "Прочитать 82 образца", "Đọc 82 mẫu"],
"s2": ["인물 바꾸기", "Swap the character", "换人物", "人物を替える", "Qahramonni almashtirish", "Сменить героиню", "Đổi nhân vật"],
"s3": ["GPT가 그리기", "GPT draws", "GPT 作画", "GPTが描く", "GPT chizadi", "Рисует GPT", "GPT vẽ"],
"s4": ["로컬이 두 번 그리기", "Local draws twice", "本地画两遍", "ローカルが2回描く", "Lokal ikki marta chizadi", "Локальная модель рисует дважды", "Máy cục bộ vẽ hai lần"],
"s5": ["점수로 견주기", "Compare by score", "用分数比较", "点数で比べる", "Ball bilan solishtirish", "Сравнить по баллам", "So sánh bằng điểm"],
"a1": ["그림 82장에서 포즈와 장면만 옮겨 왔어.", "From 82 pictures we kept only the pose and the scene.", "从 82 张图里只取姿势和场景。", "82枚の絵からポーズと場面だけを写したよ。", "82 ta rasmdan faqat poza va sahnani oldik.", "Из 82 картинок взяли только позу и сцену.", "Từ 82 bức tranh, ta chỉ lấy tư thế và khung cảnh."],
"a2": ["누구를 그릴지는 얼굴 그림으로 알려 줘요!", "A face picture tells the AI who to draw!", "画谁，用脸部图告诉它！", "だれを描くかは顔の絵で伝えます！", "Kimni chizishni yuz rasmi bilan aytamiz!", "Кого рисовать, подсказывает рисунок лица!", "Ảnh khuôn mặt cho biết cần vẽ ai!"],
"a3": ["GPT가 그린 328장을 비교의 기준으로 삼아요!", "The 328 pictures by GPT are our yardstick!", "以 GPT 画的 328 张为比较基准！", "GPTが描いた328枚を比較の基準にします！", "GPT chizgan 328 ta rasm — taqqoslash mezoni!", "328 рисунков GPT — наш эталон!", "328 tấm GPT vẽ là chuẩn để so sánh!"],
"a4": ["로컬은 샘플을 못 봐요. 글과 막대 인형만 받아요.", "The local model cannot see the sample. It gets only text and a stick figure.", "本地模型看不到样本，只收到文字和火柴人。", "ローカルはサンプルを見られません。文と棒人形だけもらいます。", "Lokal model namunani ko'rmaydi: faqat matn va chizma odamcha.", "Локальная модель не видит образец: только текст и фигурку из палочек.", "Máy cục bộ không thấy mẫu, chỉ nhận chữ và hình người que."],
"a5": ["그래서 두 번 그렸어. 한 번은 그냥, 한 번은 스타일 그림도 함께!", "So it drew twice: once as is, and once with a style picture!", "所以画了两遍：一遍直接画，一遍加上风格图！", "だから2回描いたよ。1回はそのまま、もう1回はスタイルの絵も一緒に！", "Shuning uchun ikki marta chizdi: avval oddiy, keyin uslub rasmi bilan!", "Поэтому рисовали дважды: просто так и с картинкой стиля!", "Vì thế vẽ hai lần: một lần như thường, một lần kèm ảnh phong cách!"],
"f0": ["스타일 그림", "Style picture", "风格图", "スタイルの絵", "Uslub rasmi", "Картинка стиля", "Ảnh phong cách"],
"f1": ["로컬", "Local", "本地", "ローカル", "Lokal", "Локально", "Cục bộ"],
"f2": ["로컬 + 스타일", "Local + style", "本地 + 风格", "ローカル + スタイル", "Lokal + uslub", "Локально + стиль", "Cục bộ + phong cách"],
"a6": ["이 그림은 색 점수가 −35점에서 35점으로 올랐어!", "For this picture the color score rose from −35 to 35!", "这张图的色彩分数从 −35 升到 35！", "この絵は色の点数が−35から35に上がったよ！", "Bu rasmda rang bali −35 dan 35 ga ko'tarildi!", "У этого рисунка оценка цвета выросла с −35 до 35!", "Tấm này điểm màu tăng từ −35 lên 35!"],
"m1": ["움직이는 구조도, 실제 입력, 과정 페이지 네 곳", "animated diagram, real inputs and four process pages", "动态结构图、真实输入与四个过程页面", "動く構造図、実際の入力、過程のページ4つ", "harakatli sxema, haqiqiy kirishlar va to'rtta jarayon sahifasi", "анимированная схема, реальные входы и четыре страницы процесса", "sơ đồ động, đầu vào thật và bốn trang quy trình"],
"r1": ["100점은 같은 샘플을 그린 그림만큼, 0점은 다른 샘플을 그린 그림만큼 비슷하다는 뜻이야.", "100 means as alike as a picture of the same sample; 0 means as alike as a picture of another sample.", "100 分＝和画同一样本的图一样像；0 分＝和画别的样本的图一样像。", "100点は同じサンプルを描いた絵ほど、0点は別のサンプルを描いた絵ほど似ているという意味だよ。", "100 — xuddi shu namuna rasmiday o'xshash, 0 — boshqa namuna rasmiday o'xshash.", "100 — похоже, как рисунок того же образца; 0 — как рисунок другого образца.", "100 là giống như tranh cùng mẫu; 0 là giống như tranh của mẫu khác."],
"r2": ["스타일 그림을 주니 색 점수가 올랐어요!", "With a style picture, the color score went up!", "给了风格图，色彩分数上升了！", "スタイルの絵をあげたら色の点数が上がりました！", "Uslub rasmi berilgach, rang bali oshdi!", "С картинкой стиля оценка цвета выросла!", "Có ảnh phong cách, điểm màu tăng lên!"],
"r3": ["구도, 포즈, 배경은 비슷하거나 조금 낮았습니다.", "Layout, pose and background stayed similar or dipped a little.", "构图、姿势、背景差不多或略低。", "構図、ポーズ、背景は同じくらいか少し低めでした。", "Kompozitsiya, poza va fon deyarli bir xil yoki biroz past.", "Композиция, поза и фон — почти так же или чуть ниже.", "Bố cục, tư thế, nền gần như cũ hoặc thấp hơn một chút."],
"q": ["색|구도|포즈|배경", "Color|Layout|Pose|Background", "色彩|构图|姿势|背景", "色|構図|ポーズ|背景", "Rang|Kompozitsiya|Poza|Fon", "Цвет|Композиция|Поза|Фон", "Màu|Bố cục|Tư thế|Nền"],
"r4": ["범인 후보 발견! 글로 옮기다가 카메라 각도가 사라졌어.", "A suspect! The camera angle got lost when the picture became text.", "发现嫌疑！转成文字时，镜头角度不见了。", "原因の候補を発見！ 文に写すときにカメラの角度が消えたよ。", "Gumondor topildi! Matnga o'tkazishda kamera burchagi yo'qolgan.", "Подозреваемый найден! При переводе в текст пропал угол камеры.", "Tìm ra nghi phạm! Góc máy bị mất khi chuyển thành chữ."],
"r4n": ["328개 글 가운데 ‘눈높이’라고 적힌 글", "of 328 texts said “eye level”", "328 段文字中写着“视线高度”的数量", "328件の文のうち「目の高さ」と書かれた数", "328 ta matndan “ko'z balandligi” deb yozilgani", "из 328 текстов с пометкой «уровень глаз»", "trong 328 đoạn chữ ghi “ngang tầm mắt”"],
"r5": ["그리기 전에 글부터 다시 읽어 보면 좋겠네요!", "So it helps to re-read the text before drawing!", "所以作画前最好先重读一遍文字！", "描く前に、まず文を読み直すとよさそうですね！", "Demak, chizishdan oldin matnni qayta o'qish foydali!", "Значит, перед рисованием стоит перечитать текст!", "Vậy nên đọc lại chữ trước khi vẽ!"],
"m4": ["점수표, 읽는 법, 실험 전체 분석", "score table, how to read it and the full analysis", "分数表、读法与完整分析", "点数表、読み方、実験の全分析", "ballar jadvali, o'qish usuli va to'liq tahlil", "таблица баллов, как её читать и полный анализ", "bảng điểm, cách đọc và phân tích đầy đủ"],
"g0": ["아래 단추에서 그림 스타일을 골라 보세요. 스타일별로 그림을 볼 수 있어요!", "Choose an art style with the buttons below and see its pictures!", "请用下面的按钮选择画风，按画风看图！", "下のボタンで絵のスタイルを選んでください。スタイルごとに絵が見られます！", "Pastdagi tugmalardan uslubni tanlang va rasmlarini ko'ring!", "Выберите стиль кнопками ниже и смотрите его рисунки!", "Chọn phong cách bằng các nút bên dưới để xem tranh!"],
"g1": ["스타일 고르기|파스텔 빛부터 캐주얼 톤까지 11가지", "Pick a style|Eleven, from pastel light to casual tones", "选画风|从柔和粉彩到休闲色调，共 11 种", "スタイルを選ぶ|パステルからカジュアルまで11種類", "Uslub tanlang|Pasteldan kundalik ranggacha 11 xil", "Выберите стиль|Одиннадцать: от пастели до повседневного", "Chọn phong cách|11 kiểu, từ phấn nhạt đến thường ngày"],
"g2": ["인물 고르기|네 명 가운데 보고 싶은 사람만", "Pick characters|Show only the ones you want", "选人物|只看想看的人", "人物を選ぶ|4人の中から見たい人だけ", "Qahramonni tanlang|Faqat xohlaganingizni ko'ring", "Выберите героинь|Только тех, кто нужен", "Chọn nhân vật|Chỉ xem người bạn muốn"],
"g3": ["그림 누르기|실제로 쓴 글과 비교 결과가 나와요", "Click a picture|See the real prompt and the comparison", "点击图片|查看真实提示词和比较结果", "絵を押す|実際の文と比較結果が出ます", "Rasmni bosing|Haqiqiy matn va taqqoslash chiqadi", "Нажмите на рисунок|Откроются текст и сравнение", "Bấm vào tranh|Xem câu lệnh thật và kết quả so sánh"],
}
CSS = "<style>" + K.TIDY + """
body .badge{display:block;background:none;color:var(--mute);padding:0;margin:6px 0 0}body .badge b.bg-gpt{color:#c2410c}body .badge b.bg-loc{color:#2b6cb0}body .badge b.bg-st{color:#6741d9}
body .sh{font-size:22px;margin:44px 0 16px;letter-spacing:-.01em}body .sh .no{width:auto;height:auto;background:none;color:#c8553d;font-size:22px;margin-right:10px}
body .say>div{border:0;background:#f6f5f3}body .ep{background:#fff;box-shadow:0 0 0 100vmax #fff}
body nav .tabs:first-child{flex:1 0 100%;gap:0;border-bottom:1px solid var(--line)}body nav .tabs:first-child .tab{border:0;border-bottom:3px solid transparent;border-radius:0;background:none;padding:11px 10px 8px;color:#5c5763}
body nav .tabs:first-child .tab:hover{color:var(--fg);background:#faf9f7}body nav .tabs:first-child .tab.on{color:var(--fg);font-weight:700;border-bottom-color:#c8553d}body nav .tabs:first-child .tab.on .pid{color:#c8553d}
body nav .tab.chr{border-color:transparent;background:none;color:var(--fg);padding:5px 11px}body nav .tab.chr.on{background:#f6f5f3}
@media(max-width:720px){body nav.bar{position:static}body nav .tabs{min-width:0;max-width:100%}body nav .tabs:first-child{flex-wrap:nowrap;overflow-x:auto}body nav .tabs:first-child .tab{flex:none}}
</style>"""
S = "src_577_moa"

def build(lang):
    k = K.Kit(TXT, lang, "img/manga"); t = k.t
    p = f"{ROOT}/index{'' if lang == 'ko' else '.' + lang}.html"; s = K.strip(open(p, encoding="utf-8").read())
    q = t("q").split("|"); O, B, V = "#c2410c", "#2b6cb0", "#6741d9"
    gpt, loc, sty = f"img/thumb/full/{S}.webp", f"img/thumb/local/{S}.webp", f"img/thumb/style_local/{S}.webp"
    m1 = k.board(
        k.pn(1, "", "a1", "doctor_E07", f'<div class="zpr zq2">{k.img("img/guide/src_577.webp", "pt")}{k.img("img/color/src_577.webp", "pt")}</div>'),
        k.pn(2, "", "a2", "moa_E08", '<div class="zpr zq2">' + "".join(k.img(f"img/refs/{c}_face.webp", "sq") for c in ("haru", "sia", "moa", "teacher")) + "</div>"),
        k.pn(3, "", "a3", "jupanbot_E12", f'<div class="zpr" style="max-width:170px">{k.fig(gpt, "GPT", "g")}</div>'),
        k.pn(4, "w5", "a4", "haru_E20", f'<div class="zpr zq2" style="align-items:center">{k.img("img/guide/src_577.webp", "pt")}<div class="zslip"><i>▬▬▬▬</i><i>▬▬▬</i><i>▬▬▬▬▬</i><i>▬▬</i></div></div>'),
        k.pn(5, "w7 f hero", "a5", "doctor_E08", f'<div class="zpr zq3">{k.fig("img/style_s/G04_moa.webp", t("f0"), "s")}{k.fig(loc, t("f1"), "l")}{k.fig(sty, t("f2"), "s")}</div>'),
        k.pn(6, "w12", "a6", "fruitfly_E07", f'<div class="zpr zmix" style="grid-template-columns:repeat(3,minmax(0,130px)) minmax(0,1fr)">{k.fig(gpt, "GPT", "g")}{k.fig(loc, t("f1"), "l")}{k.fig(sty, t("f2"), "s")}<div class="zw">{k.bars([(t("f1"), -35, B), (t("f2"), 35, V)], -50, 50)}</div></div>'))
    m4 = k.board(
        k.pn(1, "w5", "r1", "doctor_E07", '<div class="zpr"><div class="zbig" style="font-size:30px">0 → 100</div></div>'),
        k.pn(2, "w7 f", "r2", "haru_E01", f'<div class="zpr"><span class="zsub">{q[0]}</span>{k.bars([(t("f1"), -3.7, B), (t("f2"), 10.6, V)], -10, 30)}</div>'),
        k.pn(3, "w6", "r3", "sia_E10", f'<div class="zpr">' + "".join(f'<span class="zsub">{n}</span>{k.bars([(t("f1"), a, B), (t("f2"), b, V)], 0, 30)}' for n, a, b in ((q[1], 22.1, 19.2), (q[2], 20.0, 19.8), (q[3], 24.7, 22.8))) + "</div>"),
        k.pn(4, "w6", "r4", "fruitfly_E07", f'<div class="zpr"><div class="zbig">324</div><span class="zsub">{t("r4n")}</span></div>'),
        k.pn(5, "w12 hero", "r5", "moa_E08", f'<div class="zcr" style="padding:0;justify-content:flex-start">{"".join(f"<img src=img/manga/{x}.webp alt={chr(34)}{chr(34)} loading=lazy>" for x in ("haru_E09", "jupanbot_E09", "teacher_E08"))}</div>'))
    s = K.wrap(s, r'(<section class="flw" id="flow">.*?</h2>)(.*?)(</section>)', m1, k.fold("m1"))
    s = K.wrap(s, r'(<section class="res" id="res">.*?</h2>)(.*?)(</section>)', m4, k.fold("m4"))
    s = s.replace('<nav class="bar">', K.mg(f'<div style="max-width:1360px;margin:40px auto 0;padding:0 32px;box-sizing:border-box">{k.guide("moa_E08", "g0", ("g1", "g2", "g3"))}</div>') + '<nav class="bar">', 1)
    s = s.replace("</h1>", "</h1>" + K.mg(K.CSS + CSS + k.steps(["s1", "s2", "s3", "s4", "s5"])), 1)
    open(p, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    for l in K.LANGS: build(l)
    print("만화 대시보드:", " ".join(K.LANGS))
