# fruitfly-lab-gpt-image-gallery

초파리 연구실 **이미지 생성 비교 갤러리** (GPT · 로컬 · 로컬 + 화풍) — 실사풍 작화 샘플 82장(src_509~590)을 화풍 묶음 11개로 나누고, GPT로 만든 화풍 이미지(44장)를 참고 그림 삼아 하루·시아·모아·작화선생 네 명을 샘플의 포즈·구도·배경으로 다시 그린 GPT 제작본(328장, 이 연구의 기준)을 모두 보여 줍니다. 샘플 그림은 싣지 않습니다.

- `index.html` — 갤러리(화풍 묶음 탭 · 캐릭터 필터 · 도착/준비 중 필터) + 생성 흐름 다이어그램 2개(A 자체 이미지 구조 라이브러리 / B GPT로 만든 이미지 구조 라이브러리)
- 로컬 + 화풍(GPT 화풍 이미지·화풍 카드를 더한 로컬 Qwen-Image-2.1, 322장, `img/style_local/`)도 같은 시드로 나란히 비교
- 로컬 Qwen-Image 2.1 결과(322작업 · 328자리, `img/local/`)를 목록의 GPT·로컬 버튼과 샘플별 페이지에서 나란히 비교
- `src/src_NNN.html` — 샘플별 열 가지 구조 분해(형식은 [fruitfly-lab-expressions-for-image-prompt](https://adminmrobo.github.io/fruitfly-lab-expressions-for-image-prompt/)와 같음) + 실제로 돌린 GPT 프롬프트와 결과 네 장
- 아직 없는 그림은 '그림 준비 중' 자리로 보이고, 파일이 들어오면 자동으로 보입니다.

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
