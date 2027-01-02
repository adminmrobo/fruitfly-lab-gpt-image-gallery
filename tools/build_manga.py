# index*.html 7개 언어판에 표지 아래 다섯 단계, 만화 대시보드(1 방법 · 4 분석 결과), 고르기 안내를 넣고 원래 설명은 펼쳐보기로 감싼다.
# 상세 페이지 process · analysis · structure도 같은 형식이다(build_process · build_analysis · build_structure).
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
"f0": ["스타일 그림", "Style picture", "风格图", "スタイルの絵", "Uslub rasmi", "Картинка стиля", "Ảnh phong cách"],
"f1": ["로컬", "Local", "本地", "ローカル", "Lokal", "Локально", "Cục bộ"],
"f2": ["로컬 + 스타일", "Local + style", "本地 + 风格", "ローカル + スタイル", "Lokal + uslub", "Локально + стиль", "Cục bộ + phong cách"],
"a6": ["같은 장면에 스타일 그림만 더했더니, 색이 GPT 그림에 가까워졌어!", "Same scene, plus one style picture: the colors moved closer to GPT's!", "同一场景，只多给一张风格图，色彩就更接近 GPT 的图了！", "同じ場面にスタイルの絵を足しただけで、色がGPTの絵に近づいたよ！", "Xuddi shu sahnaga faqat uslub rasmi qo'shildi — ranglar GPT rasmiga yaqinlashdi!", "Та же сцена, добавили только картинку стиля, и цвета стали ближе к рисунку GPT!", "Cùng một cảnh, chỉ thêm ảnh phong cách, màu đã gần với tranh GPT hơn!"],
"m0": ["연구실 식구들의 자세한 대화, GPT와 로컬의 장수가 다른 까닭", "the full lab conversation and why GPT and local counts differ", "实验室成员的详细对话，以及 GPT 与本地张数不同的原因", "研究室のくわしい会話と、GPTとローカルの枚数が違う理由", "laboratoriya a'zolarining batafsil suhbati va rasmlar soni nega farq qilishi", "подробный разговор в лаборатории и почему число рисунков различается", "cuộc trò chuyện đầy đủ và lý do số tranh của GPT và máy cục bộ khác nhau"],
"r2b": ["316자리의 평균으로 봐도 색 점수가 올랐어요!", "Averaged over all 316 spots, the color score rose too!", "看 316 处的平均值，色彩分数也上升了！", "316か所の平均で見ても、色の点数が上がりました！", "316 ta o'rinning o'rtachasida ham rang bali oshdi!", "И в среднем по 316 местам оценка цвета выросла!", "Tính trung bình 316 vị trí, điểm màu cũng tăng!"],
"m1": ["움직이는 구조도, 우리가 준 참고 그림, 과정 페이지", "animated diagram, our reference pictures and process pages", "动态结构图、我们提供的参考图与过程页面", "動く構造図、渡した参考の絵、過程のページ", "harakatli sxema, biz bergan namuna rasmlar va jarayon sahifalari", "анимированная схема, наши образцы и страницы процесса", "sơ đồ động, ảnh mẫu đã đưa và các trang quy trình"],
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
"p1": ["그림 한 장이 만들어진 과정을 처음부터 다시 틀어 볼 수 있어.", "You can replay how one picture was made, from start to finish.", "可以从头重播一张图的制作过程。", "絵1枚ができるまでを最初から再生できるよ。", "Bitta rasm qanday yaratilganini boshidan qayta ko'rish mumkin.", "Можно с самого начала посмотреть, как создавался один рисунок.", "Có thể xem lại từ đầu quá trình tạo ra một bức tranh."],
"p2": ["GPT는 샘플 그림을 직접 보고, 로컬은 글과 막대 인형으로 받아요.", "GPT sees the sample itself; the local model gets text and a stick figure.", "GPT 直接看样本，本地模型只收到文字和火柴人。", "GPTはサンプルを直接見て、ローカルは文と棒人形でもらいます。", "GPT namunani o'zi ko'radi, lokal esa matn va chizma odamcha oladi.", "GPT видит сам образец, а локальная модель получает текст и фигурку.", "GPT nhìn thẳng mẫu, còn máy cục bộ nhận chữ và hình người que."],
"p3": ["로컬은 잡음에서 시작해 25번 다듬어요.", "The local model starts from noise and refines it 25 times.", "本地模型从噪点开始，修 25 次。", "ローカルはノイズから始めて25回整えます。", "Lokal model shovqindan boshlab 25 marta sayqallaydi.", "Локальная модель начинает с шума и правит 25 раз.", "Máy cục bộ bắt đầu từ nhiễu và chỉnh 25 lần."],
"p4": ["GPT 속은 공개되지 않았어요. 그래서 모르는 건 모른다고 적었습니다!", "GPT's inside is not public. So we wrote “unknown” where we do not know!", "GPT 内部没有公开。不知道的就写不知道！", "GPTの中は公開されていません。だから分からないことは分からないと書きました！", "GPT ichki tuzilishi ochiq emas. Shuning uchun bilmaganimizni “noma'lum” deb yozdik!", "Устройство GPT не раскрыто. Поэтому о неизвестном так и написали!", "Bên trong GPT không được công khai. Điều gì chưa biết thì ghi là chưa biết!"],
"pg": ["그림을 고르고 ▶ 단추를 누르세요. 그다음은 구경만 하면 돼요!", "Pick a picture and press ▶. Then just watch!", "选一张图，按 ▶，然后看就行！", "絵を選んで▶を押してください。あとは見るだけ！", "Rasmni tanlab ▶ ni bosing. Keyin faqat tomosha qiling!", "Выберите рисунок и нажмите ▶. Дальше просто смотрите!", "Chọn một bức rồi bấm ▶. Sau đó chỉ việc xem!"],
"pg1": ["고르기|샘플 한 장과 인물 한 명", "Pick|One sample and one character", "选择|一张样本和一个人物", "選ぶ|サンプル1枚と人物1人", "Tanlang|Bitta namuna va bitta qahramon", "Выберите|Один образец и одну героиню", "Chọn|Một mẫu và một nhân vật"],
"pg2": ["▶ 누르기|단계가 차례로 켜져요", "Press ▶|The steps light up in order", "按 ▶|各步骤依次亮起", "▶を押す|段階が順番に点きます", "▶ ni bosing|Bosqichlar birma-bir yonadi", "Нажмите ▶|Шаги загораются по очереди", "Bấm ▶|Các bước lần lượt sáng lên"],
"pg3": ["기록 누르기|쉬운 해설이 나와요", "Click a log line|A simple explanation appears", "点击记录|显示简单解说", "記録を押す|やさしい解説が出ます", "Yozuvni bosing|Oddiy izoh chiqadi", "Нажмите на запись|Появится простое пояснение", "Bấm vào dòng ghi|Hiện lời giải thích dễ hiểu"],
"pm": ["이 페이지를 읽는 법과 숫자의 출처", "how to read this page and where the numbers come from", "本页读法与数字来源", "このページの読み方と数字の出典", "sahifani o'qish usuli va raqamlar manbasi", "как читать страницу и откуда числа", "cách đọc trang này và nguồn số liệu"],
"t1": ["길은 셋으로 갈라져요. GPT, 로컬, 그리고 로컬 + 스타일!", "The road splits in three: GPT, local, and local + style!", "路分成三条：GPT、本地、本地 + 风格！", "道は3つに分かれます。GPT、ローカル、ローカル + スタイル！", "Yo'l uchga bo'linadi: GPT, lokal va lokal + uslub!", "Дорога делится на три: GPT, локально и локально + стиль!", "Đường chia làm ba: GPT, cục bộ, và cục bộ + phong cách!"],
"t2": ["같은 자리끼리 나란히 놓고 견줘. 딱 맞게 견줄 수 있는 자리는 316곳이야.", "We compare the same spots side by side. 316 spots match one to one.", "把相同位置并排比较。能一对一比较的有 316 处。", "同じ場所どうしを並べて比べるよ。1対1で比べられるのは316か所。", "Bir xil o'rinlarni yonma-yon solishtiramiz. Aniq mos keladigani 316 ta.", "Сравниваем одинаковые места рядом. Один к одному совпадают 316.", "So sánh các vị trí giống nhau. Có 316 vị trí khớp một đối một."],
"tg": ["아래 구조도에서 ▶ 단추를 누르면 연구실 식구들이 차례로 설명해요!", "Press ▶ in the diagram below and the lab crew explains it step by step!", "按下面结构图的 ▶，实验室成员会依次讲解！", "下の構造図で▶を押すと、研究室のみんなが順番に説明します！", "Pastdagi sxemada ▶ ni bosing, laboratoriya a'zolari navbat bilan tushuntiradi!", "Нажмите ▶ на схеме ниже, и команда лаборатории всё объяснит по шагам!", "Bấm ▶ ở sơ đồ bên dưới, mọi người trong phòng thí nghiệm sẽ giải thích lần lượt!"],
"tm": ["세 길의 자세한 구조도와 낱말 풀이", "detailed diagrams of the three paths and terms", "三条路的详细结构图与名词解释", "3つの道の詳しい構造図と用語", "uch yo'lning batafsil sxemasi va atamalar", "подробные схемы трёх путей и термины", "sơ đồ chi tiết của ba đường và thuật ngữ"],
"h1": ["어떻게 쟀나", "How we measured", "怎么测的", "どう測ったか", "Qanday o'lchadik", "Как мы измеряли", "Đo bằng cách nào"],
"h2": ["무엇이 달라졌나", "What changed", "有什么变化", "何が変わったか", "Nima o'zgardi", "Что изменилось", "Điều gì thay đổi"],
"h3": ["점수가 낮은 까닭", "Why some scores are low", "分数低的原因", "点数が低い理由", "Nega ba'zi ballar past", "Почему некоторые баллы низкие", "Vì sao có điểm thấp"],
"h4": ["기록과 출처", "Records and sources", "记录与出处", "記録と出典", "Yozuvlar va manbalar", "Записи и источники", "Ghi chép và nguồn"],
"n1": ["GPT 그림을 기준으로 두고, 로컬 그림이 얼마나 비슷한지 여섯 가지로 쟀어.", "With the GPT picture as the yardstick, we checked six things.", "以 GPT 的图为基准，从六个方面测相似度。", "GPTの絵を基準に、ローカルの絵がどれだけ似ているかを6つで測ったよ。", "GPT rasmini mezon qilib, lokal rasm qanchalik o'xshashini olti jihatdan o'lchadik.", "Взяли рисунок GPT за эталон и проверили сходство по шести пунктам.", "Lấy tranh GPT làm chuẩn, ta đo độ giống theo sáu mục."],
"n1l": ["색|구도|카메라|포즈|비율|배경", "Color|Layout|Camera|Pose|Proportion|Background", "色彩|构图|镜头|姿势|比例|背景", "色|構図|カメラ|ポーズ|比率|背景", "Rang|Kompozitsiya|Kamera|Poza|Nisbat|Fon", "Цвет|Композиция|Камера|Поза|Пропорции|Фон", "Màu|Bố cục|Máy quay|Tư thế|Tỉ lệ|Nền"],
"n2": ["구도는 두 그림의 사람 자리를 포개 봐요. 많이 겹칠수록 점수가 높아요.", "For layout, we lay one figure over the other. More overlap, higher score.", "构图是把两张图的人物位置叠起来看，重叠越多分越高。", "構図は2枚の人物の位置を重ねます。たくさん重なるほど高得点。", "Kompozitsiyada ikki rasmdagi odam o'rnini ustma-ust qo'yamiz. Qancha ko'p qoplansa, ball shuncha yuqori.", "Для композиции накладываем фигуры друг на друга. Больше совпадение, выше балл.", "Với bố cục, ta chồng vị trí người của hai tranh. Chồng càng nhiều, điểm càng cao."],
"n3": ["포즈는 뼈대 점 17개가 얼마나 가까운지 봐요!", "For pose, we see how close 17 body points are!", "姿势是看 17 个骨架点有多接近！", "ポーズは骨組みの点17個がどれだけ近いかを見ます！", "Pozada 17 ta skelet nuqtasi qanchalik yaqinligiga qaraymiz!", "Для позы смотрим, насколько близки 17 точек скелета!", "Với tư thế, ta xem 17 điểm khung xương gần nhau đến đâu!"],
"n4": ["애니 그림에서는 뼈대 점을 찾기 어려워. 코를 찾은 샘플이 이만큼뿐이야.", "Body points are hard to find in anime pictures. The nose was found in only this many samples.", "动漫图里很难找到骨架点。能找到鼻子的样本只有这么多。", "アニメの絵では骨組みの点を見つけにくい。鼻が見つかったサンプルはこれだけ。", "Anime rasmda skelet nuqtalarini topish qiyin. Burun topilgan namunalar shuncha, xolos.", "В аниме-рисунках точки скелета найти трудно. Нос нашли только в стольких образцах.", "Khó tìm điểm khung xương trong tranh anime. Chỉ ngần này mẫu tìm được mũi."],
"n5": ["옷 길이가 달라진 그림도 있어요. 글에 길이를 안 적은 그림이 이렇게 많았거든요!", "Some clothes changed length. This many texts never mentioned it!", "有些衣服长短变了。没写长度的文字有这么多！", "服の長さが変わった絵もあります。文に長さを書いていないものがこんなに多かったんです！", "Ba'zi kiyimlar uzunligi o'zgargan. Shuncha matnda uzunlik yozilmagan edi!", "На некоторых рисунках изменилась длина одежды. В стольких текстах она не указана!", "Có tranh bị đổi độ dài trang phục. Từng này đoạn chữ không ghi độ dài!"],
"n6": ["로컬이 328자리를 모두 그리는 데 걸린 시간이에요. 저는 안 졸았습니다!", "This is how long the local model took for all 328 spots. I did not doze off!", "这是本地画完全部 328 处的时间。我可没打瞌睡！", "ローカルが328か所すべてを描くのにかかった時間です。私は寝ていません！", "Lokal model 328 o'rinni chizishga shuncha vaqt sarfladi. Men mudramadim!", "Столько времени ушло у локальной модели на все 328 мест. Я не задремал!", "Đây là thời gian máy cục bộ vẽ hết 328 vị trí. Tôi không hề ngủ gật!"],
"r3b": ["카메라, 구도, 포즈, 배경은 비슷하거나 낮아졌습니다.", "Camera, layout, pose and background stayed similar or dropped.", "镜头、构图、姿势、背景差不多或有所下降。", "カメラ、構図、ポーズ、背景は同じくらいか下がりました。", "Kamera, kompozitsiya, poza va fon deyarli bir xil yoki pasaygan.", "Камера, композиция, поза и фон: почти так же или ниже.", "Máy quay, bố cục, tư thế, nền gần như cũ hoặc giảm."],
"hr": ["시간", "hours", "小时", "時間", "soat", "часа", "giờ"],
"nm1": ["실험 설계, 점수 계산법, 움직여 보는 실험 여섯 가지", "experiment design, scoring and six hands-on demos", "实验设计、评分方法与六个互动实验", "実験の設計、点数の計算、動かせる実験6つ", "tajriba dizayni, ball hisobi va oltita amaliy sinov", "план эксперимента, подсчёт баллов и шесть интерактивных опытов", "thiết kế thí nghiệm, cách tính điểm và sáu thử nghiệm tương tác"],
"nm2": ["항목별, 인물별, 스타일별 점수", "scores by item, character and style", "按项目、人物、画风的分数", "項目別、人物別、スタイル別の点数", "jihat, qahramon va uslub bo'yicha ballar", "баллы по пунктам, героиням и стилям", "điểm theo mục, nhân vật và phong cách"],
"nm3": ["포즈, 달라진 점, 신체 비율을 하나씩 살펴본 기록", "a closer look at pose, changes and body proportions", "逐项查看姿势、变化与身体比例", "ポーズ、変わった点、体の比率を一つずつ見た記録", "poza, o'zgarishlar va tana nisbati bo'yicha batafsil", "подробно о позе, изменениях и пропорциях тела", "xem kỹ tư thế, thay đổi và tỉ lệ cơ thể"],
"nm4": ["다시 그린 기록, 시간과 비용, 사라진 정보, 참고 문헌", "redrawn pictures, time and cost, lost information and references", "重画记录、时间与费用、丢失的信息、参考文献", "描き直しの記録、時間と費用、消えた情報、参考文献", "qayta chizilganlar, vaqt va xarajat, yo'qolgan ma'lumot, adabiyotlar", "перерисовки, время и стоимость, потерянные данные, литература", "ghi chép vẽ lại, thời gian và chi phí, thông tin bị mất, tài liệu"],
}
CSS = "<style>" + K.TIDY + """
body .badge{display:block;background:none;color:var(--mute);padding:0;margin:6px 0 0}body .badge b.bg-gpt{color:#c2410c}body .badge b.bg-loc{color:#2b6cb0}body .badge b.bg-st{color:#6741d9}
body .sh{font-size:22px;margin:44px 0 16px;letter-spacing:-.01em}body .sh .no{width:auto;height:auto;background:none;color:#c8553d;font-size:22px;margin-right:10px}
body .say>div{border:0;background:#f6f5f3}body .ep{background:#fff;box-shadow:0 0 0 100vmax #fff}
body nav .tabs:first-child{flex:1 0 100%;gap:0;border-bottom:1px solid var(--line)}body nav .tabs:first-child .tab{border:0;border-bottom:3px solid transparent;border-radius:0;background:none;padding:11px 10px 8px;color:#5c5763}
body nav .tabs:first-child .tab:hover{color:var(--fg);background:#faf9f7}body nav .tabs:first-child .tab.on{color:var(--fg);font-weight:700;border-bottom-color:#c8553d}body nav .tabs:first-child .tab.on .pid{color:#c8553d}
body nav .tab.chr{border-color:transparent;background:none;color:var(--fg);padding:5px 11px}body nav .tab.chr.on{background:#f6f5f3}
/* 도입 이야기의 대화도 만화 장면으로 */
.itr.itr{max-width:1280px;display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:12px;padding:0 32px;box-sizing:border-box}.itr>*{grid-column:span 12}.itr.itr .i-l{grid-column:span 3;min-width:0;margin:0;min-height:250px;border:2px solid #1d1b20;border-radius:6px;background:#fff;display:flex;flex-direction:column;align-items:flex-start;gap:0;overflow:hidden}
.itr.itr .i-l img{order:2;width:auto;height:140px;max-width:80%;object-fit:contain;margin:auto 0 0 8px;border:0;border-radius:0;background:none}.itr.itr .i-k img{margin:auto 8px 0 auto}
.itr.itr .i-l>div{order:1;position:relative;max-width:none;margin:12px 12px 18px;background:#fff;border:2px solid #1d1b20;border-radius:20px;padding:7px 14px 9px;font-weight:600;line-height:1.45;overflow-wrap:anywhere}.itr.itr .i-l:lang(ko){word-break:keep-all}.itr.itr .i-l>div>b{font-size:12.5px;font-weight:700;color:#c8553d}
.itr.itr .i-l>div::before{content:"";position:absolute;left:34px;bottom:-13px;width:18px;height:13px;background:#1d1b20;clip-path:polygon(0 0,100% 0,15% 100%)}.itr.itr .i-k>div::before{left:auto;right:50px;clip-path:polygon(0 0,100% 0,85% 100%)}
.itr .i-s{margin:4px 0;background:#fff;border:2px solid #1d1b20;border-radius:6px}.itr .i-s strong{color:#c8553d}.itr .i-g{justify-self:center;background:#1d1b20;margin:6px 0 0}
body .ep .e-l>div{background:#fff;border:2px solid #1d1b20;border-radius:18px;font-weight:600}.zdb>section.cnt,.zdb>section.rfs,.zdb>section.gpu{max-width:none;padding-left:0;padding-right:0;margin-top:24px}
@media(max-width:1000px){.itr.itr .i-l{grid-column:span 6}}
@media(max-width:640px){.itr.itr{gap:8px;padding:0 16px}.itr.itr .i-l{grid-column:span 12;min-height:0;flex-direction:row;align-items:flex-end}.itr.itr .i-l img{order:1;width:84px;height:auto;max-height:110px;margin:8px 0 0 4px}.itr.itr .i-l>div{order:2;flex:1;min-width:0;margin:10px 10px 12px 12px}.itr.itr .i-l>div::before{left:-11px;right:auto;bottom:14px;width:11px;height:16px;clip-path:polygon(100% 0,100% 100%,0 80%)}}
@media(max-width:720px){body nav.bar{position:static}body nav .tabs{min-width:0;max-width:100%}body nav .tabs:first-child{flex-wrap:nowrap;overflow-x:auto}body nav .tabs:first-child .tab{flex:none}}
</style>"""
S = "src_577_moa"

