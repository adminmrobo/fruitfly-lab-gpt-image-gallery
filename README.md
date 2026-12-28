**[한국어](#ko) · [English](#en) · [中文](#zh) · [日本語](#ja) · [Oʻzbekcha](#uz) · [Русский](#ru) · [Tiếng Việt](#vi)**

![Haru, Sia, Moa, Art Teacher](img/intro/cover.webp)

---

<a id="ko"></a>

# fruitfly-lab-gpt-image-gallery

초파리 연구실 **이미지 생성 비교 갤러리** (GPT · 로컬 · 로컬 + 화풍) — 실사풍 작화 샘플 82장(src_509~590)을 11가지 그림 스타일(화풍)로 나누고, GPT로 만든 화풍 이미지(44장)를 참고 그림 삼아 하루·시아·모아·작화선생 네 명을 샘플의 포즈·구도·배경으로 다시 그린 GPT 제작본(328장, 이 연구의 기준)을 모두 보여 줍니다. 샘플 그림은 싣지 않습니다.

- `index.html` — 갤러리(화풍 묶음 탭 · 캐릭터 필터 · 도착/준비 중 필터) + 생성 흐름 다이어그램 2개(A 자체 이미지 구조 라이브러리 / B GPT로 만든 이미지 구조 라이브러리)
- 로컬 + 화풍(GPT 화풍 이미지·화풍 카드를 더한 로컬 Qwen-Image-2.1, 322장, `img/style_local/`)도 같은 시드로 나란히 비교
- 로컬 Qwen-Image 2.1 결과(322작업 · 328자리, `img/local/`)를 목록의 GPT·로컬 버튼과 샘플별 페이지에서 나란히 비교
- `src/src_NNN.html` — 샘플별 열 가지 구조 분해(형식은 [fruitfly-lab-expressions-for-image-prompt](https://adminmrobo.github.io/fruitfly-lab-expressions-for-image-prompt/)와 같음) + 실제로 돌린 GPT 프롬프트와 결과 네 장
- 아직 없는 그림은 '그림 준비 중' 자리로 보이고, 파일이 들어오면 자동으로 보입니다.

## 언어

이 시리즈는 한국어 원본과 외국어판 6개로 볼 수 있다.

- 고르는 방법: 화면 최상단 메뉴의 🌐 언어 선택 상자나 오른쪽 아래 🌐 배너에서 고른다. 고른 언어는 브라우저에 기억된다.
- 자동 전환: 한국어 페이지에 처음 들어오면, 브라우저 언어가 지원 언어일 때 그 언어판으로 옮겨 간다. 번역판 주소로 들어오면 그대로 연다.
- 주소 끝에 `?lang=en`처럼 붙이면 그 언어로 바로 연다.
- 언어판 파일은 `이름.언어코드.html` 꼴이다.

<!-- i18n:langtable -->
| 언어 | 파일 이름 | 바로 보기 |
|---|---|---|
| 한국어 | `index.html` | [바로 보기](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.html) |
| English | `index.en.html` | [바로 보기](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.en.html) |
| 中文 | `index.zh.html` | [바로 보기](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.zh.html) |
| 日本語 | `index.ja.html` | [바로 보기](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ja.html) |
| Oʻzbekcha | `index.uz.html` | [바로 보기](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.uz.html) |
| Русский | `index.ru.html` | [바로 보기](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ru.html) |
| Tiếng Việt | `index.vi.html` | [바로 보기](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.vi.html) |
<!-- /i18n:langtable -->

## 그림 넣기
```
python3 tools/import_gpt.py <GPT out 폴더> [<cards 폴더>]   # WebP 변환 + 화풍 카드 복사 + 다시 빌드
python3 tools/build.py                                      # 페이지만 다시 만들기
```

GPT 결과는 GPT-6.2 Sol (ChatGPT ImageGen), 로컬 결과는 로컬 생성 · Qwen-Image-2.1 라벨을 붙였습니다. 색 코드·채도·밝기·대비는 샘플 픽셀에서 계산한 값입니다.

글 · 안상선 ((주)M-Robo 대표)

## 로컬로 그림을 만드는 과정을 더 자세히

- [그림 한 장은 GPU 안에서 어떻게 만들어질까? (생성형 AI 시리즈 03)](https://adminmrobo.github.io/ai_series_03/) — GPU 안에서 그림이 만들어지는 원리
- [내 컴퓨터로 캐릭터 그리기 (드로잉 연구실 · 로컬 그림편)](https://adminmrobo.github.io/drawing_lab_local_qwen21/) — 설치 · 두 엔진 비교 · 로컬의 한계

---

<a id="en"></a>

# fruitfly-lab-gpt-image-gallery

Fruit Fly Lab **image generation comparison gallery** (GPT · local · local + style) — we divide 82 semi-realistic artwork samples (src_509–590) into 11 style groups and show everything: the GPT-made style images (44) used as reference, and the GPT-made set (328 images, the baseline of this study) in which Haru, Sia, Moa, and the Art Teacher are redrawn in the poses, compositions, and backgrounds of the samples. The sample pictures themselves are not included.

- `index.html` — gallery (style group tabs · character filter · arrived/in-progress filter) + 2 generation flow diagrams (A: our own image structure library / B: image structure library made with GPT)
- Also compared side by side with the same seeds: local + style (local Qwen-Image-2.1 with GPT style images and style cards added, 322 images, `img/style_local/`)
- Local Qwen-Image 2.1 results (322 jobs · 328 slots, `img/local/`) can be compared side by side via the GPT and local buttons in the list and on each sample page
- `src/src_NNN.html` — ten-angle structural breakdown per sample (format same as [fruitfly-lab-expressions-for-image-prompt](https://adminmrobo.github.io/fruitfly-lab-expressions-for-image-prompt/)) + the GPT prompts actually run and four resulting images
- Images not yet available appear as an 'image in preparation' placeholder and show up automatically once the files arrive.

## Language

This series is available in the original Korean and six translated editions.

- How to choose: pick from the 🌐 language selector in the top menu or the 🌐 banner at the bottom right. Your chosen language is remembered by the browser.
- Auto switch: on first visiting a Korean page, if the browser language is supported, you are moved to that language edition. Opening a translated address opens it as is.
- Add `?lang=en` or similar to the end of the address to open directly in that language.
- Translated files are named `name.langcode.html`.

<!-- i18n:langtable -->
| Language | File name | View |
|---|---|---|
| 한국어 | `index.html` | [View](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.html) |
| English | `index.en.html` | [View](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.en.html) |
| 中文 | `index.zh.html` | [View](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.zh.html) |
| 日本語 | `index.ja.html` | [View](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ja.html) |
| Oʻzbekcha | `index.uz.html` | [View](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.uz.html) |
| Русский | `index.ru.html` | [View](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ru.html) |
| Tiếng Việt | `index.vi.html` | [View](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.vi.html) |
<!-- /i18n:langtable -->

## Insert image
```
python3 tools/import_gpt.py <GPT out 폴더> [<cards 폴더>]   # WebP 변환 + 화풍 카드 복사 + 다시 빌드
python3 tools/build.py                                      # 페이지만 다시 만들기
```

GPT results are labeled GPT-6.2 Sol (ChatGPT ImageGen) and local results are labeled local generation · Qwen-Image-2.1. Color codes, saturation, brightness, and contrast are values computed from the sample pixels.

Written by Ahn Sangsun (CEO, M-Robo Inc.)

## A closer look at making images locally

- [How is a picture built inside a GPU? (Generative AI Series 03)](https://adminmrobo.github.io/ai_series_03/) — how images are made inside a GPU
- [Drawing characters on your own computer (Drawing Lab · local image edition)](https://adminmrobo.github.io/drawing_lab_local_qwen21/) — installation · comparing two engines · limits of local

---

<a id="zh"></a>

# fruitfly-lab-gpt-image-gallery

果蝇实验室**图像生成对比图库**（GPT · 本地 · 本地+画风）——将实拍风格作画样本 82 张（src_509~590）按 11 组画风归类，并展示以 GPT 生成的画风图（44 张）为参考、按样本的姿势·构图·背景重绘小 Haru、西娅、茉雅、作画老师四人的 GPT 制作版（328 张，本研究的基准）。样本图片不予收录。

- `index.html` — 图库（画风组标签 · 角色筛选 · 已完成/准备中筛选）+ 两张生成流程图（A 自有图像结构库 / B 由 GPT 制作的图像结构库）
- 本地+画风（加入 GPT 画风图与画风卡的本地 Qwen-Image-2.1，322 张，`img/style_local/`）也以相同种子并排对比
- 本地 Qwen-Image 2.1 结果（322 项作业 · 328 个位置，`img/local/`），可在列表的 GPT·本地按钮和各样本页面中并排对比
- `src/src_NNN.html` — 每个样本的十种结构拆解（格式与 [fruitfly-lab-expressions-for-image-prompt](https://adminmrobo.github.io/fruitfly-lab-expressions-for-image-prompt/) 相同）+ 实际运行的 GPT 提示词与四张结果图
- 尚未完成的图片会显示为“图片准备中”占位，图片放入后会自动显示。

## 语言

本系列可以阅读韩文原文和 6 种外语译本。

- 选择方法：在页面顶部菜单的 🌐 语言选择框或右下角的 🌐 横幅中选择。所选语言会记存在浏览器中。
- 自动切换：首次进入韩文页面时，若浏览器语言为受支持的语言，会切换到该语言版本。若以译本地址进入，则直接打开。
- 在网址末尾加上 `?lang=en` 之类的参数，即可直接以该语言打开。
- 语言版文件的命名格式为 `名称.语言代码.html`。

<!-- i18n:langtable -->
| 语言 | 文件名 | 直接查看 |
|---|---|---|
| 한국어 | `index.html` | [直接查看](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.html) |
| English | `index.en.html` | [直接查看](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.en.html) |
| 中文 | `index.zh.html` | [直接查看](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.zh.html) |
| 日本語 | `index.ja.html` | [直接查看](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ja.html) |
| Oʻzbekcha | `index.uz.html` | [直接查看](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.uz.html) |
| Русский | `index.ru.html` | [直接查看](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ru.html) |
| Tiếng Việt | `index.vi.html` | [直接查看](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.vi.html) |
<!-- /i18n:langtable -->

## 放入图片
```
python3 tools/import_gpt.py <GPT out 폴더> [<cards 폴더>]   # WebP 변환 + 화풍 카드 복사 + 다시 빌드
python3 tools/build.py                                      # 페이지만 다시 만들기
```

GPT 结果标注为 GPT-6.2 Sol (ChatGPT ImageGen)，本地结果标注为 本地生成 · Qwen-Image-2.1。颜色代码、饱和度、亮度、对比度均根据样本像素计算。

撰文 · Ahn Sangsun（(株)M-Robo 代表）

## 更详细地了解本地制图过程

- [GPU 内部如何生成一张图？（生成式 AI 系列 03）](https://adminmrobo.github.io/ai_series_03/) — 图像在 GPU 中生成的原理
- [用自己的电脑画角色（绘图实验室 · 本地绘图篇）](https://adminmrobo.github.io/drawing_lab_local_qwen21/) — 安装 · 两种引擎对比 · 本地的局限

---

<a id="ja"></a>

# fruitfly-lab-gpt-image-gallery

初ショウジョウバエ研究室の**画像生成比較ギャラリー**（GPT・ローカル・ローカル＋画風）— 実写風の作画サンプル82枚（src_509〜590）を画風グループ11個に分け、GPTで作った画風画像（44枚）を参考にして、ハル・シア・モア・作画先生の4人をサンプルのポーズ・構図・背景で描き直した GPT制作版（328枚、この研究の基準）をすべて見せます。サンプルの絵は載せていません。

- `index.html` — ギャラリー（画風グループのタブ・キャラクターフィルター・到着／準備中フィルター）＋生成フローのダイアグラム2つ（A 自前の画像構造ライブラリ／B GPTで作った画像構造ライブラリ）
- ローカル＋画風（GPTの画風画像・画風カードを加えたローカルQwen-Image-2.1、322枚、`img/style_local/`）も同じシードで並べて比較
- ローカルQwen-Image 2.1の結果（322作業・328枠、`img/local/`）を一覧のGPT・ローカルボタンとサンプル別ページで並べて比較
- `src/src_NNN.html` — サンプル別の10の構造分解（形式は [fruitfly-lab-expressions-for-image-prompt](https://adminmrobo.github.io/fruitfly-lab-expressions-for-image-prompt/) と同じ）＋実際に使ったGPTプロンプトと結果の4枚
- まだない絵は「絵の準備中」の枠で表示され、ファイルが入ると自動で表示されます。

## 言語

このシリーズは韓国語の原本と外国語版6つで見られます。

- 選び方：画面最上部のメニューの🌐言語選択ボックスか、右下の🌐バナーから選びます。選んだ言語はブラウザに記憶されます。
- 自動切り替え：韓国語のページに初めて入ると、ブラウザの言語が対応言語であればその言語版へ移ります。翻訳版のアドレスで入った場合はそのまま開きます。
- アドレスの末尾に `?lang=en` のように付けると、その言語で直接開きます。
- 言語版のファイルは `名前.言語コード.html` の形です。

<!-- i18n:langtable -->
| 言語 | ファイル名 | 直接見る |
|---|---|---|
| 한국어 | `index.html` | [直接見る](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.html) |
| English | `index.en.html` | [直接見る](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.en.html) |
| 中文 | `index.zh.html` | [直接見る](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.zh.html) |
| 日本語 | `index.ja.html` | [直接見る](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ja.html) |
| Oʻzbekcha | `index.uz.html` | [直接見る](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.uz.html) |
| Русский | `index.ru.html` | [直接見る](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ru.html) |
| Tiếng Việt | `index.vi.html` | [直接見る](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.vi.html) |
<!-- /i18n:langtable -->

## 絵を入れる
```
python3 tools/import_gpt.py <GPT out 폴더> [<cards 폴더>]   # WebP 변환 + 화풍 카드 복사 + 다시 빌드
python3 tools/build.py                                      # 페이지만 다시 만들기
```

GPTの結果にはGPT-6.2 Sol（ChatGPT ImageGen）、ローカルの結果には「ローカル生成 · Qwen-Image-2.1」のラベルを付けました。色コード・彩度・明度・コントラストはサンプルのピクセルから計算した値です。

文 · Ahn Sangsun（(株)M-Robo 代表）

## ローカルで絵を作る過程をもっと詳しく

- [一枚の絵はGPUの中でどう作られるのか？（生成AIシリーズ03）](https://adminmrobo.github.io/ai_series_03/) — GPUの中で絵ができる原理
- [自分のパソコンでキャラクターを描く（ドローイング研究室・ローカル絵編）](https://adminmrobo.github.io/drawing_lab_local_qwen21/) — インストール・二つのエンジンの比較・ローカルの限界

---

<a id="uz"></a>

# fruitfly-lab-gpt-image-gallery

Meva pashshasi laboratoriyasi **tasvir yaratish taqqoslash galereyasi** (GPT · lokal · lokal + uslub) — realistik uslubdagi 82 ta namunani (src_509~590) 11 ta uslub guruhiga bo‘lib, GPT bilan yaratilgan uslub tasvirlaridan (44 ta) ma’lumotnoma sifatida foydalanib, Haru, Sia, Moa va Rassom ustoz to‘rt qahramonni namunalarning pozasi, kompozitsiyasi va fonida qayta chizilgan GPT nusxalarini (328 ta, bu tadqiqotning asosi) ko‘rsatadi. Namuna rasmlari joylashtirilmagan.

- `index.html` — galereya (uslub guruhi yorliqlari · belgi filtri · yetib kelgan/tayyorlanmoqda filtri) + yaratish oqimi diagrammasi 2 ta (A oʻz tasvir tuzilmasi kutubxonasi / B GPT bilan yaratilgan tasvir tuzilmasi kutubxonasi)
- Mahalliy + uslub (GPT uslub tasvirlari · uslub kartasi qoʻshilgan mahalliy Qwen-Image-2.1, 322 ta, `img/style_local/`) ham bir xil urugʻda yonma-yon taqqoslanadi
- Mahalliy Qwen-Image 2.1 natijalari (322 ish · 328 oʻrin, `img/local/`) roʻyxatdagi GPT va mahalliy tugmalarida hamda namunalar sahifasida yonma-yon taqqoslanadi
- `src/src_NNN.html` — namunaga xos oʻn xil tuzilma tahlili ([fruitfly-lab-expressions-for-image-prompt](https://adminmrobo.github.io/fruitfly-lab-expressions-for-image-prompt/) shakli bilan bir xil) + haqiqatan ishlatilgan GPT prompti va toʻrt natija rasmi
- Hali yoʻq rasm 'rasm tayyorlanmoqda' oʻrnida koʻrinadi, fayl kelganda avtomatik paydo boʻladi.

## Til

Bu seriya koʻrib chiqilishi mumkin: koreyscha asl nusxa va 6 ta chet el tilidagi nashr.

- Tanlash usuli: sahifaning yuqori menyusidagi 🌐 til tanlash katagida yoki pastki oʻng burchakdagi 🌐 bannerda tanlang. Tanlangan til brauzerda saqlanadi.
- Avtomatik oʻtish: koreyscha sahifaga birinchi marta kirganda, brauzer tili qoʻllab-quvvatlanadigan boʻlsa, oʻsha tildagi nashrga oʻtiladi. Tarjima manzili orqali kirilsa, oʻsha holicha ochiladi.
- Manzil oxiriga `?lang=en` kabi qoʻshilsa, oʻsha tilda darhol ochiladi.
- Tilli nashr fayli `nom.tilkodi.html` koʻrinishida.

<!-- i18n:langtable -->
| Til | Fayl nomi | Koʻrish |
|---|---|---|
| 한국어 | `index.html` | [Koʻrish](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.html) |
| English | `index.en.html` | [Koʻrish](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.en.html) |
| 中文 | `index.zh.html` | [Koʻrish](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.zh.html) |
| 日本語 | `index.ja.html` | [Koʻrish](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ja.html) |
| Oʻzbekcha | `index.uz.html` | [Koʻrish](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.uz.html) |
| Русский | `index.ru.html` | [Koʻrish](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ru.html) |
| Tiếng Việt | `index.vi.html` | [Koʻrish](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.vi.html) |
<!-- /i18n:langtable -->

## Rasm qoʻshish
```
python3 tools/import_gpt.py <GPT out 폴더> [<cards 폴더>]   # WebP 변환 + 화풍 카드 복사 + 다시 빌드
python3 tools/build.py                                      # 페이지만 다시 만들기
```

GPT natijalari GPT-6.2 Sol (ChatGPT ImageGen), mahalliy natijalar esa Mahalliy yaratish · Qwen-Image-2.1 belgisi bilan berilgan. Rang kodlari, toʻyinganlik, yorqinlik va kontrast namuna piksellaridan hisoblangan qiymatlar.

Muallif: Ahn Sangsun (M-Robo kompaniyasi rahbari)

## Mahalliy rasm yaratish jarayoni haqida batafsil

- [Bir rasm GPU ichida qanday yaratiladi? (Generativ AI seriyasi 03)](https://adminmrobo.github.io/ai_series_03/) — GPU ichida rasm yaratilish tamoyili
- [Kompyuterda belgi chizish (Chizma laboratoriyasi · mahalliy rasm qismi)](https://adminmrobo.github.io/drawing_lab_local_qwen21/) — oʻrnatish · ikki dvigatelni taqqoslash · mahalliy cheklovlar

---

<a id="ru"></a>

# fruitfly-lab-gpt-image-gallery

**Галерея сравнения генерации изображений** лаборатории дрозофил (GPT · локально · локально + стиль) — 82 реалистичных образца (src_509–590), разделённых на 11 групп стилей, и 44 стилевых изображения, созданных GPT, которые служат ссылками для повторной отрисовки Хару, Сии, Моа и Учительницы рисования с позами, композицией и фоном образцов. Показаны все 328 версий GPT (эталон этого исследования). Изображения образцов не публикуются.

- `index.html` — галерея (вкладки групп стилей · фильтр по персонажам · фильтр «готово / в работе») + две схемы процесса (A — собственная библиотека структур изображений / B — библиотека структур на основе изображений GPT)
- Локальная версия + стиль (локальный Qwen-Image-2.1 с добавлением стилевых изображений и карточек стиля GPT, 322 изображения, `img/style_local/`) сравнивается с теми же зёрнами генерации рядом
- Результаты локального Qwen-Image 2.1 (322 работы · 328 мест, `img/local/`) сравниваются рядом с GPT и локальными версиями по кнопкам в списке и на страницах каждого образца
- `src/src_NNN.html` — разбор структуры каждого образца по десяти пунктам (формат как в [fruitfly-lab-expressions-for-image-prompt](https://adminmrobo.github.io/fruitfly-lab-expressions-for-image-prompt/)) + фактически использованные промпты GPT и четыре результата
- Пока отсутствующие рисунки показываются как «рисунок готовится»; когда файлы появятся, они отобразятся автоматически.

## Язык

Этот цикл доступен на корейском оригинале и на шести переводах.

- Как выбрать: в верхнем меню выберите поле 🌐 Язык или нажмите баннер 🌐 в правом нижнем углу. Выбранный язык запоминается в браузере.
- Автопереход: при первом открытии корейской страницы, если язык браузера поддерживается, вы переходите на версию на этом языке. Если открыт адрес перевода, страница открывается как есть.
- Добавьте `?lang=en` в конец адреса, чтобы сразу открыть нужный язык.
- Файлы переводов имеют вид `имя.код-языка.html`.

<!-- i18n:langtable -->
| Язык | Имя файла | Открыть |
|---|---|---|
| 한국어 | `index.html` | [Открыть](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.html) |
| English | `index.en.html` | [Открыть](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.en.html) |
| 中文 | `index.zh.html` | [Открыть](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.zh.html) |
| 日本語 | `index.ja.html` | [Открыть](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ja.html) |
| Oʻzbekcha | `index.uz.html` | [Открыть](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.uz.html) |
| Русский | `index.ru.html` | [Открыть](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ru.html) |
| Tiếng Việt | `index.vi.html` | [Открыть](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.vi.html) |
<!-- /i18n:langtable -->

## Добавить рисунок
```
python3 tools/import_gpt.py <GPT out 폴더> [<cards 폴더>]   # WebP 변환 + 화풍 카드 복사 + 다시 빌드
python3 tools/build.py                                      # 페이지만 다시 만들기
```

Результаты GPT помечены как GPT-6.2 Sol (ChatGPT ImageGen), локальные — как Локальная генерация · Qwen-Image-2.1. Коды цветов, насыщенность, яркость и контраст рассчитаны по пикселям образцов.

Текст · Ahn Sangsun (генеральный директор M-Robo)

## Подробнее о том, как создаётся рисунок локально

- [Как рождается картинка внутри GPU? (Серия о генеративном ИИ 03)](https://adminmrobo.github.io/ai_series_03/) — принцип создания изображения внутри GPU
- [Рисуем персонажей на своём компьютере (Лаборатория рисования · локальные рисунки)](https://adminmrobo.github.io/drawing_lab_local_qwen21/) — установка · сравнение двух движков · ограничения локальной генерации

---

<a id="vi"></a>

# fruitfly-lab-gpt-image-gallery

**Thư viện so sánh tạo ảnh** của phòng nghiên cứu ruồi giấm (GPT · local · local + phong cách) — chia 82 tranh mẫu phong cách chân thực (src_509~590) thành 11 nhóm phong cách, rồi hiển thị toàn bộ bản GPT chuẩn (328 tranh, chuẩn của nghiên cứu) gồm bốn nhân vật Haru·Sia·Moa·Cô giáo vẽ được vẽ lại theo tư thế, bố cục, nền của mẫu, dùng 44 tranh phong cách do GPT tạo làm tranh tham chiếu. Tranh mẫu không được đăng.

- `index.html` — thư viện (tab nhóm phong cách · lọc theo nhân vật · lọc đã có/đang chuẩn bị) + 2 sơ đồ quy trình tạo (A thư viện cấu trúc ảnh tự xây / B thư viện cấu trúc từ ảnh do GPT tạo)
- Cục bộ + phong cách (Qwen-Image-2.1 cục bộ có thêm ảnh phong cách do GPT tạo và thẻ phong cách, 322 ảnh, `img/style_local/`) cũng được so sánh cạnh nhau với cùng hạt giống
- Kết quả Qwen-Image 2.1 cục bộ (322 việc · 328 ô, `img/local/`) được so sánh cạnh nhau ở nút GPT·cục bộ trong danh sách và trang từng mẫu
- `src/src_NNN.html` — phân tích mười khía cạnh của từng mẫu (định dạng giống [fruitfly-lab-expressions-for-image-prompt](https://adminmrobo.github.io/fruitfly-lab-expressions-for-image-prompt/)) + prompt GPT đã thực sự chạy và bốn ảnh kết quả
- Tranh chưa có sẽ hiện ô 'đang chuẩn bị ảnh' và tự hiện khi có file.

## Ngôn ngữ

Loạt bài này có thể xem bằng bản gốc tiếng Hàn và 6 bản dịch tiếng nước ngoài.

- Cách chọn: chọn trong hộp 🌐 Ngôn ngữ ở menu trên cùng hoặc biểu ngữ 🌐 ở góc dưới bên phải. Ngôn ngữ đã chọn được trình duyệt ghi nhớ.
- Tự động chuyển: khi lần đầu vào trang tiếng Hàn, nếu ngôn ngữ trình duyệt là ngôn ngữ được hỗ trợ thì sẽ chuyển sang bản ngôn ngữ đó. Nếu vào bằng địa chỉ bản dịch thì mở đúng như vậy.
- Thêm `?lang=en` vào cuối địa chỉ để mở ngay bằng ngôn ngữ đó.
- Tệp bản ngôn ngữ có dạng `tên.mã_ngôn_ngữ.html`.

<!-- i18n:langtable -->
| Ngôn ngữ | Tên tệp | Xem ngay |
|---|---|---|
| 한국어 | `index.html` | [Xem ngay](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.html) |
| English | `index.en.html` | [Xem ngay](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.en.html) |
| 中文 | `index.zh.html` | [Xem ngay](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.zh.html) |
| 日本語 | `index.ja.html` | [Xem ngay](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ja.html) |
| Oʻzbekcha | `index.uz.html` | [Xem ngay](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.uz.html) |
| Русский | `index.ru.html` | [Xem ngay](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.ru.html) |
| Tiếng Việt | `index.vi.html` | [Xem ngay](https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/index.vi.html) |
<!-- /i18n:langtable -->

## Đưa ảnh vào
```
python3 tools/import_gpt.py <GPT out 폴더> [<cards 폴더>]   # WebP 변환 + 화풍 카드 복사 + 다시 빌드
python3 tools/build.py                                      # 페이지만 다시 만들기
```

Kết quả GPT được gắn nhãn GPT-6.2 Sol (ChatGPT ImageGen), kết quả cục bộ được gắn nhãn Tạo cục bộ · Qwen-Image-2.1. Mã màu, độ bão hòa, độ sáng và độ tương phản là giá trị tính từ điểm ảnh của mẫu.

Viết bởi Ahn Sangsun (Giám đốc điều hành M-Robo)

## Tìm hiểu kỹ hơn về việc tạo tranh bằng máy cục bộ

- [Một bức tranh được tạo ra bên trong GPU như thế nào? (Loạt AI tạo sinh 03)](https://adminmrobo.github.io/ai_series_03/) — nguyên lý tạo tranh bên trong GPU
- [Vẽ nhân vật bằng máy tính của bạn (Phòng thí nghiệm vẽ · phần vẽ cục bộ)](https://adminmrobo.github.io/drawing_lab_local_qwen21/) — cài đặt · so sánh hai công cụ · giới hạn của máy cục bộ
