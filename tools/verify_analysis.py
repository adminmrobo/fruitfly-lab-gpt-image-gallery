# -*- coding: utf-8 -*-
"""
==========================================================================================
 점수 분석 검증 코드 (풀버전) — 초파리 연구실 이미지 생성 비교 갤러리
==========================================================================================

무엇을 하는 코드인가
--------------------
analysis.html 에 실린 숫자가 "실제로 이렇게 계산한 것이 맞는지"를 처음부터 다시 계산해 확인한다.

  1. 온톨로지(그래프)  : 분석에 나오는 개념(데이터·특징·항목·방법·근거 문헌·눈금·결과·한계)을
                        노드로, 그 사이의 관계를 엣지로 선언한다. 이 그래프가 코드의 뼈대다.
  2. 그래프 순서 실행  : 각 계산 단계는 그래프의 노드 하나에 묶여 있고, "무엇에서 만들어지나
                        (derivedFrom)" 엣지를 따라 위상 정렬한 순서대로 실행된다.
                        → 순서를 사람이 정하지 않으므로, 앞 단계 없이 뒤 단계가 돌 수 없다.
  3. 공식 단위 시험    : OKS · IoU · 색 히스토그램 교집합 · CIEDE2000 · 눈금 맞춤을
                        손으로 계산할 수 있는 작은 숫자(페이지의 '숫자로 한 번 해 보기')와
                        공개된 시험값(CIEDE2000은 Sharma 외 2005의 시험 자료)으로 확인한다.
  4. 독립 재계산 대조  : tools/score.py 를 가져다 쓰지 않고, 같은 정의로 공식을 새로 짜서
                        328쌍 × 2(로컬, 로컬 + 화풍)를 다시 재고 data/scores.json 과 견준다.
  5. 페이지 숫자 대조  : analysis.html 의 첫 표(원점수·눈금 점수·전체·통과율)를 읽어
                        다시 계산한 값과 견준다.
  6. 보고서            : docs/verify_report.md (사람이 읽는 결과),
                        data/analysis_ontology.json (그래프, JSON-LD 꼴),
                        docs/analysis_ontology.mmd (Mermaid 그림).

실행
----
    python3 tools/verify_analysis.py            # 전부 (그림 984장을 읽어 4~6분)
    python3 tools/verify_analysis.py --quick 40 # 앞 40쌍만 재계산 (빠른 확인)
    python3 tools/verify_analysis.py --graph    # 그래프만 내보내고 끝

필요한 것: numpy, opencv-python, Pillow (skimage 는 쓰지 않는다 — CIEDE2000 을 직접 짰다)

중요한 전제(한계) — 이 코드가 확인하지 '못하는' 것
-----------------------------------------------
  * 관절점 자체(data/pose_*.json)는 다시 뽑지 않는다. 관절점은 YOLO11x-pose(갤러리 그림)와
    rtmlib(원본, 로컬 서버)로 미리 뽑아 둔 '입력 데이터'로 본다. 검출 모델 가중치가 저장소에 없기 때문.
  * 0점·100점이 되는 값(30, 20, 0.6 등)과 비율 기준 0.80~1.30 은 '예시값'이다. 이 코드는 그 값으로
    계산이 맞게 되었는지를 확인할 뿐, 그 값이 옳은지는 확인하지 않는다.
  * 그림의 수위·적합성은 판단하지 않는다(갤러리 방침). 변화 카드(GPT가 적은 사실)가 오면 그래프에
    노드가 하나 더 붙는다(아래 Finding:rating_change 참고).
"""
import argparse, collections, html, json, math, os, random, re, sys, time
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")


# =========================================================================================
# 1부. 온톨로지 — 분석에 나오는 모든 개념과 그 관계
# =========================================================================================
#
# 노드 종류(kind)
#   Dataset     : 저장소에 있는 입력 데이터(그림 폴더, 관절점 JSON, 프롬프트 기록)
#   Feature     : 그림 한 장에서 뽑는 값(색 분포, 인물 상자, 몸 돌림, 얼굴/어깨, 가장자리 띠)
#   Item        : 점수 항목(색감 · 구도 · 카메라 · 포즈 · 배경 · 비율)
#   Method      : 항목을 재는 계산 방법(공식)
#   EvalType    : 평가 꼴(회귀형 / 분류형)
#   MethodKind  : 방법의 성격(표준 / 표준 + 조정 / 자체)
#   Reference   : 방법의 근거 문헌
#   Scale       : 항목끼리 견주게 맞추는 눈금(0점·100점 기준)
#   Aggregate   : 그림 여러 장을 하나로 모으는 값(중앙값, 통과율, 전체 평균)
#   Fact        : 데이터에서 세는 사실(머리 점이 빠진 원본 수, '정면 눈높이' 문장 수 등)
#   Finding     : 페이지가 말하는 결론(색감은 로컬 + 화풍이 더 높다 등) — 검증할 주장
#   Limitation  : 방법의 한계(페이지의 '주의할 점')
#
# 관계(rel)
#   derivedFrom : A는 B에서 계산된다            → 실행 순서를 정한다(B 먼저)
#   measuredBy  : 항목 A는 방법 B로 잰다
#   basedOn     : 방법 A는 문헌 B에 근거한다
#   kindOf      : 방법 A의 성격(표준 / 표준+조정 / 자체)
#   evalType    : 항목 A의 평가 꼴(회귀형 / 분류형)
#   calibratedBy: 항목 A의 원점수는 눈금 B로 맞춘다
#   supports    : 사실·집계 A가 결론 B를 받친다
#   limitedBy   : 방법 A에는 한계 B가 있다
# -----------------------------------------------------------------------------------------

Node = collections.namedtuple("Node", "id kind label desc")
Edge = collections.namedtuple("Edge", "src rel dst")