def quiet(f): return re.sub(r"(</b>)<span>.*?</span>", r"\1", f[0], count=1), f[1]      # 주판봇의 한마디는 첫 띠에만

def build(lang):
    k = K.Kit(TXT, lang, "img/manga"); t = k.t
    p = f"{ROOT}/index{'' if lang == 'ko' else '.' + lang}.html"; s = K.strip(open(p, encoding="utf-8").read())
    q = t("q").split("|"); O, B, V = "#c2410c", "#2b6cb0", "#6741d9"
    gpt, loc, sty = f"img/thumb/full/{S}.webp", f"img/thumb/local/{S}.webp", f"img/thumb/style_local/{S}.webp"
    m1 = k.board(
        k.pn(1, "w6", "a1", "doctor_E07", f'<div class="zpr zq2">{k.img("img/guide/src_577.webp", "pt")}{k.img("img/color/src_577.webp", "pt")}</div>'),
        k.pn(2, "w6", "a2", "moa_E08", '<div class="zpr zq4">' + "".join(k.img(f"img/refs/{c}_face.webp", "sq") for c in ("haru", "sia", "moa", "teacher")) + "</div>"),
        k.pn(3, "w6", "a3", "jupanbot_E12", f'<div class="zpr" style="max-width:170px">{k.fig(gpt, "GPT", "g")}</div>'),
        k.pn(4, "w6", "a4", "haru_E20", f'<div class="zpr zq2" style="align-items:center">{k.img("img/guide/src_577.webp", "pt")}<div class="zslip"><i>▬▬▬▬</i><i>▬▬▬</i><i>▬▬▬▬▬</i><i>▬▬</i></div></div>'))
    m2 = k.board(k.pn(1, "w12 hero", "a6", "fruitfly_E07", f'<div class="zpr zmix" style="grid-template-columns:repeat(4,minmax(0,130px)) minmax(0,1fr)">{k.fig("img/style_s/G04_moa.webp", t("f0"), "s")}{k.fig(loc, t("f1"), "l")}{k.fig(sty, t("f2"), "s")}{k.fig(gpt, "GPT", "g")}<div class="zw"><span class="zsub">{q[0]}</span>{k.bars([(t("f1"), -35, B), (t("f2"), 35, V)], -50, 50)}</div></div>'))
    m4 = k.board(
        k.pn(1, "w5", "r1", "doctor_E07", '<div class="zpr"><div class="zbig" style="font-size:30px">0 → 100</div></div>'),
        k.pn(2, "w7 f", "r2b", "haru_E01", f'<div class="zpr"><span class="zsub">{q[0]}</span>{k.bars([(t("f1"), -3.7, B), (t("f2"), 10.6, V)], -10, 30)}</div>'),
        k.pn(3, "w6", "r3", "sia_E10", f'<div class="zpr">' + "".join(f'<span class="zsub">{n}</span>{k.bars([(t("f1"), a, B), (t("f2"), b, V)], 0, 30)}' for n, a, b in ((q[1], 22.1, 19.2), (q[2], 20.0, 19.8), (q[3], 24.7, 22.8))) + "</div>"),
        k.pn(4, "w6", "r4", "fruitfly_E07", f'<div class="zpr"><div class="zbig">324</div><span class="zsub">{t("r4n")}</span></div>'),
        k.pn(5, "w12 hero", "r5", "moa_E08", f'<div class="zcr" style="padding:0;justify-content:flex-start">{"".join(f"<img src=img/manga/{x}.webp alt={chr(34)}{chr(34)} loading=lazy>" for x in ("haru_E09", "jupanbot_E09", "teacher_E08"))}</div>'))
    # 차례: 도입 이야기 → 1 이 갤러리가 하는 일 → 2 ref와 스타일 → 3 나온 그림 → 4 결과. 딸린 설명은 각 번호의 펼쳐보기 안으로 모은다
    def cut(pat):
        nonlocal s
        m = re.search(pat, s, re.S); assert m, (p, pat); s = s[:m.start()] + s[m.end():]; return m[0].strip()
    cnt, refs, gpu = cut(r'<!-- count:start -->.*?<!-- count:end -->\n?'), cut(r'<section class="rfs" id="refs">.*?</section>\n?'), cut(r'<section class="gpu">.*?</section>\n?')
    lab, flow = cut(r'<section class="lab" id="lab">.*?</section>\n?'), cut(r'<section class="flw" id="flow">.*?</section>\n?')
    no = lambda x, n: re.sub(r'(<span class="no">)\d(</span>)', rf"\g<1>{n}\2", x, count=1)
    def box(x, n, what, board, more, first=False):
        m = re.fullmatch(r'(<section.*?</h2>)(.*)(</section>)', no(x, n), re.S); f = k.fold(what); f = f if first else quiet(f)
        return m[1] + K.mg(board) + f[0] + m[2].strip() + "\n" + "\n".join(more) + f[1] + m[3] + "\n"
    i = s.index('<section class="exs"')
    s = s[:i] + box(lab, 1, "m0", m1, [cnt], True) + box(flow, 2, "m1", m2, [refs, gpu]) + s[i:]
    s = K.wrap(s, r'(<section class="res" id="res">.*?</h2>)(.*?)(</section>)', m4, quiet(k.fold("m4")))
    s = re.sub(r'(<a class="i-g" href=")#flow"', r'\1#lab"', s)
    s = re.sub(r'img/intro/((?:haru|sia|moa|teacher|doctor|jupanbot|fruitfly|x3)_)e(\d\d)\.webp', r"img/manga/\1E\2.webp", s)
    s = s.replace('<nav class="bar">', K.mg(f'<div style="max-width:1360px;margin:40px auto 0;padding:0 32px;box-sizing:border-box">{k.guide("moa_E08", "g0", ("g1", "g2", "g3"))}</div>') + '<nav class="bar">', 1)
    s = s.replace("</h1>", "</h1>" + K.mg(K.CSS + CSS + k.steps(["s1", "s2", "s3", "s4", "s5"])), 1)
    open(p, "w", encoding="utf-8").write(s)

