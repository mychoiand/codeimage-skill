# 선택 사항: AI 이미지 공급자 — 비교와 요령 (2026-11-29 조사·실측)

> 기본은 코드로 그린다. 이 문서는 사용자가 AI 그림을 콕 집어 원할 때만 쓴다(`gen`, `render --ai`).

[English](providers.md) · **한국어**

## 한눈에

| 길 | 계정 | 비용 | 품질 | 장수·속도 | 글자 |
| --- | --- | --- | --- | --- | --- |
| 코드 템플릿·직접 그리기(Chrome) | 없음 | 0 | 디자인 품질은 템플릿 수준, 질감·사진은 못 냄 | 무제한, 장당 1~3초 | 한글 정확 |
| Hugging Face 공개 Space(익명) | 없음 | 0 | 최상(2026 공개 모델) | **하루 약 3회 실행**이면 막힘, 장당 10~60초 | 영문 일부(Qwen), 한글 불가 |
| AI Horde(익명) | 없음 | 0 | SDXL 급(2024 수준) + 무료 2배 확대 | 무제한, **장당 수 분~20분+**(익명은 대기열 맨 뒤) · 안전 필터 오탐 있음 | 불가 |

조사했지만 뺀 것
- Pollinations: 2026-11 현재 익명 요청에 HTTP 402(결제 필요)·503 → 제외.
- Gemini 이미지(gemini-3.1-flash-image 등): 유료(출력 이미지 1M 토큰당 $60, 1K 한 장 약 $0.067) → 제외.
- ChatGPT·Codex 이미지: 구독 사용량 → 제외(사용자 지시).
- Cloudflare Workers AI: 매일 무료 할당(10,000 neurons, FLUX.1 schnell 수백 장)이 있지만 계정·API 토큰 필요 → 사용자가 계정 없이를 골라 제외. 나중에 계정을 만들면 붙일 수 있다.
- Hugging Face 무료 계정 토큰: 하루 무료 GPU 약 5분(공식 문서)으로 늘어나지만 토큰을 만들어야 한다 → 원하면 `HF_TOKEN` 환경 변수 또는 설정 파일(`CODEIMG_API_CONFIG`, 기본 `~/.config/codeimage/api.config`)의 `Huggingface token:` 줄로 쓴다(값을 출력하지 않는다).
- 내 컴퓨터에서 직접 생성: GPU 가 없는 인텔 맥에서는 최신 모델(수 GB)을 CPU 로 돌리면 장당 수 분~수십 분이고 모델 용량도 크다 → 기본 길에서 제외(Apple Silicon·NVIDIA GPU 가 있으면 별도 검토).

## Hugging Face 모델(`--model`)

| 이름 | Space | 특징 | 한도 소모 |
| --- | --- | --- | --- |
| `krea2`(기본) | krea/Krea-2 (Turbo 8단계) | 사진·일러스트 질감 | 작음 |
| `flux2-klein` | black-forest-labs/FLUX.2-klein-9B (4단계) | 빠르고 지시를 잘 따름 | 작음 |
| `qwen` | mcp-tools/Qwen-Image | 구도·여백 지시를 가장 잘 따름(실측), 영문 글자 | 중간 |
| `flux2` | black-forest-labs/FLUX.2-dev (28단계) | 가장 정교한 FLUX | 큼 |
| `minimax` | MiniMaxAI/minimax-h3-image (4MP) | 최고 해상도 | 큼 |
| `krea` · `flux` · `qwen-fast` | 2024~25 모델 | 예비 | 작음 |

- 익명 한도는 모델이 아니라 사용자(IP) 단위다 → Space 를 바꿔도 같이 막힌다. 막히면 몇 시간 뒤 다시, 또는 코드 배경(`plate`)으로 대신한다.
- AI Horde 실측(2026-11-29): 대기 요청 1,044건·작업자 21명일 때 SDXL 한 장에 약 20분 대기 → 안전 필터 오탐으로 빈 그림. 그래서 기본값(`hf`)에서 자동으로 넘어가지 않게 했다(`auto` 를 고르면 넘어간다).
- 실측(같은 프롬프트, 2026-11-29): Qwen-Image 가 "종이 질감·왼쪽 여백" 지시를 유료 Gemini 와 비슷하게 따랐다. FLUX.1 Krea 는 여백을 반대쪽에 두었고, FLUX.1 schnell 은 여백 지시를 무시했다.

## 품질 요령

1. **프롬프트는 영어로, 구체적으로**: 주제 → 재질·화풍 → 구도 → 빛 → 색 → 분위기. `style` 프리셋이 2~4를 채운다.
2. **글자는 그리지 않게**(기본). 제목·숫자는 템플릿으로 얹는다 — 무료 모델은 한글을 못 쓴다.
3. **여백 지정**(`space`): 템플릿 글자가 올라갈 쪽을 비우게 한다. 썸네일 `image` 슬롯은 그림을 오른쪽 칸에 넣으므로 `space` 없이도 된다.
4. **후보 여러 장**(`variants`): AI Horde 로 3~4장 → 모아 보기 → 고른다. Hugging Face 는 한도가 적어 한 장씩.
5. **seed 고정**: 마음에 든 그림의 seed 를 적어 두면 같은 그림을 다시 낸다(Space·모델이 바뀌지 않는 한).
6. **색 맞춤**(`grade`): 여러 공급자의 그림이 섞여도 테마 색으로 살짝 물들이면 한 세트처럼 보인다.
7. **크기**: 결과는 요청 비율로 가운데를 잘라 맞춘다(`fit: cover`). 잘리면 안 되는 그림은 `fit: none` 후 템플릿 `image_fit: contain`.

## 오류 읽기

| 메시지 | 뜻 | 할 일 |
| --- | --- | --- |
| `ZeroGPU quota exceeded` / `the Space returned an error only` | 익명 무료 GPU 한도 | 몇 시간 뒤, 또는 `provider: horde` |
| `request rejected HTTP 4xx/5xx` | Space 가 잠들었거나 바뀜 | 다른 `model`, 잠시 뒤 |
| `AI Horde: not done within … — cancelled` | 대기열이 너무 김 | `--model real`(가벼운 모델) 또는 나중에 |
| `blank image from the safety filter` | Horde 검열 오탐(사람이 없는 그림도 걸린다) | seed·표현을 바꿔 다시, 또는 Hugging Face |
| `blank image from the safety filter` | Horde 검열 | 프롬프트에서 사람 신체 묘사 등을 바꾼다 |

## 적은 무료 한도를 아껴 쓰는 법
- **새 그림 대신 누끼**: AI 그림 한 장 → `cutout`(내 컴퓨터, 무제한) → 피사체를 여러 배치에 다시 쓴다.
- **그림 창고**: 매일 예약 작업으로 `codeimg.py bank fill <queue.json> --max 3` 를 돌려 필요하기 전에 만들어 둔다. `bank:태그` / `bankcut:태그` 로 쓴다.
- **프롬프트 감독 + 모델 고르기**: 항목별 프롬프트(`subject`, `light`, `camera`, `composition` …)와 `model: auto` + `purpose` 로 작업마다 실측상 가장 나은 모델에 보낸다.
