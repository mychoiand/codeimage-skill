# 템플릿 목록 (codeimg.py templates 와 같은 내용)

[English](templates.md) · **한국어**

모든 템플릿은 theme(mode·accent·font)를 따르고, 16:9·9:16·1:1·4:5 어느 크기에서나 배치를 바꿔 맞춘다. 글자는 상자에 맞춰 자동으로 줄어든다.

## bars

가로 막대 그래프(값 비교). 막대 길이는 실제 값 비율 — 값을 지어내지 말 것.
data: title · kicker · bars(필수, [{label, value(숫자), display(보여 줄 글, 생략하면 value), note}]) · unit(값 뒤 단위)
      caption(출처·조건) · highlight(강조할 막대 번호, 1부터. 생략하면 가장 큰 값) · max(눈금 최댓값, 생략하면 가장 큰 값)

## compare

비교 카드 2~3열(세로 화면은 위아래로 쌓음).
data: title · kicker · columns(필수, [{title, items: [글…], tag(머리 위 작은 꼬리표)}]) · pick(강조할 열 번호, 1부터) · caption

## flow

흐름도: 단계 2~6개를 화살표로 잇는다(가로 화면은 왼→오, 세로 화면은 위→아래).
data: title · kicker · steps(필수, [{label, note}] — label 12자 안팎, note 24자 안팎) · caption(아래 설명) · active(강조할 단계 번호, 1부터)

## list

번호 목록·요약 카드(핵심 정리·체크리스트). 5개 넘으면 가로 화면에서 2열.
data: title · kicker · items(필수, 글 또는 {title, note} 목록, 2~8개) · caption · numbered(true 기본 — false 면 체크 표시)

## plate

글자 없는 배경 그림(영상 배경·슬라이드 배경·카드 바탕). AI 배경 생성 대신 쓴다. 같은 seed → 같은 그림.
data: style — SVG: mesh | waves | grid | rings | dots | rays | blocks(기본 mesh)
             GPU 셰이더: gradient | aurora | silk | nebula | liquid | topo(aurora·nebula 는 theme mode dark 와 어울림)
      seed(숫자·글자) · texture(paper | linen | concrete | noise | clouds | marble — 위에 얹는 표면 질감, 선택)
      quiet(left | right | top | bottom | none — 글자를 올릴 쪽을 차분하게, 기본 left) · intensity(0.3~1, 기본 0.8)
색은 theme 의 bg·accent·accent2·accent3 를 쓴다(theme.mode dark 면 어두운 바탕).

## quote

인용·한 문장 강조 카드.
data: quote(필수) · highlight(강조할 부분) · by(말한 사람·출처) · role(직함·설명) · image(뒤에 깔 그림 "@샷id"·경로) · shade(그림 위 어둡게 덮는 정도 0~0.9, 기본 0.62)

## stat

숫자 하나를 크게(핵심 수치 카드·쇼츠 표지).
data: value(필수, 예 "95.26%") · label(숫자가 뜻하는 것) · kicker · context(한두 줄 설명) · source(출처, 아래 작게)
      trend(up | down — 작은 화살표) · image(뒤에 깔 그림 "@샷id"·경로, 어둡게 덮어 글자를 살린다)

## thumbnail

썸네일·표지·대표 이미지. 큰 제목 + 그림(추상 도형, 그림, 또는 누끼 피사체). 글자는 상자에 맞춰 자동으로 줄어든다.
data: title(필수) · highlight(강조색 부분) · kicker(작은 머리글) · subtitle · badge(알약 꼬리표)
      layout(split | bold | center | poster, 기본 split) · title_style(plain | shadow | outline | marker, 기본 shadow)
      image(그림: "@샷id" 또는 경로) · image_fit(cover | contain) · subject(배치 위에 얹는 누끼 PNG: "@샷id" 또는 경로)
      chips(["글", …] 또는 [{text, sub}] — 토큰 칩) · sticker(기울어진 스티커 글) · number(도형 위 큰 숫자)
      footer(아래 작은 글) · seed(도형 배치) · grain(질감 0~0.2, 기본 0.05) · glow(은은한 배경 빛, 기본 true)
      background(맨 뒤 GPU 셰이더: gradient | aurora | silk | nebula | liquid | topo) · texture(paper | linen | concrete | noise | clouds | marble)