SUB = """<style>html:root{--bg:#fff;--line:#e7e5e1}body{background:#fff}.zd>summary{color:#1d1b20}.zd .zdb>section.s{border:0;padding-top:14px}.zgt{font-size:24px;margin:44px 0 6px;letter-spacing:-.01em}body.embed .zsh,body.efull .zsh{display:none}.zdb .dgw{margin-top:0}.ztc{width:auto;height:170px;max-width:100%;object-fit:contain;display:inline-block;vertical-align:bottom}.zr4{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 28px}@media(max-width:640px){.zr4.zr4{grid-template-columns:minmax(0,1fr)}}</style><script>/* 첫 화면에서 특정 부분으로 바로 온 사람에게는 만화를 접어 둔다. 메뉴로 펼쳐보기 안을 찾아가면 먼저 펼친다 */document.addEventListener("DOMContentLoaded",function(){if(/[?&](part|embed)=/.test(location.search))document.querySelectorAll(".zsh").forEach(function(e){e.hidden=true});go(location.hash)});function go(h){var t=/^#[a-z]\\w*$/i.test(h)&&document.getElementById(h.slice(1)),d=t&&t.closest("details.zd");if(d){d.open=true;t.scrollIntoView()}}addEventListener("click",function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(a)go(a.hash)});</script>"""
GPT, LOC, STY = f"img/thumb/full/{S}.webp", f"img/thumb/local/{S}.webp", f"img/thumb/style_local/{S}.webp"

