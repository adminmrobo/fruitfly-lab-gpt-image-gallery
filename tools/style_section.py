"""첫 화면의 '그림 스타일 11가지' 부분을 만들고 7개 언어 페이지에 넣는다. 실루엣은 옅게 하고 색 띠를 살린다."""
import json, os, re, html
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda *p: os.path.join(R, *p); E = html.escape
G = json.load(open(J("data/style_groups.json"), encoding="utf-8"))["groups"]; WHO = ["haru", "sia", "moa", "teacher"]
F = {  # 스타일 카드(GPT가 적음)를 줄여 옮긴 특징: 선, 명암, 빛, 배경
"ko": """가늘고 옅은 선|부드러운 파스텔 그림자|밝고 고르게 퍼진 빛|흰색이나 옅은 단순 배경
가늘고 깔끔한 선|경계가 또렷한 두 단계 그림자|스튜디오처럼 밝은 빛|거의 흰 바탕
면에 섞이는 옅은 선|실사처럼 매끈한 입체 명암|창가나 실내의 따뜻한 빛, 광택|세밀한 실내와 흐린 먼 곳
따뜻한 색의 가는 선|붉은색과 갈색이 겹친 그림자|금빛 전구와 둥근 빛망울|장식과 전구가 있는 축제
또렷하고 가는 선|하늘색 그림자|강하고 맑은 햇빛|새파란 하늘과 구름
차가운 색의 가는 선|청회색 그림자|겨울 햇빛이나 찬 밤빛|눈 오는 거리나 차가운 건물
세밀하고 부드러운 선|회화처럼 겹친 갈색 명암|방향이 있는 바깥 빛|건물과 나무가 겹친 거리
장식까지 정밀한 선|검푸른 짙은 그림자|극적인 빛과 금속 광택|고딕풍이나 어두운 환상 공간
가늘고 섬세한 선|부드러운 입체 명암|잎 사이로 드는 햇살|꽃과 잎이 많은 정원
굵기가 분명한 깔끔한 윤곽선|층이 또렷한 셀 그림자|대비가 분명한 빛|읽기 쉬운 색면 배경
절제된 옅은 선|낮은 톤의 부드러운 명암|은은한 자연광|조용한 일상 공간""",
"en": """thin, pale lines|soft pastel shadows|bright, evenly spread light|white or pale, simple backgrounds
thin, clean lines|two-step shadows with crisp edges|bright, studio-like light|almost white backgrounds
pale lines that melt into the surface|smooth, near-real modeling|warm window or indoor light, gloss|detailed rooms with a soft distance
thin lines in warm colors|layered red and brown shadows|golden bulbs and round light spots|festive scenes with ornaments and bulbs
crisp, thin lines|sky-blue shadows|strong, clear sunlight|vivid blue sky and clouds
thin lines in cool colors|blue-gray shadows|winter sun or cold night light|snowy streets or cool buildings
detailed, soft lines|painterly, layered brown shading|directional outdoor light|streets layered with buildings and trees
precise lines, down to the ornaments|deep blue-black shadows|dramatic light and metallic shine|gothic or dark fantasy spaces
thin, delicate lines|soft, rounded shading|sunlight through leaves|gardens full of flowers and leaves
clean outlines of clear thickness|cel shadows in distinct layers|light with clear contrast|easy-to-read blocks of color
restrained, pale lines|soft, low-key shading|gentle natural light|quiet everyday places""",
"ja": """細く淡い線|やわらかなパステルの影|明るく均一に広がる光|白か淡いシンプルな背景
細くすっきりした線|境目のはっきりした二段階の影|スタジオのように明るい光|ほぼ白い背景
面になじむ淡い線|実写のようになめらかな立体の陰影|窓辺や室内の暖かい光、つや|細かな室内とぼけた遠景
暖かい色の細い線|赤と茶が重なる影|金色の電球と丸い光の粒|飾りと電球のあるお祭り
はっきりした細い線|空色の影|強く澄んだ日差し|真っ青な空と雲
冷たい色の細い線|青灰色の影|冬の日差しや冷たい夜の光|雪の街や冷たい色の建物
細かくやわらかな線|絵画のように重なる茶色の陰影|向きのある屋外の光|建物と木が重なる街
飾りまで精密な線|青黒く深い影|劇的な光と金属のつや|ゴシック風や暗い幻想の空間
細く繊細な線|やわらかな立体の陰影|葉の間から差す日差し|花と葉の多い庭
太さのはっきりしたきれいな輪郭線|層のはっきりしたセルの影|明暗のはっきりした光|読み取りやすい色面の背景
控えめな淡い線|低いトーンのやわらかな陰影|ほのかな自然光|静かな日常の場所""",
"zh": """纤细浅淡的线条|柔和的粉彩阴影|明亮均匀的光|白色或浅色的简单背景
纤细干净的线条|边界分明的两级阴影|像影棚一样明亮的光|几乎全白的背景
融入色面的浅淡线条|接近写实的平滑立体明暗|窗边或室内的暖光与光泽|细致的室内与虚化的远处
暖色的细线|红色与棕色叠加的阴影|金色灯泡与圆形光斑|有装饰和灯泡的节日场景
清晰的细线|天蓝色阴影|强烈明净的阳光|湛蓝的天空与云
冷色的细线|青灰色阴影|冬日阳光或清冷夜光|雪中街道或冷色建筑
细密柔和的线条|如绘画般叠加的棕色明暗|有方向的户外光|建筑与树木层叠的街道
连装饰都很精细的线条|深沉的蓝黑阴影|戏剧性的光与金属光泽|哥特风或昏暗的奇幻空间
纤细精致的线条|柔和的立体明暗|树叶间洒下的阳光|花叶繁茂的庭院
粗细分明的干净轮廓线|层次分明的赛璐璐阴影|对比分明的光|易于辨认的色块背景
克制浅淡的线条|低调柔和的明暗|淡淡的自然光|安静的日常空间""",
"ru": """тонкие бледные линии|мягкие пастельные тени|яркий ровный свет|белый или бледный простой фон
тонкие чистые линии|двухступенчатые тени с чёткими краями|яркий свет, как в студии|почти белый фон
бледные линии, сливающиеся с формой|гладкая, почти реалистичная светотень|тёплый свет от окна или в комнате, блеск|детальный интерьер и размытая даль
тонкие линии тёплых цветов|наложенные красные и коричневые тени|золотые лампочки и круглые блики|праздник с украшениями и лампочками
чёткие тонкие линии|голубые тени|сильный ясный солнечный свет|ярко-синее небо и облака
тонкие линии холодных цветов|серо-синие тени|зимнее солнце или холодный ночной свет|снежные улицы или холодные здания
подробные мягкие линии|живописная коричневая светотень|направленный уличный свет|улицы со зданиями и деревьями
точные линии вплоть до украшений|глубокие сине-чёрные тени|драматичный свет и блеск металла|готика или тёмное фэнтези
тонкие изящные линии|мягкая объёмная светотень|солнце сквозь листву|сад с цветами и листвой
чистые контуры заметной толщины|тени с чёткими слоями|контрастный свет|фон из легко читаемых цветовых пятен
сдержанные бледные линии|мягкая приглушённая светотень|мягкий естественный свет|тихие повседневные места""",
"uz": """ingichka, och chiziqlar|yumshoq pastel soyalar|yorqin, bir tekis yorugʻlik|oq yoki och, sodda fon
ingichka, toza chiziqlar|chegarasi aniq ikki bosqichli soya|studiyadagidek yorqin yorugʻlik|deyarli oq fon
yuzaga singib ketgan och chiziqlar|realga yaqin silliq hajmli soya|deraza yoki xona ichidagi iliq yorugʻlik, yaltirash|batafsil xona va xira uzoqlik
iliq rangli ingichka chiziqlar|qizil va jigarrang ustma-ust soyalar|oltinrang chiroqlar va dumaloq nurlar|bezak va chiroqli bayram
aniq, ingichka chiziqlar|havorang soyalar|kuchli, tiniq quyosh nuri|moviy osmon va bulutlar
sovuq rangli ingichka chiziqlar|koʻkimtir-kulrang soyalar|qishki quyosh yoki sovuq tungi yorugʻlik|qorli koʻcha yoki sovuq rangli binolar
batafsil, yumshoq chiziqlar|rasmdagidek qatlamli jigarrang soya|yoʻnalishli tashqi yorugʻlik|bino va daraxtlar qatlamlangan koʻcha
bezaklargacha aniq chiziqlar|toʻq koʻk-qora soyalar|dramatik yorugʻlik va metall yaltirashi|gotik yoki qorongʻi fantaziya makoni
ingichka, nafis chiziqlar|yumshoq hajmli soya|barglar orasidan tushgan quyosh|gul va barglarga boy bogʻ
qalinligi aniq, toza kontur|qatlamlari aniq sel soyalar|kontrasti aniq yorugʻlik|oson oʻqiladigan rang yuzalari
vazmin, och chiziqlar|past ohangli yumshoq soya|mayin tabiiy yorugʻlik|sokin kundalik joylar""",
"vi": """nét mảnh, nhạt|bóng pastel mềm|ánh sáng tươi, trải đều|nền trắng hoặc nhạt, đơn giản
nét mảnh, sạch|bóng hai bậc có ranh giới rõ|ánh sáng rõ như trong phòng chụp|nền gần như trắng
nét nhạt hòa vào bề mặt|khối sáng tối mịn gần như thật|ánh sáng ấm bên cửa sổ hoặc trong nhà, có độ bóng|nội thất chi tiết và phía xa mờ
nét mảnh màu ấm|bóng đỏ và nâu chồng lên nhau|đèn vàng và đốm sáng tròn|lễ hội có đồ trang trí và đèn
nét mảnh, rõ|bóng xanh da trời|nắng mạnh và trong|trời xanh thẳm và mây
nét mảnh màu lạnh|bóng xám xanh|nắng mùa đông hoặc ánh đêm lạnh|phố tuyết hoặc tòa nhà màu lạnh
nét chi tiết, mềm|sáng tối nâu chồng lớp như tranh vẽ|ánh sáng ngoài trời có hướng|phố có nhà và cây chồng lớp
nét chính xác đến từng họa tiết|bóng xanh đen sâu|ánh sáng kịch tính và ánh kim loại|không gian gothic hoặc giả tưởng tối
nét mảnh, tinh tế|sáng tối mềm, có khối|nắng xuyên qua lá|khu vườn nhiều hoa và lá
đường viền sạch, độ dày rõ|bóng cel phân lớp rõ|ánh sáng tương phản rõ|nền mảng màu dễ đọc
nét nhạt, tiết chế|sáng tối mềm, tông trầm|ánh sáng tự nhiên dịu|không gian thường ngày yên tĩnh"""}
F = {l: [r.split("|") for r in t.split("\n")] for l, t in F.items()}
# 제목, 첫 문장, 둘째 문장, 둘째 제목, 끝 문장, [선·명암·빛·배경], 대표색, [채도·밝기·대비], 샘플의 색, 네 캐릭터, 그림 설명
T = {
"ko": ("그림 스타일 11가지", "같은 캐릭터가 같은 옷과 비슷한 자세로 서 있습니다. 달라지는 것은 <b>그림 스타일</b>, 곧 선, 명암, 빛, 색, 배경입니다.", "실사풍 작화 샘플 82장의 색을 재고 그림을 보면서 작업자가 11가지로 나눴습니다. 포즈로 나눈 것이 아닙니다. 아래 그림은 스타일마다 GPT가 만든 화풍 이미지이고, 샘플은 싣지 않습니다. 이 사이트의 '카테고리'는 이 그림 스타일 하나를 뜻합니다.", "스타일마다 무엇이 다른가", "나눈 뒤에 기준을 미리 정해 확인해 보니, 같은 스타일끼리는 배경과 소품이 무작위보다 비슷했습니다. 포즈와 구도에서는 그런 차이가 확인되지 않았습니다. 선, 명암, 빛, 배경 설명은 GPT가 적은 화풍 카드를 줄여 옮긴 것입니다. 샘플 번호를 누르면 구조 분해로 갑니다.", ["선", "명암", "빛", "배경"], "대표색", ["채도", "밝기", "대비"], "이 스타일로 나눈 샘플의 색", ["하루", "시아", "모아", "작화선생"], "{s} 스타일로 그린 {c}"),
"en": ("11 drawing styles", "The same character stands in the same clothes and a similar pose. What changes is the <b>drawing style</b>: line, shading, light, color and background.", "The worker sorted the 82 realistic style samples into 11 styles by measuring their colors and looking at the pictures. They were not sorted by pose. The pictures below are the style images GPT made for each style; the samples are not shown. On this site, a “category” means one of these drawing styles.", "How the styles differ", "We then checked the grouping against criteria fixed in advance. Backgrounds and props were more alike within a style than at random. No such difference was confirmed for pose or composition. The notes on line, shading, light and background are shortened from the style cards GPT wrote. Click a sample number to see its structure breakdown.", ["Line", "Shading", "Light", "Background"], "Main colors", ["Saturation", "Brightness", "Contrast"], "Colors of the samples in this style", ["Haru", "Sia", "Moa", "Art Teacher"], "{c} drawn in the style “{s}”"),
"ja": ("絵のスタイル11種類", "同じキャラクターが同じ服と似た姿勢で立っています。変わるのは<b>絵のスタイル</b>、つまり線、陰影、光、色、背景です。", "実写風の作画サンプル82枚の色を測り、絵を見ながら作業者が11種類に分けました。ポーズで分けたものではありません。下の絵はスタイルごとにGPTが作った画風画像で、サンプルは載せていません。このサイトの「カテゴリ」は、この絵のスタイル一つを指します。", "スタイルごとに何が違うか", "分けた後、基準を先に決めて確かめると、同じスタイル同士では背景と小物が無作為より似ていました。ポーズと構図では、そのような差は確認されませんでした。線、陰影、光、背景の説明は、GPTが書いた画風カードを短くしたものです。サンプル番号を押すと構造の分解へ移ります。", ["線", "陰影", "光", "背景"], "代表色", ["彩度", "明るさ", "対比"], "このスタイルに分けたサンプルの色", ["ハル", "シア", "モア", "作画先生"], "「{s}」のスタイルで描いた{c}"),
"zh": ("11 种绘画风格", "同一角色穿着同样的衣服、以相近的姿势站立。变化的是<b>绘画风格</b>，也就是线条、明暗、光、颜色和背景。", "作业者测量了 82 张写实风作画样本的颜色，并边看图边分成 11 种。并不是按姿势分的。下面的图是 GPT 为每种风格制作的画风图，不展示样本。本站所说的“类别”，指的就是其中一种绘画风格。", "各种风格有什么不同", "分好之后，我们按预先定好的标准做了验证：同一风格的图，背景和道具比随机更相似；姿势和构图则没有确认到这种差异。线条、明暗、光和背景的说明，缩写自 GPT 写的画风卡。点击样本编号可查看结构分解。", ["线条", "明暗", "光", "背景"], "代表色", ["饱和度", "亮度", "对比度"], "归入这种风格的样本的颜色", ["Haru", "西娅", "茉雅", "作画老师"], "以“{s}”风格绘制的{c}"),
"ru": ("11 стилей рисунка", "Один и тот же персонаж стоит в той же одежде и в похожей позе. Меняется <b>стиль рисунка</b>: линия, светотень, свет, цвет и фон.", "Исполнитель измерил цвета 82 образцов в реалистичной манере и, глядя на картинки, разделил их на 11 стилей. Это деление не по позе. Ниже показаны картинки стиля, которые GPT сделал для каждого стиля; сами образцы не показаны. «Категория» на этом сайте означает один из этих стилей рисунка.", "Чем отличаются стили", "Затем мы проверили деление по заранее заданным критериям. Внутри одного стиля фон и реквизит похожи сильнее, чем при случайном делении. Для позы и композиции такой разницы не подтвердилось. Описания линии, светотени, света и фона сокращены из карточек стиля, которые написал GPT. Нажмите на номер образца, чтобы открыть разбор структуры.", ["Линия", "Светотень", "Свет", "Фон"], "Основные цвета", ["Насыщ.", "Яркость", "Контраст"], "Цвета образцов этого стиля", ["Хару", "Сия", "Моа", "Учительница рисования"], "{c}, стиль «{s}»"),
"uz": ("11 ta chizish uslubi", "Bitta personaj bir xil kiyimda va oʻxshash holatda turibdi. Oʻzgaradigani — <b>chizish uslubi</b>, yaʼni chiziq, soya, yorugʻlik, rang va fon.", "Ijrochi 82 ta fotorealistik badiiy namunaning rangini oʻlchab va rasmlarga qarab, ularni 11 uslubga ajratdi. Ular poza boʻyicha ajratilmagan. Quyidagi rasmlar GPT har bir uslub uchun yaratgan uslub tasvirlari; namunalarning oʻzi koʻrsatilmaydi. Bu saytdagi “kategoriya” shu chizish uslublaridan birini bildiradi.", "Uslublar nimasi bilan farq qiladi", "Ajratgandan keyin oldindan belgilangan mezonlar bilan tekshirdik. Bir uslub ichida fon va buyumlar tasodifiydan koʻra oʻxshashroq chiqdi. Poza va kompozitsiyada bunday farq tasdiqlanmadi. Chiziq, soya, yorugʻlik va fon izohlari GPT yozgan uslub kartalaridan qisqartirib olingan. Namuna raqamini bossangiz, tuzilma tahlili ochiladi.", ["Chiziq", "Soya", "Yorugʻlik", "Fon"], "Asosiy ranglar", ["Toʻyinganlik", "Yorqinlik", "Kontrast"], "Shu uslubdagi namunalar rangi", ["Haru", "Sia", "Moa", "Rassom ustoz"], "“{s}” uslubida chizilgan {c}"),
"vi": ("11 phong cách vẽ", "Cùng một nhân vật đứng với cùng bộ đồ và tư thế gần giống nhau. Điều thay đổi là <b>phong cách vẽ</b>: nét, sáng tối, ánh sáng, màu và nền.", "Người thực hiện đo màu của 82 mẫu tranh phong cách thực tế, xem từng tranh rồi chia thành 11 phong cách. Đây không phải là cách chia theo tư thế. Các hình dưới đây là ảnh phong cách do GPT tạo cho từng phong cách; tranh mẫu không được đăng. Trên trang này, “danh mục” nghĩa là một trong các phong cách vẽ này.", "Các phong cách khác nhau ở đâu", "Sau khi chia, chúng tôi kiểm chứng theo tiêu chí đặt trước. Trong cùng một phong cách, nền và đạo cụ giống nhau hơn so với chia ngẫu nhiên. Với tư thế và bố cục, chưa xác nhận được khác biệt như vậy. Phần mô tả nét, sáng tối, ánh sáng và nền được rút gọn từ thẻ phong cách do GPT viết. Bấm số mẫu để xem phân tích cấu trúc.", ["Nét", "Sáng tối", "Ánh sáng", "Nền"], "Màu chính", ["Bão hòa", "Độ sáng", "Tương phản"], "Màu của các mẫu thuộc phong cách này", ["Haru", "Sia", "Moa", "Cô giáo vẽ"], "{c} vẽ theo phong cách “{s}”")}
CSS = """<style>.gst{max-width:1280px;margin:22px auto 10px;padding:0 16px;font-size:15px;line-height:1.6}.gst h2{font-size:22px;margin:0 0 6px;line-height:1.35}.gst h3{font-size:18px;margin:26px 0 8px}.gst h4{font-size:16px;margin:0 0 5px;line-height:1.35}.gst h4 a{color:inherit;text-decoration:none}.gst h4 small,.gst .s1 small{color:#666;font-weight:400;font-size:12px}.gst>p{margin:6px 0;max-width:860px}.gst .nb{font-size:14px;color:#55505a}.gst .gb{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.gst button{font:inherit;border:1px solid #cfcac4;background:#fff;color:#1d1b20;border-radius:99px;padding:6px 15px;min-height:40px;cursor:pointer}.gst button[aria-pressed=true]{background:#1d1b20;color:#fff}.gst [hidden]{display:none!important}.gst a:focus-visible,.gst button:focus-visible{outline:3px solid #74b0e8;outline-offset:2px}.gst .st{display:grid;grid-template-columns:repeat(11,minmax(0,1fr));gap:8px}.gst .s1{color:inherit;text-decoration:none;min-width:0}.gst .s1 img{width:100%;height:auto;aspect-ratio:2/3;object-fit:cover;border-radius:8px;display:block}.gst .s1 small{display:block;line-height:1.35;margin-top:2px}.gst .s1 b{display:block;hyphens:auto;font-size:13px;line-height:1.35;margin-top:6px;overflow-wrap:anywhere}.gst .rw{display:grid;grid-template-columns:112px minmax(230px,1.15fr) 200px minmax(0,1.6fr);gap:20px;padding:16px 0;border-top:1px solid #dcd8d3;align-items:start;scroll-margin-top:70px}.gst .pic img{width:112px;height:134px;object-fit:cover;object-position:50% 8%;border-radius:10px;display:block}.gst dl{display:grid;grid-template-columns:auto 1fr;gap:1px 12px;margin:0;font-size:14.5px}.gst dt{color:#a63c06;font-weight:600}.gst dd{margin:0}.gst .gl{font-size:13px;color:#55505a;margin:0 0 6px}.gst .pal{display:flex;height:32px;border-radius:8px;overflow:hidden;border:1px solid #dcd8d3}.gst .pal i{display:block}.gst ul{list-style:none;margin:10px 0 0;padding:0;font-size:12.5px}.gst li{display:grid;grid-template-columns:auto 1fr 20px;gap:6px;align-items:center;margin:0}.gst li span:first-child{min-width:32px}.gst em{height:7px;background:#e3e0db;border-radius:9px;overflow:hidden}.gst em i{display:block;height:100%;background:#1d1b20}.gst .sm div{display:flex;flex-wrap:wrap;gap:6px}.gst .k{color:#55505a;text-decoration:none;font-size:11px;text-align:center;line-height:1.5}.gst .k img{width:48px;height:66px;border-radius:6px;display:block;border:1px solid #e4e1dd}@media(max-width:900px){.gst .st{grid-template-columns:repeat(4,minmax(0,1fr))}.gst .rw{grid-template-columns:100px minmax(0,1fr);gap:14px}.gst .pic img{width:100px;height:120px}.gst .co,.gst .sm{grid-column:1/-1}}@media(max-width:480px){.gst .st{grid-template-columns:repeat(3,minmax(0,1fr))}}</style>"""
JS = """<script>(()=>{const r=document.querySelector('.gst'),b=[...r.querySelectorAll('[data-b]')];b.forEach(x=>x.addEventListener('click',()=>{b.forEach(y=>y.setAttribute('aria-pressed',y===x));r.querySelectorAll('img[data-c]').forEach(i=>{i.hidden=i.dataset.c!==x.dataset.b})}))})()</script>"""

