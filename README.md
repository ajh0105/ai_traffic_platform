# 프로젝트 18 — AI 스마트 교통 분석

## 개요
YOLOv8 차량 탐지 + 실시간 교통량 집계 + 혼잡도 분석 + WebSocket 대시보드

## 실행 방법
```bash
# 1) 환경변수는 common 에서 중앙 관리합니다.
cp common/.env.example common/.env
#   common/.env 에서 JWT_SECRET / OPENAI_API_KEY 등을 설정

# 2) 전체 스택 빌드 & 실행 (postgres + redis + backend + frontend)
docker compose up -d --build
```

| 서비스 | 주소 |
| --- | --- |
| 프론트엔드 (Vue) | http://localhost:5173 |
| 백엔드 API | http://localhost:8017 |
| Swagger 문서 | http://localhost:8017/docs |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |

## 주요 API 엔드포인트
- `POST /api/v1/analysis/upload — 교통 영상 업로드`
- `GET  /api/v1/analysis/{id}/stats — 교통 통계`
- `GET  /api/v1/dashboard/hourly — 시간대별 통계`
- `WS   /ws/analysis/{id} — 실시간 분석 스트림`

## 기술 스택
- **Backend**: Python 3.11, FastAPI, SQLAlchemy, PostgreSQL
- **AI**: OpenAI GPT-4o, LangChain
- **Frontend**: Vue.js 3, Pinia, TailwindCSS
- **인프라**: Docker Compose

## 참고
- `backend/main.py` — FastAPI 엔드포인트
- `backend/requirements.txt` — Python 의존성
- `common/` — 여러 FastAPI 프로젝트가 공유하는 공통 모듈 + 환경변수(`.env`) 중앙 관리
- `docker-compose.yml` — 서비스 구성 (postgres · redis · backend · frontend)