def page(name, lang):
    p = f"{ROOT}/{name}{'' if lang == 'ko' else '.' + lang}.html"
    return p, K.strip(open(p, encoding="utf-8").read()), K.Kit(TXT, lang, "img/manga")
def save(p, s): open(p, "w", encoding="utf-8").write(s)
def put(s, mark, x, after=False):
    assert mark in s, mark
    return s.replace(mark, mark + K.mg(x) if after else K.mg(x) + mark, 1)
def three(k): return f'<div class="zpr zq3">{k.fig(GPT, "GPT", "g")}{k.fig(LOC, k.t("f1"), "l")}{k.fig(STY, k.t("f2"), "s")}</div>'

def build_process(lang):
    p, s, k = page("process", lang)
    b = k.board(k.pn(1, "", "p1", "doctor_E07", f'<div class="zpr" style="max-width:170px">{k.fig(LOC, k.t("f1"), "l")}</div>'),
        k.pn(2, "w7 f", "p2", "haru_E20", f'<div class="zpr zq3" style="align-items:center">{k.fig(GPT, "GPT", "g")}{k.img("img/guide/src_577.webp", "pt")}<div class="zslip"><i>▬▬▬▬</i><i>▬▬▬</i><i>▬▬▬▬▬</i></div></div>').replace("zpn w7", "zpn w8"),
        k.pn(3, "w6", "p3", "teacher_E07", '<div class="zpr"><div class="zbig">× 25</div></div>'),
        k.pn(4, "w6", "p4", "jupanbot_E09", '<div class="zpr"><div class="zbig">GPT ?</div></div>'))
    s = put(s, '<div class="ctl">', K.CSS + SUB + "<style>.zpn.w8{grid-column:span 8}@media(max-width:1000px){.zpn.w8{grid-column:span 12}.zmg>.zpn:first-child{grid-column:span 12}}</style>" + f'<div class="wrap zsh">{b}{k.guide("moa_E08", "pg", ("pg1", "pg2", "pg3"))}</div>')
    m = re.search(r'<div class="box notesbox".*?</ul></div>', s, re.S); f = k.fold("pm")
    save(p, s[:m.start()] + f[0].replace('class="zd"', 'class="zd zsh"') + m[0] + f[1] + s[m.end():])