def images():
    os.makedirs(J("img/silh_soft"), exist_ok=True); os.makedirs(J("img/style_s"), exist_ok=True)
    for g, v in G.items():
        for k in WHO: m = Image.open(J(f"img/style/{g}_{k}.webp")).convert("RGB"); m.thumbnail((240, 360)); m.save(J(f"img/style_s/{g}_{k}.webp"), quality=84)
        for s in v["members"]:
            a = np.asarray(Image.open(J(f"img/silh/src_{s}.webp")).convert("RGB")).astype(float)
            band = np.median(np.concatenate([a[:, 2:9], a[:, -9:-2]], 1), 1); band[:6] = band[8]; band[-6:] = band[-9]; B = np.repeat(band[:, None], a.shape[1], 1)
            m = Image.fromarray(np.clip(B + (a - B) * .13, 0, 255).astype("uint8")); m.thumbnail((120, 165)); m.save(J(f"img/silh_soft/src_{s}.webp"), quality=84)

def section(lang, names, href):
    """names: 그 언어 페이지에 이미 있는 스타일 이름과 장수, href: 샘플 번호 → 구조 분해 주소"""
    h, p1, p2, h3, end, ft, pal_t, bars, smp, who, alt = T[lang]; st = rows = ""
    for i, (g, v) in enumerate(G.items()):
        name, cnt = names[g]; c = json.load(open(J(f"data/cards/group_{g}.json"), encoding="utf-8")); t = c["saturation_contrast"]
        n = [float(re.search(p + r" ([\d.]+)/100", t).group(1)) for p in ("saturation", "brightness", "contrast")]
        im = "".join(f'<img data-c="{k}" src="img/style_s/{g}_{k}.webp" width="240" height="360" loading="lazy" alt="{E(alt.format(s=html.unescape(name), c=who[j]))}"{"" if j == 0 else " hidden"}>' for j, k in enumerate(WHO))
        st += f'<a class="s1" href="#{g}">{im}<b>{name}</b><small>{g} · {cnt}</small></a>'
        P = c["_palette_details"][:5]; S = sum(p["mean_top5_area_share"] for p in P)
        pal = "".join(f'<i style="width:{p["mean_top5_area_share"] / S * 100:.1f}%;background:{p["hex"]}"></i>' for p in P)
        bar = "".join(f'<li><span>{a}</span><em><i style="width:{x:.0f}%"></i></em><span>{x:.0f}</span></li>' for a, x in zip(bars, n))
        sm = "".join(f'<a class="k" href="{href(s)}"><img src="img/silh_soft/src_{s}.webp" width="48" height="66" loading="lazy" alt="src_{s}">{s}</a>' for s in sorted(v["members"]))
        dl = "".join(f"<dt>{a}</dt><dd>{E(x)}</dd>" for a, x in zip(ft, F[lang][i]))
        rows += f'<div class="rw"><div class="pic">{im}</div><div><h4><a href="#{g}">{name} <small>{g}</small></a></h4><dl>{dl}</dl></div><div class="co"><p class="gl">{pal_t}</p><div class="pal">{pal}</div><ul>{bar}</ul></div><div class="sm"><p class="gl">{smp}</p><div>{sm}</div></div></div>'
    bt = "".join(f'<button type="button" data-b="{k}" aria-pressed="{"true" if j == 0 else "false"}">{who[j]}</button>' for j, k in enumerate(WHO))
    return f'<section class="gst" id="styles">{CSS}<h2>{h}</h2><p>{p1}</p><p class="nb">{p2}</p><div class="gb">{bt}</div><div class="st">{st}</div><h3>{h3}</h3>{rows}<p class="nb">{end}</p>{JS}</section>'
