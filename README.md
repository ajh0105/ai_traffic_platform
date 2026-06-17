# AI 스마트 교통 분석 플랫폼

YOLOv8 차량 탐지 · ITS CCTV 실시간 스트림 분석 · Claude / GPT AI 리포트 · WebSocket 대시보드

---

## 🔗 데모 & 배포

| 환경 | 링크 | 설명 |
|------|------|------|
| **GitHub Pages** | [ajh0105.github.io/ai_traffic_platform](https://ajh0105.github.io/ai_traffic_platform/) | 프론트엔드 UI 포트폴리오 확인 |
| **HuggingFace Space** | _(배포 예정)_ | AI 모델 기능 실제 동작 테스트 |

> **GitHub Pages**는 Vue.js 프론트엔드만 정적 배포합니다.  
> 회원가입·분석·AI 리포트 등 **실제 기능 테스트는 HuggingFace Space**에서 백엔드(FastAPI + PostgreSQL)와 함께 구동되는 버전을 이용하세요.

---

## 📌 주요 기능

### 교통 분석
- **YOLOv8n** 차량 탐지 (승용차 / 버스 / 화물차 / 오토바이 4종)
- 영상 업로드 또는 **ITS CCTV HLS 스트림** 직접 분석 (1분 고정)
- 1분 단위 통계 집계 · 혼잡도 3단계 (원활 / 서행 / 정체)
- WebSocket 실시간 진행상황 스트림

### AI 분석 리포트
- **Claude Sonnet 4.6** / **GPT-4o mini** / 템플릿 기반 3종 선택
- 분석 이력 다중 선택 → 통합 리포트 생성
- 생성한 리포트 DB 저장 → 새로고침 후에도 유지
- 같은 세션에서 모델별 리포트 각각 저장 · 탭 전환으로 비교

### ITS CCTV 뷰어
- 국가교통정보센터 Open API 연동
- 지역 · 영상 유형(실시간 HLS / 동영상 / 정지영상) 필터
- **hls.js** 기반 브라우저 내 HLS 스트림 재생

### 기타
- JWT 인증 (24시간 만료 · 401 자동 로그인 페이지 이동)
- 분석 이력 Excel / JSON 내보내기
- 시간대별 교통량 차트

---

## 🛠 기술 스택

| 영역 | 기술 |
|------|------|
| Frontend | Vue 3 · Vite · Pinia · Vue Router · TailwindCSS · hls.js |
| Backend | Python 3.11 · FastAPI · SQLAlchemy 2.0 · WebSocket |
| AI | YOLOv8n (Ultralytics) · Claude Sonnet 4.6 · GPT-4o mini |
| DB / 캐시 | PostgreSQL 16 · Redis 7 |
| 외부 API | 국가교통정보센터 ITS CCTV API |
| 인프라 | Docker Compose · GitHub Actions · GitHub Pages |

---

## ⚙️ 로컬 실행

```bash
# 1. 환경변수 설정
cp common/.env.example common/.env
# common/.env 에서 아래 항목 입력:
#   JWT_SECRET        — 임의 문자열
#   ANTHROPIC_API_KEY — Claude API 키 (https://console.anthropic.com)
#   OPENAI_API_KEY    — OpenAI API 키
#   ITS_API_KEY       — 국가교통정보센터 API 키 (https://openapi.its.go.kr)

# 2. 전체 스택 빌드 & 실행
docker compose up -d --build
```

| 서비스 | 주소 |
|--------|------|
| 프론트엔드 | http://localhost:5173 |
| 백엔드 API | http://localhost:8017 |
| Swagger 문서 | http://localhost:8017/docs |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |

---

## 🚀 GitHub Pages 자동 배포

`main` 브랜치에 push하면 **GitHub Actions**가 자동으로 프론트엔드를 빌드해 GitHub Pages에 배포합니다.

### HuggingFace 백엔드 연결 설정

GitHub 저장소 → **Settings → Secrets and variables → Actions** 에서 시크릿 추가:

| Secret 이름 | 값 |
|-------------|-----|
| `VITE_API_URL` | HuggingFace Space 백엔드 URL (예: `https://ajh0105-ai-traffic-platform.hf.space`) |

시크릿 미설정 시 API 호출은 실패하지만 **프론트엔드 UI는 정상 표시**됩니다.

---

## 📁 프로젝트 구조

```
project18/
├── frontend/          # Vue 3 SPA
│   ├── src/
│   │   ├── views/     # 페이지 컴포넌트
│   │   ├── stores/    # Pinia 상태관리
│   │   ├── router/    # Vue Router (개발: History / 프로덕션: Hash)
│   │   └── api.js     # axios 인스턴스 (401 자동 처리)
│   └── vite.config.js
├── backend/           # FastAPI
│   ├── main.py        # API 엔드포인트
│   ├── models.py      # SQLAlchemy 모델
│   ├── traffic_analyzer.py  # YOLOv8 분석 파이프라인
│   └── requirements.txt
├── common/            # 공통 환경변수 (.env)
├── .github/
│   └── workflows/
│       └── pages.yml  # GitHub Pages 자동 배포
└── docker-compose.yml
```

---

## 주요 API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| `POST` | `/api/v1/auth/signup` | 회원가입 |
| `POST` | `/api/v1/auth/login` | 로그인 |
| `POST` | `/api/v1/analysis/upload` | 교통 영상 업로드 분석 |
| `POST` | `/api/v1/cctv/analyze` | CCTV 스트림 분석 시작 |
| `GET`  | `/api/v1/analysis/{id}/stats` | 세션 통계 조회 |
| `POST` | `/api/v1/ai/report` | AI 리포트 생성 & 저장 |
| `GET`  | `/api/v1/ai/reports` | 저장된 리포트 조회 |
| `GET`  | `/api/v1/cctv/list` | ITS CCTV 목록 |
| `GET`  | `/api/v1/cctv/viewer-list` | CCTV 뷰어용 목록 |
| `GET`  | `/api/v1/export/{format}` | Excel/JSON 내보내기 |
| `WS`   | `/ws/analysis/{id}` | 실시간 분석 WebSocket |