def build_structure(lang):
    p, s, k = page("structure", lang)
    b = k.board(k.pn(1, "", "a1", "doctor_E07", f'<div class="zpr zq2">{k.img("img/guide/src_577.webp", "pt")}{k.img("img/color/src_577.webp", "pt")}</div>'),
        k.pn(2, "", "t1", "haru_E01", three(k)), k.pn(3, "f", "t2", "fruitfly_E07", '<div class="zpr"><div class="zbig">316</div><span class="zsub">/ 328</span></div>'))
    s = put(s, '<section class="dgs">', K.CSS + SUB + b + f'<div class="zlg"><img src="img/manga/moa_E08.webp" alt=""><div><div class="zbb">{k.t("tg")}</div></div></div>', True)
    save(p, K.wrap(s, r'(</script></div>\s*)(<div class="dgw">.*?</ul>)(</section>)', "", k.fold("tm")))

def build_analysis(lang):
    p, s, k = page("analysis", lang); t = k.t; q, n6 = t("q").split("|"), t("n1l").split("|"); B, V = "#2b6cb0", "#6741d9"
    row = lambda nm, a, b: f'<span class="zsub">{nm}</span>' + k.bars([(t("f1"), a, B), (t("f2"), b, V)], -10, 60)
    box = '<svg viewBox="0 0 120 130" style="width:100%;max-width:170px" aria-hidden="true"><rect x="28" y="10" width="62" height="100" fill="#8fc7a0"/><rect x="12" y="10" width="78" height="112" fill="none" stroke="#c2410c" stroke-width="4"/><rect x="28" y="4" width="78" height="106" fill="none" stroke="#6741d9" stroke-width="4"/></svg>'
    groups = [("flow", "res", "h1", "nm1", k.board(
            k.pn(1, "", "n1", "doctor_E07", '<div class="zpr">' + k.slip(*n6) + "</div>"), k.pn(2, "", "n2", "teacher_E07", f'<div class="zpr">{box}</div>'),
            k.pn(3, "f", "n3", "haru_E01", f'<div class="zpr" style="max-width:170px">{k.img("img/guide/src_577.webp", "pt")}</div>'))),
        ("res", "pose", "h2", "nm2", k.board(
            k.pn(1, "w5", "r1", "doctor_E08", '<div class="zpr"><div class="zbig" style="font-size:28px">0 → 100</div></div>'),
            k.pn(2, "w7 f", "r2", "haru_E01", f'<div class="zpr">{row(q[0], -7.0, 10.5)}</div>'),
            k.pn(3, "w12", "r3b", "sia_E10", '<div class="zpr zr4">' + "".join(f"<div>{row(*x)}</div>" for x in ((n6[2], 54.3, 47.2), (q[1], 24.8, 20.0), (q[2], 10.1, 9.0), (q[3], 37.5, 32.4))) + "</div>"))),
        ("pose", "fail", "h3", "nm3", k.board(
            k.pn(1, "", "r4", "fruitfly_E07", f'<div class="zpr"><div class="zbig">324</div><span class="zsub">{t("r4n")}</span></div>'),
            k.pn(2, "", "n4", "doctor_E12", '<div class="zpr"><div class="zbig">29</div><span class="zsub">/ 82</span></div>'),
            k.pn(3, "f", "n5", "haru_E04", '<div class="zpr"><div class="zbig">280</div><span class="zsub">/ 328</span></div>'))),
        ("fail", None, "h4", "nm4", k.board(
            k.pn(1, "w6", "n6", "jupanbot_E12", f'<div class="zpr"><div class="zbig">{k.dec(7.6)}</div><span class="zsub">{t("hr")}</span></div>'),
            k.pn(2, "w6 hero", "r5", "moa_E08", f'<div style="flex:1;align-self:flex-end;text-align:right">{k.img("img/manga/teacher_E08.webp", "ztc")}</div>')))]
    for i, (a, z, h, what, b) in enumerate(groups):
        x = s.index(f'<section class="s" id="{a}">'); y = s.index(f'<section class="s" id="{z}">' if z else "<footer>", x)
        f = k.fold(what); f = f if i == 0 else quiet(f)
        s = s[:x] + K.mg(f'<h2 class="zgt">{t(h)}</h2>{b}') + f[0] + s[x:y] + f[1] + s[y:]
    save(p, put(s, '<nav class="toc">', K.CSS + SUB))

if __name__ == "__main__":
    for l in K.LANGS: build(l); build_process(l); build_structure(l); build_analysis(l)
    print("만화 대시보드:", " ".join(K.LANGS))