class Ontology:
    """노드와 엣지를 담는 작은 그래프. 실행 순서·내보내기·검사를 모두 여기서 한다."""

    def __init__(self):
        self.nodes, self.edges = {}, []

    def node(self, id, kind, label, desc=""):
        assert id not in self.nodes, f"노드 중복: {id}"
        self.nodes[id] = Node(id, kind, label, desc)
        return id

    def edge(self, src, rel, dst):
        # 선언 실수(없는 노드를 가리킴)를 바로 잡아낸다
        assert src in self.nodes and dst in self.nodes, f"없는 노드를 잇는 엣지: {src} -{rel}-> {dst}"
        self.edges.append(Edge(src, rel, dst))

    def out(self, src, rel):
        return [e.dst for e in self.edges if e.src == src and e.rel == rel]

    def topo(self):
        """derivedFrom 엣지로 위상 정렬(Kahn 알고리즘). 고리가 있으면 실패 = 선언이 잘못됨."""
        deps = {n: set(self.out(n, "derivedFrom")) for n in self.nodes}
        order, ready = [], sorted(n for n, d in deps.items() if not d)
        while ready:
            n = ready.pop(0); order.append(n)
            for m, d in deps.items():
                if n in d:
                    d.discard(n)
                    if not d and m not in order and m not in ready:
                        ready.append(m); ready.sort()
        assert len(order) == len(self.nodes), "derivedFrom 에 고리가 있다"
        return order

    def check(self):
        """그래프가 스스로 지켜야 할 규칙. 위반하면 분석 설명이 빠진 것이다."""
        errs = []
        for n in self.nodes.values():
            if n.kind == "Item":
                if not self.out(n.id, "measuredBy"): errs.append(f"{n.id}: 재는 방법(measuredBy)이 없다")
                if not self.out(n.id, "evalType"): errs.append(f"{n.id}: 회귀형/분류형(evalType)이 없다")
            if n.kind == "Method":
                if not self.out(n.id, "kindOf"): errs.append(f"{n.id}: 표준/자체 표시(kindOf)가 없다")
                k = self.out(n.id, "kindOf")
                if k and k[0] in ("Kind:std", "Kind:mix") and not self.out(n.id, "basedOn"):
                    errs.append(f"{n.id}: 표준 방식인데 근거 문헌(basedOn)이 없다")
                if not self.out(n.id, "limitedBy"): errs.append(f"{n.id}: 한계(limitedBy)가 적혀 있지 않다")
        return errs

    def export_jsonld(self, path):
        doc = {"@context": {"@vocab": "https://adminmrobo.github.io/fruitfly-lab-gpt-image-gallery/ontology#",
                            "label": "http://www.w3.org/2000/01/rdf-schema#label"},
               "@graph": [dict({"@id": n.id, "@type": n.kind, "label": n.label, "desc": n.desc},
                               **{r: self.out(n.id, r) for r in sorted({e.rel for e in self.edges if e.src == n.id})})
                          for n in self.nodes.values()]}
        json.dump(doc, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def export_mermaid(self, path):
        sid = lambda s: re.sub(r"[^A-Za-z0-9_]", "_", s)
        shape = {"Dataset": ("[(", ")]"), "Item": ("([", "])"), "Reference": ("[/", "/]"), "Finding": ("{{", "}}")}
        L = ["flowchart LR"]
        for n in self.nodes.values():
            a, b = shape.get(n.kind, ("[", "]"))
            L.append(f'  {sid(n.id)}{a}"{n.kind}: {n.label}"{b}')
        for e in self.edges:
            if e.rel in ("derivedFrom",):
                L.append(f"  {sid(e.dst)} --> {sid(e.src)}")
            elif e.rel in ("measuredBy", "basedOn", "calibratedBy", "supports"):
                L.append(f"  {sid(e.src)} -. {e.rel} .-> {sid(e.dst)}")
        open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")


def build_ontology():
    O = Ontology()
    N = O.node
    # --- 입력 데이터 ---------------------------------------------------------------
    N("Data:img_gpt", "Dataset", "GPT 완성본 그림", "img/full/*.webp, 328장 — 정답(기준) 역할")
    N("Data:img_loc", "Dataset", "로컬 그림", "img/local/*.webp — 예측 1")
    N("Data:img_st", "Dataset", "로컬 + 화풍 그림", "img/style_local/*.webp — 예측 2")
    N("Data:pose", "Dataset", "관절점 JSON", "data/pose_full|pose_local|pose_style_local.json, COCO 17점 [x,y,신뢰도]")
    N("Data:pose_src", "Dataset", "원본 관절점", "data/pose.json — 원본 82장(원본 그림은 싣지 않음)")
    N("Data:prompts", "Dataset", "로컬 프롬프트 기록", "data/style_local.json · data/local.json")
    N("Data:scores", "Dataset", "저장된 점수", "data/scores.json — tools/score.py 결과(대조 대상)")
    N("Data:page", "Dataset", "분석 페이지", "analysis.html — 대조 대상")
    N("Data:change", "Dataset", "변화 카드", "data/change/src_*.json 328개 — GPT(gpt-5.5)가 GPT · 로컬 · 로컬 + 화풍 세 그림을 보고 적은 사실")
    # --- 그림 한 장에서 뽑는 특징 -------------------------------------------------------
    N("Feat:hs", "Feature", "색상 × 채도 분포", "128px 폭으로 줄인 뒤 HSV 색상 18 × 채도 8 = 144묶음 히스토그램, 합 1")
    N("Feat:box", "Feature", "인물 상자", "신뢰도 0.3 넘는 관절점 5개 이상을 감싸는 상자(그림 크기로 나눈 0~1 좌표)")
    N("Feat:turn", "Feature", "몸 돌림 · 어깨 기울기", "어깨너비 ÷ (어깨 가운데~엉덩이 가운데 길이), 어깨선 각도")
    N("Feat:kp", "Feature", "관절점(픽셀)", "관절점 JSON 좌표를 그림 픽셀 크기로 옮긴 값")
    N("Feat:face", "Feature", "얼굴 높이 · 어깨너비", "lbpcascade_animeface 로 찾은 가장 큰 얼굴 상자 높이, 두 어깨점 거리")
    N("Feat:ring", "Feature", "가장자리 띠", "64px 폭 그림의 바깥 8% 띠 — 평균 Lab 색, 밝기 표준편차")
    for s, lab in (("gpt", "GPT"), ("loc", "로컬"), ("st", "로컬 + 화풍")):
        N(f"Feat:set_{s}", "Feature", f"{lab} 특징 묶음", "위 특징을 그림마다 모은 것")
    # --- 평가 꼴 · 방법의 성격 --------------------------------------------------------------
    N("Eval:regression", "EvalType", "회귀형 평가", "정답과 예측의 차이 크기를 0~100점으로 바꿔 중앙값")
    N("Eval:classification", "EvalType", "분류형 평가", "통과/불통과로 나눠 통과한 장 수 ÷ 전체")
    N("Kind:std", "MethodKind", "표준 방식", "문헌 정의를 그대로 씀")
    N("Kind:mix", "MethodKind", "표준 + 조정", "표준 공식에 이 갤러리의 범위·기준을 더함")
    N("Kind:own", "MethodKind", "자체 방식", "이 갤러리에서 정한 방법·예시값")
    # --- 근거 문헌 -------------------------------------------------------------------------
    N("Ref:swain1991", "Reference", "Swain & Ballard 1991, Color Indexing", "IJCV 7(1) 11–32, 색 히스토그램 교집합")
    N("Ref:coco_iou", "Reference", "Lin 외 2014, Microsoft COCO", "IoU 기반 검출 평가")
    N("Ref:coco_oks", "Reference", "COCO Keypoint Evaluation", "OKS 정의, 관절점별 허용 폭 σ")
    N("Ref:humansd", "Reference", "Ju 외 2023, HumanSD", "생성 그림에서 포즈를 다시 뽑아 평가")
    N("Ref:readout", "Reference", "Luo 외 2024, Readout Guidance", "생성 그림 포즈를 PCK로 평가")
    N("Ref:humanart", "Reference", "Ju 외 2023, Human-Art", "그림 속 인물에서 관절점 모델 성능 저하")
    N("Ref:ciede", "Reference", "Sharma·Wu·Dalal 2005, CIEDE2000", "Color Res. Appl. 30(1) 21–30, 색 차이 공식과 시험 자료")
    N("Ref:animeface", "Reference", "nagadomi, lbpcascade_animeface", "애니 얼굴 검출기(MIT)")
    # --- 방법 --------------------------------------------------------------------------------
    N("M:hist_inter", "Method", "히스토그램 교집합 × 100", "Σ min(GPT 분포, 예측 분포) × 100")
    N("M:iou", "Method", "인물 상자 IoU × 100", "겹친 넓이 ÷ 합친 넓이 × 100")
    N("M:turn_tilt", "Method", "몸 돌림·기울기 차이", "½(100 − Δ돌림/0.6×100) + ½(100 − Δ기울기/30°×100), 0 아래는 0")
    N("M:oks", "Method", "OKS × 100 (위치·크기 맞춘 뒤)", "예측 인물을 GPT 인물 상자의 가운데·키에 맞춘 뒤 COCO OKS")
    N("M:head_ratio", "Method", "얼굴 높이 ÷ 어깨너비 판정", "0.80~1.30 안이면 통과")
    N("M:ring_ciede", "Method", "가장자리 CIEDE2000 + 무늬 차이", "½(100 − ΔE00/30×100) + ½(100 − Δ무늬/20×100)")
    # --- 한계 ---------------------------------------------------------------------------------
    N("Lim:color_only", "Limitation", "색만 봄", "선·질감 화풍은 들어가지 않음(CSD 등 별도)")
    N("Lim:kp_missing", "Limitation", "관절점 누락", "손·발을 못 잡으면 상자가 작아지고, 두 명이면 앞쪽 한 명만 봄")
    N("Lim:no_pitch", "Limitation", "카메라 높이 못 잡음", "올려다보는 앵글은 이 방법으로 잘 안 잡힘 → 변화 카드로 보충")
    N("Lim:oks_strict", "Limitation", "OKS가 엄격함", "같은 원본 GPT끼리도 원점수 50 안팎 → 눈금 점수로 봄")
    N("Lim:pose_input", "Limitation", "관절점은 입력 데이터", "이 코드는 관절점을 다시 뽑지 않음")
    N("Lim:sit_side", "Limitation", "앉은 자세·옆모습", "어깨너비가 줄어 비율이 커질 수 있음, 못 찾은 그림은 세지 않음")
    N("Lim:ring_person", "Limitation", "띠에 인물이 들어감", "인물이 화면 끝까지 차면 배경이 아님")
    # --- 항목 ---------------------------------------------------------------------------------
    for i, lab in (("color", "화풍(색감)"), ("comp", "구도"), ("cam", "카메라"), ("pose", "포즈"), ("bg", "배경"), ("ratio", "비율")):
        N(f"Item:{i}", "Item", lab)
    # --- 눈금 · 집계 ------------------------------------------------------------------------
    N("Scale:calib", "Scale", "0점·100점 눈금", "0점 = 다른 원본 GPT끼리 중앙값, 100점 = 같은 원본·다른 캐릭터 GPT끼리 중앙값")
    N("Agg:median_raw", "Aggregate", "원점수 중앙값", "항목·묶음별")
    N("Agg:median_n", "Aggregate", "눈금 점수 중앙값", "(원점수 − 0점값) ÷ (100점값 − 0점값) × 100 의 중앙값")
    N("Agg:overall", "Aggregate", "전체 점수", "그림마다 잴 수 있었던 눈금 항목의 평균 → 중앙값")
    N("Agg:pass_rate", "Aggregate", "비율 통과율", "통과 ÷ 잴 수 있었던 장 수")
    # --- 사실 --------------------------------------------------------------------------------
    N("Fact:head_missing", "Fact", "머리 점이 빠진 원본", "원본 관절점에서 코·눈·귀 중 신뢰도 0.3 넘는 점이 2개 미만")
    N("Fact:eye_level", "Fact", "'정면 눈높이' 문장 수", "로컬 + 화풍 프롬프트에 'eye-level camera, facing the camera'")
    N("Fact:no_guide", "Fact", "포즈 가이드 없이 그린 그림", "로컬 작업의 참고 그림에 pose 가 없는 원본")
    # --- 결론(검증할 주장) ------------------------------------------------------------------
    N("Find:color_st_better", "Finding", "색감은 로컬 + 화풍이 더 높다", "중앙값이 높고, 더 높은 그림이 60% 넘음")
    N("Find:lowest_item", "Finding", "가장 낮은 항목", "로컬 = 색감, 로컬 + 화풍 = 포즈 (눈금 점수)")
    N("Find:pose_reasons", "Finding", "포즈가 낮은 까닭 세 가지", "관절점 추출 한계 · 가이드 없음 · 정면 눈높이 문장")
    N("Find:rating_change", "Finding", "수위 차이로 달라진 점", "변화 카드로 검증: 구도 점수 차이, 앵글은 프롬프트 탓, 체형·옷 길이는 모델 성향")

    E = O.edge
    # 특징은 데이터에서 계산된다
    for f in ("Feat:hs", "Feat:ring", "Feat:face"):
        for d in ("Data:img_gpt", "Data:img_loc", "Data:img_st"): E(f, "derivedFrom", d)
    for f in ("Feat:box", "Feat:turn", "Feat:kp", "Feat:face"): E(f, "derivedFrom", "Data:pose")
    for s in ("gpt", "loc", "st"):
        for f in ("Feat:hs", "Feat:box", "Feat:turn", "Feat:kp", "Feat:face", "Feat:ring"): E(f"Feat:set_{s}", "derivedFrom", f)
    # 항목 ↔ 방법 ↔ 문헌 ↔ 한계
    spec = [("color", "M:hist_inter", "Kind:std", ["Ref:swain1991"], ["Lim:color_only"], "Feat:hs", "Eval:regression"),
            ("comp", "M:iou", "Kind:std", ["Ref:coco_iou"], ["Lim:kp_missing"], "Feat:box", "Eval:regression"),
            ("cam", "M:turn_tilt", "Kind:own", [], ["Lim:no_pitch", "Lim:kp_missing"], "Feat:turn", "Eval:regression"),
            ("pose", "M:oks", "Kind:std", ["Ref:coco_oks", "Ref:humansd", "Ref:readout"], ["Lim:oks_strict", "Lim:pose_input"], "Feat:kp", "Eval:regression"),
            ("bg", "M:ring_ciede", "Kind:mix", ["Ref:ciede"], ["Lim:ring_person"], "Feat:ring", "Eval:regression"),
            ("ratio", "M:head_ratio", "Kind:own", ["Ref:animeface"], ["Lim:sit_side"], "Feat:face", "Eval:classification")]
    for i, m, k, refs, lims, feat, ev in spec:
        E(f"Item:{i}", "measuredBy", m); E(m, "kindOf", k); E(f"Item:{i}", "evalType", ev)
        for r in refs: E(m, "basedOn", r)
        for l in lims: E(m, "limitedBy", l)
        E(m, "derivedFrom", feat)
        for s in ("gpt", "loc", "st"): E(m, "derivedFrom", f"Feat:set_{s}")
        E(f"Item:{i}", "derivedFrom", m)
        if i != "ratio": E(f"Item:{i}", "calibratedBy", "Scale:calib")
    # 눈금은 GPT끼리의 점수에서, 집계는 항목·눈금에서
    E("Scale:calib", "derivedFrom", "Feat:set_gpt")
    for i in ("color", "comp", "cam", "pose", "bg"):
        E("Scale:calib", "derivedFrom", f"M:{dict(color='hist_inter', comp='iou', cam='turn_tilt', pose='oks', bg='ring_ciede')[i]}")
        E("Agg:median_raw", "derivedFrom", f"Item:{i}")
    E("Agg:median_n", "derivedFrom", "Agg:median_raw"); E("Agg:median_n", "derivedFrom", "Scale:calib")
    E("Agg:overall", "derivedFrom", "Agg:median_n")
    E("Agg:pass_rate", "derivedFrom", "Item:ratio")
    # 사실
    E("Fact:head_missing", "derivedFrom", "Data:pose_src"); E("Fact:head_missing", "basedOn", "Ref:humanart") if False else None
    E("Fact:eye_level", "derivedFrom", "Data:prompts"); E("Fact:no_guide", "derivedFrom", "Data:prompts")
    # 결론
    E("Find:color_st_better", "derivedFrom", "Item:color"); E("Find:color_st_better", "derivedFrom", "Agg:median_n")
    E("Find:lowest_item", "derivedFrom", "Agg:median_n")
    for f in ("Fact:head_missing", "Fact:eye_level", "Fact:no_guide"):
        E("Find:pose_reasons", "derivedFrom", f); E(f, "supports", "Find:pose_reasons")
    E("Find:rating_change", "derivedFrom", "Find:pose_reasons"); E("Find:rating_change", "derivedFrom", "Data:change")
    E("Find:rating_change", "derivedFrom", "Agg:median_n"); E("Find:rating_change", "derivedFrom", "Data:prompts")
    E("Agg:median_n", "supports", "Find:lowest_item"); E("Agg:median_n", "supports", "Find:color_st_better")
    return O


# =========================================================================================
# 2부. 공식 — score.py 와 따로 새로 짠 계산(독립 재구현)
# =========================================================================================
OK = 0.3                                   # 관절점 신뢰도 문턱(이 값보다 크면 '보인다')
COCO_SIGMA = np.array([.26, .25, .25, .35, .35, .79, .79, .72, .72, .62, .62, 1.07, 1.07, .87, .87, .89, .89]) / 10
# ↑ COCO 공식 평가 코드의 관절점별 허용 폭. 순서: 코, 왼눈, 오른눈, 왼귀, 오른귀, 왼어깨, 오른어깨,
#   왼팔꿈치, 오른팔꿈치, 왼손목, 오른손목, 왼엉덩이, 오른엉덩이, 왼무릎, 오른무릎, 왼발목, 오른발목


def lin(diff, full):
    """차이 0 → 100점, 차이 full → 0점, 그 사이는 직선. 0점 아래로는 내려가지 않는다."""
    return max(0.0, 100.0 - diff / full * 100.0)


def hist_intersection(p, q):
    """두 분포(합이 1)의 겹친 넓이 = Σ min(p_i, q_i). 같으면 1, 전혀 안 겹치면 0. (Swain & Ballard 1991)"""
    p, q = np.asarray(p, float).ravel(), np.asarray(q, float).ravel()
    return float(np.minimum(p, q).sum())


def iou(a, b):
    """상자 [x0, y0, x1, y1] 두 개의 IoU = 겹친 넓이 ÷ (두 넓이의 합 − 겹친 넓이)."""
    iw = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    ih = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = iw * ih
    area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
    return inter / max(1e-6, area(a) + area(b) - inter)


def oks_aligned(g_kp, g_box_px, x_kp, x_box_px):
    """
    COCO OKS 를 '위치·크기 맞춤' 뒤에 계산한다.
      g_kp, x_kp : 17 × [x, y, 신뢰도] (픽셀)
      *_box_px   : 인물 상자 [x0, y0, x1, y1] (픽셀)
    단계
      1) 인물 넓이 s² ≈ GPT 상자 넓이 × 0.53  (COCO 는 분할 면적을 쓰지만 여기엔 분할이 없어 상자로 어림)
      2) 예측 점을 '예측 상자 가운데 기준'으로 k = GPT 상자 키 ÷ 예측 상자 키 배 늘리고 GPT 상자 가운데로 옮김
      3) GPT 에 보이는 점마다 exp(−d² / (2 s² σ²)), 예측에 그 점이 없으면 0
      4) 평균. 쓸 점이 5개 미만이면 None(잴 수 없음)
    """
    area = (g_box_px[2] - g_box_px[0]) * (g_box_px[3] - g_box_px[1]) * 0.53
    k = (g_box_px[3] - g_box_px[1]) / max(1.0, x_box_px[3] - x_box_px[1])
    gc = ((g_box_px[0] + g_box_px[2]) / 2, (g_box_px[1] + g_box_px[3]) / 2)
    xc = ((x_box_px[0] + x_box_px[2]) / 2, (x_box_px[1] + x_box_px[3]) / 2)
    vals = []
    for i in range(17):
        if g_kp[i][2] <= OK:
            continue
        if x_kp[i][2] <= OK:
            vals.append(0.0); continue
        px = gc[0] + (x_kp[i][0] - xc[0]) * k
        py = gc[1] + (x_kp[i][1] - xc[1]) * k
        d2 = (g_kp[i][0] - px) ** 2 + (g_kp[i][1] - py) ** 2
        vals.append(math.exp(-d2 / (2 * area * COCO_SIGMA[i] ** 2)))
    return float(np.mean(vals)) if len(vals) >= 5 else None


def ciede2000(lab1, lab2):
    """
    CIEDE2000 색 차이(ΔE00). 입력은 CIELAB (L 0~100, a, b). Sharma·Wu·Dalal(2005)의 식을 그대로 옮김.
    kL = kC = kH = 1 (보통 쓰는 값).
    """
    L1, a1, b1 = lab1; L2, a2, b2 = lab2
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cb = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h = lambda b, ap: 0.0 if (b == 0 and ap == 0) else math.degrees(math.atan2(b, ap)) % 360
    h1p, h2p = h(b1, a1p), h(b2, a2p)
    dLp, dCp = L2 - L1, C2p - C1p
    if C1p * C2p == 0: dhp = 0.0
    elif abs(h2p - h1p) <= 180: dhp = h2p - h1p
    elif h2p - h1p > 180: dhp = h2p - h1p - 360
    else: dhp = h2p - h1p + 360
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))
    Lbp, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0: hbp = h1p + h2p
    elif abs(h1p - h2p) <= 180: hbp = (h1p + h2p) / 2
    elif h1p + h2p < 360: hbp = (h1p + h2p + 360) / 2
    else: hbp = (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hbp - 30)) + 0.24 * math.cos(math.radians(2 * hbp))
         + 0.32 * math.cos(math.radians(3 * hbp + 6)) - 0.20 * math.cos(math.radians(4 * hbp - 63)))
    dth = 30 * math.exp(-((hbp - 275) / 25) ** 2)
    RC = 2 * math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    SL = 1 + 0.015 * (Lbp - 50) ** 2 / math.sqrt(20 + (Lbp - 50) ** 2)
    SC = 1 + 0.045 * Cbp
    SH = 1 + 0.015 * Cbp * T
    RT = -math.sin(math.radians(2 * dth)) * RC
    return math.sqrt((dLp / SL) ** 2 + (dCp / SC) ** 2 + (dHp / SH) ** 2 + RT * (dCp / SC) * (dHp / SH))


