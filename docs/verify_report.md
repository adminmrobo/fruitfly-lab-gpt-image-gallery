# 점수 분석 검증 보고서

- 실행: `python3 tools/verify_analysis.py` · 2026-12-24 10:38
- 재계산한 쌍: 328 × 2(로컬, 로컬 + 화풍)

## 요약

| 검사 | 결과 |
|---|---|
| 온톨로지 규칙 | 통과 |
| 공식 단위 시험 15개 | 통과 |
| 저장 점수와 독립 재계산 | 일치 |
| 눈금(0점·100점) | 일치 |
| 페이지 숫자 | 일치 |
| 페이지의 주장 | 모두 맞음(보류 제외) |

## 1. 온톨로지 실행 순서 (derivedFrom 위상 정렬)

| 노드 | 이름 | 결과 | 초 |
|---|---|---|---|
| `Data:change` | 변화 카드 | 변화 카드 328개 | 0.0 |
| `Data:page` | 분석 페이지 | analysis.html 150,175자 | 0.0 |
| `Data:pose` | 관절점 JSON | 관절점 기록 328장씩 3묶음, 이번에 재계산할 쌍 328 | 0.0 |
| `Data:pose_src` | 원본 관절점 | 원본 관절점 82장 | 0.0 |
| `Data:prompts` | 로컬 프롬프트 기록 | 로컬 + 화풍 프롬프트 328 · 로컬 작업 328 | 0.0 |
| `Data:scores` | 저장된 점수 | 저장된 점수 328쌍 + 눈금 | 0.0 |
| `Fact:eye_level` | '정면 눈높이' 문장 수 | &#x27;정면 눈높이&#x27; 문장 324/328 | 0.0 |
| `Fact:head_missing` | 머리 점이 빠진 원본 | 코를 찾은 원본 29/82, 머리 점 2개 미만 59 | 0.0 |
| `Fact:no_guide` | 포즈 가이드 없이 그린 그림 | 포즈 가이드 없는 원본 [&#x27;529&#x27;, &#x27;549&#x27;] | 0.0 |
| `Feat:set_gpt` | GPT 특징 묶음 | GPT 특징 328장 (46초) | 45.5 |
| `Feat:set_loc` | 로컬 특징 묶음 | 로컬 특징 328장 (45초) | 45.2 |
| `Feat:set_st` | 로컬 + 화풍 특징 묶음 | 로컬 + 화풍 특징 328장 (42초) | 41.9 |
| `Find:pose_reasons` | 포즈가 낮은 까닭 세 가지 | 사실 네 가지 확인 | 0.0 |
| `M:head_ratio` | 얼굴 높이 ÷ 어깨너비 판정 | 머리/어깨를 잰 그림 514장 | 0.0 |
| `Agg:pass_rate` | 비율 통과율 | loc 244/272  st 207/242 | 0.0 |
| `M:hist_inter` | 히스토그램 교집합 × 100 | color: 잰 쌍 656, 원점수 중앙값 35.8 | 0.0 |
| `M:iou` | 인물 상자 IoU × 100 | comp: 잰 쌍 653, 원점수 중앙값 53.3 | 0.0 |
| `M:oks` | OKS × 100 (위치·크기 맞춘 뒤) | pose: 잰 쌍 653, 원점수 중앙값 4.3 | 0.0 |
| `M:ring_ciede` | 가장자리 CIEDE2000 + 무늬 차이 | bg: 잰 쌍 656, 원점수 중앙값 66.7 | 0.0 |
| `M:turn_tilt` | 몸 돌림·기울기 차이 | cam: 잰 쌍 395, 원점수 중앙값 75.4 | 0.0 |
| `Agg:median_raw` | 원점수 중앙값 | {&quot;loc&quot;: {&quot;color&quot;: 34.1, &quot;comp&quot;: 54.5, &quot;cam&quot;: 76.5, &quot;pose&quot;: 4.9, &quot;bg&quot;: 67.3}, &quot;st&quot;: {&quot;color&quot;: 39.8, &quot;comp&quot;: 52.6, &quot;cam&quot;: 74.3, &quot;pose&quot;: 4.3, &quot;bg&quot;: 65.4}} | 0.0 |
| `Scale:calib` | 0점·100점 눈금 | color 36.3→69.1  comp 44.7→84.2  cam 59.8→90.5  pose 0.1→47.1  bg 53.6→90.1 | 0.0 |
| `Agg:median_n` | 눈금 점수 중앙값 | {&quot;loc&quot;: {&quot;color&quot;: -7.0, &quot;comp&quot;: 24.8, &quot;cam&quot;: 54.3, &quot;pose&quot;: 10.1, &quot;bg&quot;: 37.5}, &quot;st&quot;: {&quot;color&quot;: 10.5, &quot;comp&quot;: 20.0, &quot;cam&quot;: 47.2, &quot;pose&quot;: 9.0, &quot;bg&quot;: 32.4}} | 0.0 |
| `Agg:overall` | 전체 점수 | 로컬 16.5 · 로컬 + 화풍 19.4 | 0.0 |
| `Find:color_st_better` | 색감은 로컬 + 화풍이 더 높다 | 색감 더 높은 비율 65% | 0.0 |
| `Find:lowest_item` | 가장 낮은 항목 | 로컬 화풍(색감) · 로컬 + 화풍 포즈 | 0.0 |
| `Find:rating_change` | 수위 차이로 달라진 점 | 카드 328개로 주장 3개 확인 | 0.5 |

## 2. 공식 단위 시험

| 시험 | 결과 | 값 |
|---|---|---|
| 색 히스토그램 교집합 예시 | ✓ | 0.8000 (기대 0.8, 허용 ±1e-09) |
| 교집합: 같은 분포 = 1 | ✓ | 1.0000 (기대 1.0, 허용 ±1e-09) |
| 교집합: 안 겹치는 분포 = 0 | ✓ | 0.0000 (기대 0.0, 허용 ±1e-09) |
| IoU 예시 60 ÷ 140 | ✓ | 0.4286 (기대 0.42857142857142855, 허용 ±1e-09) |
| IoU: 같은 상자 = 1 | ✓ | 1.0000 (기대 1.0, 허용 ±1e-09) |
| 카메라 예시 | ✓ | 75.0000 (기대 75.0, 허용 ±1e-09) |
| OKS 한 점 예시 | ✓ | 0.3812 (기대 0.3812, 허용 ±0.0005) |
| OKS: 같은 포즈 = 1 | ✓ | 1.0000 (기대 1.0, 허용 ±1e-09) |
| OKS: 위치·크기만 다르면 맞춘 뒤 = 1 | ✓ | 1.0000 (기대 1.0, 허용 ±1e-09) |
| 배경 예시 | ✓ | 67.5000 (기대 67.5, 허용 ±1e-09) |
| CIEDE2000 시험 자료 1번 | ✓ | 2.0425 (기대 2.0425, 허용 ±0.0001) |
| CIEDE2000 시험 자료 7번 | ✓ | 2.3669 (기대 2.3669, 허용 ±0.0001) |
| CIEDE2000: 같은 색 = 0 | ✓ | 0.0000 (기대 0.0, 허용 ±1e-09) |
| 눈금 맞춤 예시 | ✓ | 10.2128 (기대 10.21, 허용 ±0.01) |
| 비율 판정 예시 1.25 통과 | ✓ | 1.25 |

## 3. 저장 점수(data/scores.json)와 독립 재계산

| 항목 | 비교한 쌍 | 가장 큰 차이 | 0.01 넘는 쌍 | 한쪽만 잰 쌍 |
|---|---|---|---|---|
| color | 656 | 0.00 | 0 | 0 |
| comp | 653 | 0.00 | 0 | 0 |
| cam | 395 | 0.00 | 0 | 0 |
| pose | 653 | 0.00 | 0 | 0 |
| bg | 656 | 0.00 | 0 | 0 |

| 항목 | 다시 잰 눈금(0점 → 100점) | 저장된 눈금 |
|---|---|---|
| color | 36.3 → 69.1 | 36.3 → 69.1 |
| comp | 44.7 → 84.2 | 44.7 → 84.2 |
| cam | 59.8 → 90.5 | 59.8 → 90.5 |
| pose | 0.1 → 47.1 | 0.1 → 47.1 |
| bg | 53.6 → 90.1 | 53.6 → 90.1 |

## 4. 페이지(analysis.html) 숫자

| 자리 | 페이지 | 다시 계산 | 결과 |
|---|---|---|---|
| 화풍(색감) loc 원점수 | 34.1 | 34.06 | ✓ |
| 화풍(색감) loc 눈금 | -7.0 | -6.97 | ✓ |
| 화풍(색감) st 원점수 | 39.8 | 39.80 | ✓ |
| 화풍(색감) st 눈금 | 10.5 | 10.54 | ✓ |
| 구도 loc 원점수 | 54.5 | 54.47 | ✓ |
| 구도 loc 눈금 | 24.8 | 24.80 | ✓ |
| 구도 st 원점수 | 52.6 | 52.58 | ✓ |
| 구도 st 눈금 | 20.0 | 20.03 | ✓ |
| 카메라 loc 원점수 | 76.5 | 76.50 | ✓ |
| 카메라 loc 눈금 | 54.3 | 54.31 | ✓ |
| 카메라 st 원점수 | 74.3 | 74.32 | ✓ |
| 카메라 st 눈금 | 47.2 | 47.20 | ✓ |
| 포즈 loc 원점수 | 4.9 | 4.88 | ✓ |
| 포즈 loc 눈금 | 10.1 | 10.15 | ✓ |
| 포즈 st 원점수 | 4.3 | 4.33 | ✓ |
| 포즈 st 눈금 | 9.0 | 8.98 | ✓ |
| 배경 loc 원점수 | 67.3 | 67.29 | ✓ |
| 배경 loc 눈금 | 37.5 | 37.50 | ✓ |
| 배경 st 원점수 | 65.4 | 65.42 | ✓ |
| 배경 st 눈금 | 32.4 | 32.35 | ✓ |
| 전체 로컬 | 16.5 | 16.50 | ✓ |
| 전체 로컬 + 화풍 | 19.4 | 19.40 | ✓ |
| 통과 장 수 로컬 | 244.0 | 244.00 | ✓ |
| 통과 장 수 로컬 + 화풍 | 207.0 | 207.00 | ✓ |

## 5. 페이지의 주장

| 주장 | 결과 | 값 |
|---|---|---|
| 머리 점이 빠진 원본 59장 | ✓ | 59 |
| 코를 찾은 원본 29장 | ✓ | 29 |
| 포즈 가이드 없는 원본 = 529, 549 | ✓ | 529,549 |
| '정면 눈높이' 문장 324/328 | ✓ | 324 |
| 색감은 로컬 + 화풍이 더 높다(중앙값) | ✓ | 10.5 > -7.0 |
| 로컬 + 화풍 색감이 더 높은 그림이 60% 넘는다 | ✓ | 65% |
| 가장 낮은 항목: 로컬 = 색감 | ✓ | 화풍(색감) |
| 가장 낮은 항목: 로컬 + 화풍 = 포즈 | ✓ | 포즈 |
| 로컬 + 화풍: 수위 관련 변화가 있으면 구도 점수가 낮다 | ✓ | 14.6 vs 36.1, p = 0.001 |
| 앵글이 눈높이로 바뀐 비율 ≥ 90% (프롬프트 탓) | ✓ | 96% |
| 정면·눈높이 원본에서도 체형 강조가 줄어든 비율 ≥ 50% (모델 성향) | ✓ | 63% |

## 6. 이 코드가 확인하지 못하는 것

- 관절점 자체(검출 모델 결과)는 다시 뽑지 않았다 — 입력 데이터로 봄.
- 0점·100점이 되는 값과 비율 기준 0.80~1.30 은 예시값이다. 값이 옳은지는 확인 대상이 아니다.
- 수위·적합성은 판단하지 않는다. 변화 카드가 오면 `Find:rating_change` 를 검증한다.

## 7. 온톨로지 그림

`docs/analysis_ontology.mmd` (Mermaid), `data/analysis_ontology.json` (JSON-LD 꼴).

```mermaid
flowchart LR
  Data_img_gpt[("Dataset: GPT 완성본 그림")]
  Data_img_loc[("Dataset: 로컬 그림")]
  Data_img_st[("Dataset: 로컬 + 화풍 그림")]
  Data_pose[("Dataset: 관절점 JSON")]
  Data_pose_src[("Dataset: 원본 관절점")]
  Data_prompts[("Dataset: 로컬 프롬프트 기록")]
  Data_scores[("Dataset: 저장된 점수")]
  Data_page[("Dataset: 분석 페이지")]
  Data_change[("Dataset: 변화 카드")]
  Feat_hs["Feature: 색상 × 채도 분포"]
  Feat_box["Feature: 인물 상자"]
  Feat_turn["Feature: 몸 돌림 · 어깨 기울기"]
  Feat_kp["Feature: 관절점(픽셀)"]
  Feat_face["Feature: 얼굴 높이 · 어깨너비"]
  Feat_ring["Feature: 가장자리 띠"]
  Feat_set_gpt["Feature: GPT 특징 묶음"]
  Feat_set_loc["Feature: 로컬 특징 묶음"]
  Feat_set_st["Feature: 로컬 + 화풍 특징 묶음"]
  Eval_regression["EvalType: 회귀형 평가"]
  Eval_classification["EvalType: 분류형 평가"]
  Kind_std["MethodKind: 표준 방식"]
  Kind_mix["MethodKind: 표준 + 조정"]
  Kind_own["MethodKind: 자체 방식"]
  Ref_swain1991[/"Reference: Swain & Ballard 1991, Color Indexing"/]
  Ref_coco_iou[/"Reference: Lin 외 2014, Microsoft COCO"/]
  Ref_coco_oks[/"Reference: COCO Keypoint Evaluation"/]
  Ref_humansd[/"Reference: Ju 외 2023, HumanSD"/]
  Ref_readout[/"Reference: Luo 외 2024, Readout Guidance"/]
  Ref_humanart[/"Reference: Ju 외 2023, Human-Art"/]
  Ref_ciede[/"Reference: Sharma·Wu·Dalal 2005, CIEDE2000"/]
  Ref_animeface[/"Reference: nagadomi, lbpcascade_animeface"/]
  M_hist_inter["Method: 히스토그램 교집합 × 100"]
  M_iou["Method: 인물 상자 IoU × 100"]
  M_turn_tilt["Method: 몸 돌림·기울기 차이"]
  M_oks["Method: OKS × 100 (위치·크기 맞춘 뒤)"]
  M_head_ratio["Method: 얼굴 높이 ÷ 어깨너비 판정"]
  M_ring_ciede["Method: 가장자리 CIEDE2000 + 무늬 차이"]
  Lim_color_only["Limitation: 색만 봄"]
  Lim_kp_missing["Limitation: 관절점 누락"]
  Lim_no_pitch["Limitation: 카메라 높이 못 잡음"]
  Lim_oks_strict["Limitation: OKS가 엄격함"]
  Lim_pose_input["Limitation: 관절점은 입력 데이터"]
  Lim_sit_side["Limitation: 앉은 자세·옆모습"]
  Lim_ring_person["Limitation: 띠에 인물이 들어감"]
  Item_color(["Item: 화풍(색감)"])
  Item_comp(["Item: 구도"])
  Item_cam(["Item: 카메라"])
  Item_pose(["Item: 포즈"])
  Item_bg(["Item: 배경"])
  Item_ratio(["Item: 비율"])
  Scale_calib["Scale: 0점·100점 눈금"]
  Agg_median_raw["Aggregate: 원점수 중앙값"]
  Agg_median_n["Aggregate: 눈금 점수 중앙값"]
  Agg_overall["Aggregate: 전체 점수"]
  Agg_pass_rate["Aggregate: 비율 통과율"]
  Fact_head_missing["Fact: 머리 점이 빠진 원본"]
  Fact_eye_level["Fact: '정면 눈높이' 문장 수"]
  Fact_no_guide["Fact: 포즈 가이드 없이 그린 그림"]
  Find_color_st_better{{"Finding: 색감은 로컬 + 화풍이 더 높다"}}
  Find_lowest_item{{"Finding: 가장 낮은 항목"}}
  Find_pose_reasons{{"Finding: 포즈가 낮은 까닭 세 가지"}}
  Find_rating_change{{"Finding: 수위 차이로 달라진 점"}}
  Data_img_gpt --> Feat_hs
  Data_img_loc --> Feat_hs
  Data_img_st --> Feat_hs
  Data_img_gpt --> Feat_ring
  Data_img_loc --> Feat_ring
  Data_img_st --> Feat_ring
  Data_img_gpt --> Feat_face
  Data_img_loc --> Feat_face
  Data_img_st --> Feat_face
  Data_pose --> Feat_box
  Data_pose --> Feat_turn
  Data_pose --> Feat_kp
  Data_pose --> Feat_face
  Feat_hs --> Feat_set_gpt
  Feat_box --> Feat_set_gpt
  Feat_turn --> Feat_set_gpt
  Feat_kp --> Feat_set_gpt
  Feat_face --> Feat_set_gpt
  Feat_ring --> Feat_set_gpt
  Feat_hs --> Feat_set_loc
  Feat_box --> Feat_set_loc
  Feat_turn --> Feat_set_loc
  Feat_kp --> Feat_set_loc
  Feat_face --> Feat_set_loc
  Feat_ring --> Feat_set_loc
  Feat_hs --> Feat_set_st
  Feat_box --> Feat_set_st
  Feat_turn --> Feat_set_st
  Feat_kp --> Feat_set_st
  Feat_face --> Feat_set_st
  Feat_ring --> Feat_set_st
  Item_color -. measuredBy .-> M_hist_inter
  M_hist_inter -. basedOn .-> Ref_swain1991
  Feat_hs --> M_hist_inter
  Feat_set_gpt --> M_hist_inter
  Feat_set_loc --> M_hist_inter
  Feat_set_st --> M_hist_inter
  M_hist_inter --> Item_color
  Item_color -. calibratedBy .-> Scale_calib
  Item_comp -. measuredBy .-> M_iou
  M_iou -. basedOn .-> Ref_coco_iou
  Feat_box --> M_iou
  Feat_set_gpt --> M_iou
  Feat_set_loc --> M_iou
  Feat_set_st --> M_iou
  M_iou --> Item_comp
  Item_comp -. calibratedBy .-> Scale_calib
  Item_cam -. measuredBy .-> M_turn_tilt
  Feat_turn --> M_turn_tilt
  Feat_set_gpt --> M_turn_tilt
  Feat_set_loc --> M_turn_tilt
  Feat_set_st --> M_turn_tilt
  M_turn_tilt --> Item_cam
  Item_cam -. calibratedBy .-> Scale_calib
  Item_pose -. measuredBy .-> M_oks
  M_oks -. basedOn .-> Ref_coco_oks
  M_oks -. basedOn .-> Ref_humansd
  M_oks -. basedOn .-> Ref_readout
  Feat_kp --> M_oks
  Feat_set_gpt --> M_oks
  Feat_set_loc --> M_oks
  Feat_set_st --> M_oks
  M_oks --> Item_pose
  Item_pose -. calibratedBy .-> Scale_calib
  Item_bg -. measuredBy .-> M_ring_ciede
  M_ring_ciede -. basedOn .-> Ref_ciede
  Feat_ring --> M_ring_ciede
  Feat_set_gpt --> M_ring_ciede
  Feat_set_loc --> M_ring_ciede
  Feat_set_st --> M_ring_ciede
  M_ring_ciede --> Item_bg
  Item_bg -. calibratedBy .-> Scale_calib
  Item_ratio -. measuredBy .-> M_head_ratio
  M_head_ratio -. basedOn .-> Ref_animeface
  Feat_face --> M_head_ratio
  Feat_set_gpt --> M_head_ratio
  Feat_set_loc --> M_head_ratio
  Feat_set_st --> M_head_ratio
  M_head_ratio --> Item_ratio
  Feat_set_gpt --> Scale_calib
  M_hist_inter --> Scale_calib
  Item_color --> Agg_median_raw
  M_iou --> Scale_calib
  Item_comp --> Agg_median_raw
  M_turn_tilt --> Scale_calib
  Item_cam --> Agg_median_raw
  M_oks --> Scale_calib
  Item_pose --> Agg_median_raw
  M_ring_ciede --> Scale_calib
  Item_bg --> Agg_median_raw
  Agg_median_raw --> Agg_median_n
  Scale_calib --> Agg_median_n
  Agg_median_n --> Agg_overall
  Item_ratio --> Agg_pass_rate
  Data_pose_src --> Fact_head_missing
  Data_prompts --> Fact_eye_level
  Data_prompts --> Fact_no_guide
  Item_color --> Find_color_st_better
  Agg_median_n --> Find_color_st_better
  Agg_median_n --> Find_lowest_item
  Fact_head_missing --> Find_pose_reasons
  Fact_head_missing -. supports .-> Find_pose_reasons
  Fact_eye_level --> Find_pose_reasons
  Fact_eye_level -. supports .-> Find_pose_reasons
  Fact_no_guide --> Find_pose_reasons
  Fact_no_guide -. supports .-> Find_pose_reasons
  Find_pose_reasons --> Find_rating_change
  Data_change --> Find_rating_change
  Agg_median_n --> Find_rating_change
  Data_prompts --> Find_rating_change
  Agg_median_n -. supports .-> Find_lowest_item
  Agg_median_n -. supports .-> Find_color_st_better
```