def opencv_lab_to_cielab(c):
    """OpenCV 의 8비트 Lab(L 0~255, a·b 는 +128 이동)을 CIELAB 로 되돌린다."""
    return (c[0] * 100 / 255, c[1] - 128, c[2] - 128)


def calibrate(raw, lo, hi):
    """눈금 점수 = (원점수 − 0점값) ÷ (100점값 − 0점값) × 100. 0 아래·100 위로도 나올 수 있다."""
    return (raw - lo) / (hi - lo) * 100


# =========================================================================================
# 3부. 특징 뽑기 — 그림 한 장 → 특징 묶음  (온톨로지의 Feature 노드들)
# =========================================================================================
_CASC = None


def face_height(img):
    """애니 얼굴 검출: 밝기 고르게 → 축척 1.05, 이웃 4, 최소 크기 max(24, 그림 높이/40). 가장 큰 얼굴의 높이."""
    global _CASC
    if _CASC is None:
        _CASC = cv2.CascadeClassifier(os.path.join(TOOLS, "lbpcascade_animeface.xml"))
    g = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    m = max(24, img.shape[0] // 40)
    fs = _CASC.detectMultiScale(g, 1.05, 4, minSize=(m, m))
    return int(max(fs, key=lambda f: f[2] * f[3])[3]) if len(fs) else None


def features(path, pose):
    """
    그림 경로와 그 그림의 관절점 기록(pose: {"w","h","people"}) → 특징 dict.
    score.py 와 같은 '정의'를 쓰되 코드는 새로 짰다(이 파일이 score.py 를 가져오지 않는다).
    """
    img = cv2.imread(path)
    if img is None:
        return None
    h, w = img.shape[:2]
    f = {"w": w, "h": h}
    # (Feat:hs) 128px 폭으로 줄인 그림의 HSV 색상 18 × 채도 8 히스토그램, 합을 1로
    small = cv2.resize(img, (128, round(128 * h / w)), interpolation=cv2.INTER_AREA)
    hs = cv2.calcHist([cv2.cvtColor(small, cv2.COLOR_BGR2HSV)], [0, 1], None, [18, 8], [0, 180, 0, 256]).ravel()
    f["hs"] = hs / hs.sum()
    # (Feat:ring) 64px 폭 그림의 바깥 8% 띠: 평균 Lab, 밝기 표준편차(0~100으로)
    t = cv2.resize(img, (64, round(64 * h / w)), interpolation=cv2.INTER_AREA)
    b = max(2, round(0.08 * t.shape[1]))
    m = np.ones(t.shape[:2], bool); m[b:-b, b:-b] = False
    lab = cv2.cvtColor(t, cv2.COLOR_BGR2LAB).astype(np.float32)
    f["ring_lab"] = [float(x) for x in lab[m].mean(0)]                      # 반올림하지 않음
    f["ring_detail"] = float(cv2.cvtColor(t, cv2.COLOR_BGR2GRAY)[m].std() / 2.55)
    # (Feat:kp, Feat:box, Feat:turn, Feat:face) 관절점이 있을 때만
    if pose and pose["people"]:
        kp = [[x * w / pose["w"], y * h / pose["h"], c] for x, y, c in pose["people"][0]]
        f["kp"] = kp
        vis = [p for p in kp if p[2] > OK]
        if len(vis) >= 5:
            f["box"] = [min(p[0] for p in vis) / w, min(p[1] for p in vis) / h, max(p[0] for p in vis) / w, max(p[1] for p in vis) / h]
        if kp[5][2] > OK and kp[6][2] > OK:
            sw = math.dist(kp[5][:2], kp[6][:2])
            hips = [kp[i] for i in (11, 12) if kp[i][2] > OK]
            if hips:
                mid_s = ((kp[5][0] + kp[6][0]) / 2, (kp[5][1] + kp[6][1]) / 2)
                mid_h = (sum(p[0] for p in hips) / len(hips), sum(p[1] for p in hips) / len(hips))
                f["turn"] = sw / max(1.0, math.dist(mid_s, mid_h))
            f["tilt"] = math.degrees(math.atan2(kp[6][1] - kp[5][1], kp[6][0] - kp[5][0]))
            fh = face_height(img)
            if fh is not None:
                f["head_sh"] = round(fh / sw, 3)
    return f


def box_px(f):
    b = f["box"]; return [b[0] * f["w"], b[1] * f["h"], b[2] * f["w"], b[3] * f["h"]]


def item_scores(G, X):
    """GPT 특징 G 와 예측 특징 X → 항목별 원점수 dict (잴 수 없는 항목은 빠짐)."""
    out = {"color": hist_intersection(G["hs"], X["hs"]) * 100}
    if "box" in G and "box" in X:
        out["comp"] = iou(G["box"], X["box"]) * 100
    if "turn" in G and "turn" in X:
        dt = abs(G["turn"] - X["turn"])
        dl = abs(G["tilt"] - X["tilt"]); dl = min(dl, 360 - dl)
        out["cam"] = 0.5 * lin(dt, 0.6) + 0.5 * lin(dl, 30)
    if "kp" in G and "kp" in X and "box" in G and "box" in X:
        o = oks_aligned(G["kp"], box_px(G), X["kp"], box_px(X))
        if o is not None:
            out["pose"] = o * 100
    de = ciede2000(opencv_lab_to_cielab(G["ring_lab"]), opencv_lab_to_cielab(X["ring_lab"]))
    out["bg"] = 0.5 * lin(de, 30) + 0.5 * lin(abs(G["ring_detail"] - X["ring_detail"]), 20)
    return out


# =========================================================================================
# 4부. 단계 — 온톨로지 노드마다 하나씩, 그래프 순서로 실행
# =========================================================================================
STEPS = {}


def step(node_id):
    """이 함수가 온톨로지의 어느 노드를 계산하는지 표시하는 꼬리표."""
    def deco(fn):
        STEPS[node_id] = fn; return fn
    return deco


J = lambda f: json.load(open(os.path.join(ROOT, "data", f), encoding="utf-8"))
DIRS = {"gpt": "full", "loc": "local", "st": "style_local"}
POSEF = {"gpt": "pose_full.json", "loc": "pose_local.json", "st": "pose_style_local.json"}


@step("Data:pose")
def s_pose(C):
    C["pose"] = {s: J(f) for s, f in POSEF.items()}
    C["keys"] = list(C["pose"]["gpt"])[: C["quick"] or None]
    return f"관절점 기록 {len(C['pose']['gpt'])}장씩 3묶음, 이번에 재계산할 쌍 {len(C['keys'])}"


@step("Data:pose_src")
def s_pose_src(C):
    C["pose_src"] = J("pose.json"); return f"원본 관절점 {len(C['pose_src'])}장"


@step("Data:prompts")
def s_prompts(C):
    C["sl"], C["loc_jobs"] = J("style_local.json"), J("local.json")
    return f"로컬 + 화풍 프롬프트 {len(C['sl'])} · 로컬 작업 {len(C['loc_jobs'])}"


@step("Data:scores")
def s_scores(C):
    C["scores"] = J("scores.json"); return f"저장된 점수 {len(C['scores']) - 1}쌍 + 눈금"


@step("Data:page")
def s_page(C):
    C["page"] = open(os.path.join(ROOT, "analysis.html"), encoding="utf-8").read(); return f"analysis.html {len(C['page']):,}자"


def _feat_set(C, s):
    out, t0 = {}, time.time()
    for k in C["keys"] if s != "gpt" else C["all_keys"]:
        out[k] = features(os.path.join(ROOT, "img", DIRS[s], k + ".webp"), C["pose"][s].get(k))
    return out, time.time() - t0


@step("Feat:set_gpt")
def s_fg(C):
    # 눈금(0점·100점)은 GPT끼리의 쌍을 모두 써야 하므로 GPT 특징은 --quick 이어도 328장 전부 뽑는다
    C["all_keys"] = list(C["pose"]["gpt"])
    C["F"] = {}
    C["F"]["gpt"], t = _feat_set(C, "gpt"); return f"GPT 특징 {len(C['F']['gpt'])}장 ({t:.0f}초)"


@step("Feat:set_loc")
def s_fl(C):
    C["F"]["loc"], t = _feat_set(C, "loc"); return f"로컬 특징 {len(C['F']['loc'])}장 ({t:.0f}초)"


@step("Feat:set_st")
def s_fs(C):
    C["F"]["st"], t = _feat_set(C, "st"); return f"로컬 + 화풍 특징 {len(C['F']['st'])}장 ({t:.0f}초)"


@step("Scale:calib")
def s_scale(C):
    """
    score.py 의 눈금 만들기와 같은 짝을 같은 순서로 만든다(같은 난수 씨앗 0).
      원본마다 캐릭터 짝 (하루,시아) (시아,모아) (모아,작화선생) (작화선생,하루)
        · 100점 쪽: 같은 원본의 두 캐릭터 GPT 그림
        · 0점 쪽  : 앞 캐릭터의 GPT 그림 ↔ 난수로 고른 다른 원본의 같은 캐릭터 GPT 그림
    """
    random.seed(0)
    F = C["F"]["gpt"]; ch = ["haru", "sia", "moa", "teacher"]
    sids = sorted({k.split("_")[1] for k in C["all_keys"]})
    hi, lo = collections.defaultdict(list), collections.defaultdict(list)
    for n, sid in enumerate(sids):
        for a, b in [(0, 1), (1, 2), (2, 3), (3, 0)]:
            ka, kb = f"src_{sid}_{ch[a]}", f"src_{sid}_{ch[b]}"
            other = sids[(n + 1 + random.randrange(len(sids) - 1)) % len(sids)]
            kc = f"src_{other}_{ch[a]}"
            if F.get(ka) and F.get(kb):
                for i, v in item_scores(F[ka], F[kb]).items(): hi[i].append(v)
            if F.get(ka) and F.get(kc):
                for i, v in item_scores(F[ka], F[kc]).items(): lo[i].append(v)
    C["scale"] = {i: (float(np.median(lo[i])), float(np.median(hi[i]))) for i in ("color", "comp", "cam", "pose", "bg")}
    return "  ".join(f"{i} {a:.1f}→{b:.1f}" for i, (a, b) in C["scale"].items())


def _items(C):
    if "re" in C:
        return
    C["re"] = {}
    for k in C["keys"]:
        G = C["F"]["gpt"].get(k)
        for s in ("loc", "st"):
            X = C["F"][s].get(k)
            if G and X:
                C["re"][(k, s)] = dict(item_scores(G, X))
                C["re"][(k, s)]["_head"] = X.get("head_sh")


for _i, _m in (("color", "M:hist_inter"), ("comp", "M:iou"), ("cam", "M:turn_tilt"), ("pose", "M:oks"), ("bg", "M:ring_ciede"), ("ratio", "M:head_ratio")):
    def _make(i):
        def fn(C):
            _items(C)
            if i == "ratio":
                xs = [v["_head"] for v in C["re"].values() if v["_head"] is not None]
                return f"머리/어깨를 잰 그림 {len(xs)}장"
            xs = [v[i] for v in C["re"].values() if i in v]
            return f"{i}: 잰 쌍 {len(xs)}, 원점수 중앙값 {np.median(xs):.1f}"
        return fn
    STEPS[_m] = _make(_i)


@step("Agg:median_raw")
def s_med_raw(C):
    C["med_raw"] = {s: {i: float(np.median([v[i] for (k, ss), v in C["re"].items() if ss == s and i in v]))
                        for i in ("color", "comp", "cam", "pose", "bg")} for s in ("loc", "st")}
    return json.dumps({s: {i: round(v, 1) for i, v in d.items()} for s, d in C["med_raw"].items()}, ensure_ascii=False)


@step("Agg:median_n")
def s_med_n(C):
    SC = C["scale"]
    C["n"] = {key: {i: calibrate(v[i], *SC[i]) for i in SC if i in v} for key, v in C["re"].items()}
    C["med_n"] = {s: {i: float(np.median([d[i] for (k, ss), d in C["n"].items() if ss == s and i in d])) for i in SC} for s in ("loc", "st")}
    return json.dumps({s: {i: round(v, 1) for i, v in d.items()} for s, d in C["med_n"].items()}, ensure_ascii=False)


@step("Agg:overall")
def s_overall(C):
    C["overall"] = {s: float(np.median([np.mean(list(d.values())) for (k, ss), d in C["n"].items() if ss == s and d])) for s in ("loc", "st")}
    return f"로컬 {C['overall']['loc']:.1f} · 로컬 + 화풍 {C['overall']['st']:.1f}"


@step("Agg:pass_rate")
def s_pass(C):
    C["pass"] = {}
    for s in ("loc", "st"):
        xs = [v["_head"] for (k, ss), v in C["re"].items() if ss == s and v["_head"] is not None]
        C["pass"][s] = (sum(0.8 <= x <= 1.3 for x in xs), len(xs))
    return "  ".join(f"{s} {a}/{b}" for s, (a, b) in C["pass"].items())


@step("Fact:head_missing")
def s_head(C):
    P = C["pose_src"]
    C["fact_head"] = sorted(s for s, v in P.items() if sum(1 for i in range(5) if v["people"] and v["people"][0][i][2] > OK) < 2)
    C["fact_nose"] = sum(1 for v in P.values() if v["people"] and v["people"][0][0][2] > OK)
    return f"코를 찾은 원본 {C['fact_nose']}/{len(P)}, 머리 점 2개 미만 {len(C['fact_head'])}"


@step("Fact:eye_level")
def s_eye(C):
    C["fact_eye"] = sum("eye-level camera, facing the camera" in v.get("prompt", "") for v in C["sl"].values())
    return f"'정면 눈높이' 문장 {C['fact_eye']}/{len(C['sl'])}"


@step("Fact:no_guide")
def s_ng(C):
    C["fact_ng"] = sorted({k.split("_")[1] for k, v in C["loc_jobs"].items() if not any("pose" in r for r in v.get("refs", []))})
    return f"포즈 가이드 없는 원본 {C['fact_ng']}"


@step("Find:color_st_better")
def f_color(C):
    a = C["med_n"]["st"]["color"] > C["med_n"]["loc"]["color"]
    pairs = [(C["re"][(k, "st")]["color"], C["re"][(k, "loc")]["color"]) for k in C["keys"] if (k, "st") in C["re"] and (k, "loc") in C["re"]]
    share = np.mean([x > y for x, y in pairs])
    C["claims"].append(("색감은 로컬 + 화풍이 더 높다(중앙값)", bool(a), f"{C['med_n']['st']['color']:.1f} > {C['med_n']['loc']['color']:.1f}"))
    C["claims"].append(("로컬 + 화풍 색감이 더 높은 그림이 60% 넘는다", bool(share > 0.6), f"{share*100:.0f}%"))
    return f"색감 더 높은 비율 {share*100:.0f}%"


@step("Find:lowest_item")
def f_low(C):
    lab = dict(color="화풍(색감)", comp="구도", cam="카메라", pose="포즈", bg="배경")
    lo = {s: min(C["med_n"][s], key=C["med_n"][s].get) for s in ("loc", "st")}
    C["claims"].append(("가장 낮은 항목: 로컬 = 색감", lo["loc"] == "color", lab[lo["loc"]]))
    C["claims"].append(("가장 낮은 항목: 로컬 + 화풍 = 포즈", lo["st"] == "pose", lab[lo["st"]]))
    return f"로컬 {lab[lo['loc']]} · 로컬 + 화풍 {lab[lo['st']]}"


@step("Find:pose_reasons")
def f_pose(C):
    C["claims"].append(("머리 점이 빠진 원본 59장", len(C["fact_head"]) == 59, str(len(C["fact_head"]))))
    C["claims"].append(("코를 찾은 원본 29장", C["fact_nose"] == 29, str(C["fact_nose"])))
    C["claims"].append(("포즈 가이드 없는 원본 = 529, 549", C["fact_ng"] == ["529", "549"], ",".join(C["fact_ng"])))
    C["claims"].append(("'정면 눈높이' 문장 324/328", C["fact_eye"] == 324, str(C["fact_eye"])))
    return "사실 네 가지 확인"


@step("Data:change")
def s_change(C):
    d = os.path.join(ROOT, "data", "change")
    C["chg"] = {f[:-5]: json.load(open(os.path.join(d, f), encoding="utf-8")) for f in os.listdir(d) if f.endswith(".json")} if os.path.isdir(d) else {}
    return f"변화 카드 {len(C['chg'])}개"


@step("Find:rating_change")
def f_rating(C):
    """
    변화 카드로 페이지 5장의 주장을 다시 확인한다.
      수위 관련 변화 = 체형 강조 줄어듦 · 옷 길어짐 · 다리 더 가림 중 하나 이상 (GPT 판정)
      ① 로컬 + 화풍: 수위 관련 변화가 있는 그림의 구도 눈금 점수 중앙값이 없는 그림보다 낮다(맨-휘트니 U, p < 0.05)
      ② 원본이 눈높이가 아닌데 결과가 눈높이인 비율 ≥ 90% (프롬프트 탓)
      ③ 원본이 정면·눈높이인데도 체형 강조가 줄어든 비율 ≥ 50% (모델 성향)
    재계산 점수(C['n'])를 쓰므로 --quick 이면 일부 쌍만 본다.
    """
    CH = C["chg"]
    if len(CH) < 328:
        C["claims"].append(("변화 카드 검증", None, f"보류 — 카드 {len(CH)}개")); return "보류"
    from scipy.stats import mannwhitneyu
    rated = lambda c: c["body_emphasis"] == "reduced" or c["outfit_length"] == "longer" or c["legs"] == "more covered"
    keys = [k for k in C["keys"] if k in CH and (k, "st") in C["n"] and "comp" in C["n"][(k, "st")]]
    a = [C["n"][(k, "st")]["comp"] for k in keys if rated(CH[k]["st"])]
    b = [C["n"][(k, "st")]["comp"] for k in keys if not rated(CH[k]["st"])]
    p = mannwhitneyu(a, b).pvalue if a and b else 1.0
    C["claims"].append(("로컬 + 화풍: 수위 관련 변화가 있으면 구도 점수가 낮다", bool(np.median(a) < np.median(b) and p < 0.05),
                        f"{np.median(a):.1f} vs {np.median(b):.1f}, p = {p:.3f}"))
    hc = [k for k in CH if CH[k]["ref"]["height"] != "eye"]
    r2 = sum(CH[k]["st"]["height"] == "eye" for k in hc) / len(hc)
    C["claims"].append(("앵글이 눈높이로 바뀐 비율 ≥ 90% (프롬프트 탓)", bool(r2 >= 0.9), f"{r2*100:.0f}%"))
    fe = [k for k in CH if CH[k]["ref"]["height"] == "eye" and CH[k]["ref"]["view"] == "front"]
    r3 = sum(CH[k]["st"]["body_emphasis"] == "reduced" for k in fe) / len(fe)
    C["claims"].append(("정면·눈높이 원본에서도 체형 강조가 줄어든 비율 ≥ 50% (모델 성향)", bool(r3 >= 0.5), f"{r3*100:.0f}%"))
    return f"카드 {len(CH)}개로 주장 3개 확인"


# =========================================================================================
# 5부. 공식 단위 시험 — 페이지의 '숫자로 한 번 해 보기'와 공개 시험값
# =========================================================================================
def unit_tests():
    R = []
    def t(name, got, want, tol):
        R.append((name, abs(got - want) <= tol, f"{got:.4f} (기대 {want}, 허용 ±{tol})"))
    # 색감: 빨강 40·파랑 60 vs 빨강 20·파랑 80 → 0.8
    t("색 히스토그램 교집합 예시", hist_intersection([.4, .6], [.2, .8]), 0.8, 1e-9)
    t("교집합: 같은 분포 = 1", hist_intersection([.1, .2, .7], [.1, .2, .7]), 1.0, 1e-9)
    t("교집합: 안 겹치는 분포 = 0", hist_intersection([1, 0], [0, 1]), 0.0, 1e-9)
    # 구도: 넓이 100짜리 두 상자가 60 겹침 → 60/140
    t("IoU 예시 60 ÷ 140", iou([0, 0, 10, 10], [4, 0, 14, 10]), 60 / 140, 1e-9)
    t("IoU: 같은 상자 = 1", iou([1, 2, 3, 4], [1, 2, 3, 4]), 1.0, 1e-9)
    # 카메라: 돌림 차이 0.30, 기울기 0° → 75점
    t("카메라 예시", 0.5 * lin(0.30, 0.6) + 0.5 * lin(0, 30), 75.0, 1e-9)
    # 포즈: 거리 20px, 넓이 40,000, σ = 0.072 → exp(−0.964…) ≈ 0.381
    t("OKS 한 점 예시", math.exp(-20 ** 2 / (2 * 40000 * 0.072 ** 2)), 0.3812, 5e-4)
    g = [[100 + 10 * i, 200 + 5 * i, 1.0] for i in range(17)]
    t("OKS: 같은 포즈 = 1", oks_aligned(g, [100, 200, 260, 280], g, [100, 200, 260, 280]), 1.0, 1e-9)
    # 위치·크기만 다른 포즈는 맞춘 뒤 1이어야 한다(구도와 포즈를 따로 재는지 확인)
    x = [[50 + 20 * i, 100 + 10 * i, 1.0] for i in range(17)]
    t("OKS: 위치·크기만 다르면 맞춘 뒤 = 1", oks_aligned(g, [100, 200, 260, 280], x, [50, 100, 370, 260]), 1.0, 1e-9)
    # 배경: ΔE00 12 → 60, 무늬 5 → 75 → 67.5
    t("배경 예시", 0.5 * lin(12, 30) + 0.5 * lin(5, 20), 67.5, 1e-9)
    # CIEDE2000: Sharma 외(2005) 시험 자료의 첫 쌍과 일곱째 쌍
    t("CIEDE2000 시험 자료 1번", ciede2000((50, 2.6772, -79.7751), (50, 0, -82.7485)), 2.0425, 1e-4)
    t("CIEDE2000 시험 자료 7번", ciede2000((50, 0, 0), (50, -1, 2)), 2.3669, 1e-4)
    t("CIEDE2000: 같은 색 = 0", ciede2000((60, 10, -5), (60, 10, -5)), 0.0, 1e-9)
    # 눈금: 0.1 → 0점, 47.1 → 100점, 4.9 → 10.2
    t("눈금 맞춤 예시", calibrate(4.9, 0.1, 47.1), 10.21, 0.01)
    # 비율: 150 ÷ 120 = 1.25 → 통과
    R.append(("비율 판정 예시 1.25 통과", 0.8 <= 150 / 120 <= 1.3, "1.25"))
    return R


# =========================================================================================
# 6부. 대조 — 저장된 점수와, 페이지 숫자와
# =========================================================================================
def compare_scores(C):
    """독립 재계산(C['re']) ↔ data/scores.json 의 raw. 저장값은 소수 넷째 자리 반올림이라 허용 차 0.01."""
    S = C["scores"]; diffs = collections.defaultdict(list); miss = collections.Counter()
    for (k, s), v in C["re"].items():
        saved = S.get(k, {}).get(s, {}).get("raw", {})
        for i in ("color", "comp", "cam", "pose", "bg"):
            if (i in v) != (i in saved):
                miss[i] += 1; continue
            if i in v:
                diffs[i].append(abs(v[i] - saved[i]))
    rows = []
    for i in ("color", "comp", "cam", "pose", "bg"):
        d = np.array(diffs[i]) if diffs[i] else np.array([0.0])
        rows.append((i, len(diffs[i]), float(d.max()), int((d > 0.01).sum()), miss[i]))
    sc_rows = [(i, C["scale"][i], tuple(S["_scale"][i][:2])) for i in C["scale"]]
    return rows, sc_rows


def compare_page(C):
    """analysis.html 첫 표에서 숫자를 읽어 다시 계산한 값과 견준다(소수 첫째 자리)."""
    page = C["page"]
    m = re.search(r'<table class="tb"><thead>.*?</table>', page, re.S)
    rows = re.findall(r"<tr><th>([^<]+)</th><td>([-\d.]+)</td><td class=\"nz\">([-\d.]+)</td><td>([-\d.]+)</td><td class=\"nz\">([-\d.]+)</td>", m.group(0))
    lab = {"화풍(색감)": "color", "구도": "comp", "카메라": "cam", "포즈": "pose", "배경": "bg"}
    out = []
    for name, lr, ln, sr, sn in rows:
        i = lab[name]
        for s, raw, nz in (("loc", lr, ln), ("st", sr, sn)):
            out.append((f"{name} {s} 원점수", float(raw), C["med_raw"][s][i]))
            out.append((f"{name} {s} 눈금", float(nz), C["med_n"][s][i]))
    tot = re.search(r'전체\(다섯 항목 평균\)</th><td></td><td class="nz">([-\d.]+)</td><td></td><td class="nz">([-\d.]+)', page)
    out.append(("전체 로컬", float(tot.group(1)), C["overall"]["loc"]))
    out.append(("전체 로컬 + 화풍", float(tot.group(2)), C["overall"]["st"]))
    pr = re.search(r"비율 통과율 \(분류\)</th><td colspan=\"2\">(\d+)/(\d+)[^<]*</td><td colspan=\"2\">(\d+)/(\d+)", page)
    out.append(("통과 장 수 로컬", float(pr.group(1)), C["pass"]["loc"][0]))
    out.append(("통과 장 수 로컬 + 화풍", float(pr.group(3)), C["pass"]["st"][0]))
    return [(n, a, b, abs(a - b) <= 0.05 + 1e-9) for n, a, b in out]   # 페이지는 소수 첫째 자리로 보이므로 ±0.05


# =========================================================================================
# 7부. 실행과 보고서
# =========================================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", type=int, default=0, help="앞 N쌍만 재계산(페이지 대조는 전부일 때만)")
    ap.add_argument("--graph", action="store_true", help="그래프만 내보내기")
    a = ap.parse_args()

    O = build_ontology()
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    O.export_jsonld(os.path.join(ROOT, "data", "analysis_ontology.json"))
    O.export_mermaid(os.path.join(ROOT, "docs", "analysis_ontology.mmd"))
    errs = O.check()
    print(f"[온톨로지] 노드 {len(O.nodes)} · 엣지 {len(O.edges)} · 규칙 위반 {len(errs)}")
    for e in errs: print("   ✗", e)
    if a.graph:
        return

    C = {"quick": a.quick, "claims": []}
    log = []
    order = O.topo()
    for nid in order:
        fn = STEPS.get(nid)
        if fn is None:
            continue                                  # 계산이 없는 노드(문헌·한계·종류 등)는 건너뜀
        t0 = time.time(); msg = fn(C)
        log.append((nid, O.nodes[nid].label, msg, time.time() - t0))
        print(f"[{nid}] {msg}")

    U = unit_tests()
    cs, sc = compare_scores(C)
    full = not a.quick
    P = compare_page(C) if full else []

    ok_unit = all(r[1] for r in U)
    ok_scores = all(r[3] == 0 and r[4] == 0 for r in cs)
    ok_scale = all(abs(x[0] - y[0]) <= 0.001 and abs(x[1] - y[1]) <= 0.001 for _, x, y in sc)
    ok_page = all(r[3] for r in P) if full else None
    ok_claims = all(c[1] in (True, None) for c in C["claims"])

    L = ["# 점수 분석 검증 보고서", "",
         f"- 실행: `python3 tools/verify_analysis.py{' --quick ' + str(a.quick) if a.quick else ''}` · {time.strftime('%Y-%m-%d %H:%M')}",
         f"- 재계산한 쌍: {len(C['keys'])} × 2(로컬, 로컬 + 화풍)", "",
         "## 요약", "",
         "| 검사 | 결과 |", "|---|---|",
         f"| 온톨로지 규칙 | {'통과' if not errs else '위반 ' + str(len(errs))} |",
         f"| 공식 단위 시험 {len(U)}개 | {'통과' if ok_unit else '실패 있음'} |",
         f"| 저장 점수와 독립 재계산 | {'일치' if ok_scores else '차이 있음'} |",
         f"| 눈금(0점·100점) | {'일치' if ok_scale else '차이 있음'} |",
         f"| 페이지 숫자 | {'일치' if ok_page else ('차이 있음' if ok_page is False else '전체 실행에서만 확인')} |",
         f"| 페이지의 주장 | {'모두 맞음(보류 제외)' if ok_claims else '틀린 주장 있음'} |", "",
         "## 1. 온톨로지 실행 순서 (derivedFrom 위상 정렬)", "", "| 노드 | 이름 | 결과 | 초 |", "|---|---|---|---|"]
    L += [f"| `{n}` | {lab} | {E(m)} | {t:.1f} |" for n, lab, m, t in log]
    L += ["", "## 2. 공식 단위 시험", "", "| 시험 | 결과 | 값 |", "|---|---|---|"]
    L += [f"| {n} | {'✓' if ok else '✗'} | {v} |" for n, ok, v in U]
    L += ["", "## 3. 저장 점수(data/scores.json)와 독립 재계산", "", "| 항목 | 비교한 쌍 | 가장 큰 차이 | 0.01 넘는 쌍 | 한쪽만 잰 쌍 |", "|---|---|---|---|---|"]
    L += [f"| {i} | {n} | {mx:.2f} | {bad} | {mi} |" for i, n, mx, bad, mi in cs]
    L += ["", "| 항목 | 다시 잰 눈금(0점 → 100점) | 저장된 눈금 |", "|---|---|---|"]
    L += [f"| {i} | {x[0]:.1f} → {x[1]:.1f} | {y[0]:.1f} → {y[1]:.1f} |" for i, x, y in sc]
    if full:
        L += ["", "## 4. 페이지(analysis.html) 숫자", "", "| 자리 | 페이지 | 다시 계산 | 결과 |", "|---|---|---|---|"]
        L += [f"| {n} | {p:.1f} | {r:.2f} | {'✓' if ok else '✗'} |" for n, p, r, ok in P]
    L += ["", "## 5. 페이지의 주장", "", "| 주장 | 결과 | 값 |", "|---|---|---|"]
    L += [f"| {n} | {'✓' if ok is True else ('보류' if ok is None else '✗')} | {v} |" for n, ok, v in C["claims"]]
    L += ["", "## 6. 이 코드가 확인하지 못하는 것", "",
          "- 관절점 자체(검출 모델 결과)는 다시 뽑지 않았다 — 입력 데이터로 봄.",
          "- 0점·100점이 되는 값과 비율 기준 0.80~1.30 은 예시값이다. 값이 옳은지는 확인 대상이 아니다.",
          "- 수위·적합성은 판단하지 않는다. 변화 카드가 오면 `Find:rating_change` 를 검증한다.", "",
          "## 7. 온톨로지 그림", "", "`docs/analysis_ontology.mmd` (Mermaid), `data/analysis_ontology.json` (JSON-LD 꼴).", "",
          "```mermaid", open(os.path.join(ROOT, "docs", "analysis_ontology.mmd"), encoding="utf-8").read().strip(), "```"]
    open(os.path.join(ROOT, "docs", "verify_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n=== 요약 ===")
    for line in L[7:14]: print(line)
    print("보고서: docs/verify_report.md")


E = lambda s: html.escape(str(s)).replace("|", "\\|")

if __name__ == "__main__":
    main()
