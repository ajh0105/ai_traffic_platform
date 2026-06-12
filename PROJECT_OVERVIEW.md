# Project 18 — AI 스마트 교통 분석 플랫폼 개요서

## 1. 프로젝트 목적

교통 CCTV 영상을 업로드하면 YOLOv8 딥러닝 모델이 차량을 자동 탐지·분류하고, 시간대별 교통량과 혼잡도를 통계로 제공하는 풀스택 웹 플랫폼.

---

## 2. 기술 스택

| 영역 | 기술 |
|------|------|
| Frontend | Vue 3, Vite, Pinia, Vue Router, TailwindCSS, Axios |
| Backend | Python 3.11, FastAPI, SQLAlchemy 2.0, Uvicorn |
| AI / 영상처리 | YOLOv8 (ultralytics 8.2), OpenCV headless 4.10 |
| 데이터베이스 | PostgreSQL 16 |
| 캐시 / 브로커 | Redis 7 |
| 인증 | JWT (PyJWT 2.9, bcrypt 5.0) |
| 인프라 | Docker Compose (4-service) |

---

## 3. 아키텍처

```
브라우저
  │  HTTP/WS
  ▼
[Frontend :5173]          Vue 3 SPA — 로그인·대시보드 UI
  │  REST API
  ▼
[Backend :8017]           FastAPI — 인증·영상분석·통계 API
  ├─ [PostgreSQL :5432]   사용자·분석세션·교통통계 영속 저장
  └─ [Redis :6379]        (캐시 예약, 현재 미사용)
```

### 컨테이너 구성 (docker-compose.yml)

| 서비스 | 이미지 | 외부포트 | 역할 |
|--------|--------|----------|------|
| postgres | postgres:16-alpine | 5432 | 메인 DB |
| redis | redis:7-alpine | 6379 | 캐시 / 예약 작업 |
| backend | python:3.11-slim (custom) | 8017→8000 | FastAPI API 서버 |
| frontend | node:20-alpine (custom) | 5173 | Vite 개발 서버 |

---

## 4. 디렉터리 구조

```
project18/
├── backend/
│   ├── main.py            FastAPI 앱 진입점 · 전체 엔드포인트
│   ├── auth.py            인증 모듈 (common 재노출)
│   ├── database.py        SQLAlchemy 엔진 · 세션
│   ├── models.py          ORM 모델 (User, Camera, AnalysisSession, TrafficStat)
│   ├── schemas.py         Pydantic 요청/응답 스키마
│   ├── traffic_analyzer.py YOLOv8 영상 분석 파이프라인
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── views/
│   │   │   ├── LoginView.vue       로그인 · 회원가입 페이지
│   │   │   ├── MainView.vue        로그인 후 메인 허브 페이지
│   │   │   └── TrafficDashboard.vue 영상 업로드 · 결과 조회
│   │   ├── stores/auth.js          Pinia 인증 스토어
│   │   ├── router/index.js         Vue Router 설정
│   │   └── main.js
│   ├── package.json
│   └── Dockerfile
├── common/
│   ├── jwt_utils.py        JWT 발급·검증·bcrypt 해싱 (공유 모듈)
│   ├── response.py         공통 API 응답 포맷 (ApiResponse)
│   └── .env                환경변수 중앙 관리 (커밋 제외)
└── docker-compose.yml
```

---

## 5. 데이터 모델

### users
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | INTEGER PK | |
| username | VARCHAR(50) UNIQUE | 사용자명 |
| email | VARCHAR(100) UNIQUE | 이메일 |
| password_hash | VARCHAR(255) | bcrypt 해시 |
| created_at | DATETIME | |

### analysis_sessions
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | INTEGER PK | |
| user_id | INTEGER | 소유자 |
| location_name | VARCHAR(200) | 촬영 지점명 |
| video_path | TEXT | 서버 내 파일 경로 |
| status | VARCHAR(20) | QUEUED / PROCESSING / DONE / ERROR |
| total_frames | INTEGER | 총 프레임 수 |
| duration_sec | INTEGER | 영상 길이(초) |

### traffic_stats
| 컬럼 | 타입 | 설명 |
|------|------|------|
| id | INTEGER PK | |
| session_id | INTEGER | 분석 세션 |
| timestamp | DATETIME | 집계 시각 |
| car_count | INTEGER | 승용차 수 |
| bus_count | INTEGER | 버스 수 |
| truck_count | INTEGER | 화물차 수 |
| motorcycle_count | INTEGER | 오토바이 수 |
| congestion_level | SMALLINT | 0=원활 1=서행 2=혼잡 3=정체 |

---

## 6. API 엔드포인트

### 인증
| 메서드 | 경로 | 설명 |
|--------|------|------|
| POST | /api/v1/auth/signup | 회원가입 → JWT 반환 |
| POST | /api/v1/auth/login | 로그인 → JWT 반환 |

### 영상 분석
| 메서드 | 경로 | 인증 | 설명 |
|--------|------|------|------|
| POST | /api/v1/analysis/upload | ✅ | 영상 업로드 + 백그라운드 분석 시작 |
| GET | /api/v1/analysis/{id}/status | ✅ | 분석 진행 상태 조회 |
| GET | /api/v1/analysis/{id}/stats | ✅ | 분석 완료 통계 조회 |

### 대시보드
| 메서드 | 경로 | 인증 | 설명 |
|--------|------|------|------|
| GET | /api/v1/dashboard/hourly | ✅ | 내 전체 세션 시간대별 평균 통계 |

### WebSocket
| 경로 | 설명 |
|------|------|
| WS /ws/analysis/{id} | 분석 중 실시간 스트림 (서버 수신 대기 골격 구현) |

---

## 7. AI 분석 파이프라인

```
영상 업로드
    │
    ▼
FastAPI BackgroundTask 실행
    │
    ▼
OpenCV VideoCapture로 프레임 추출
    │
    ▼  (1초마다)
YOLOv8n 추론 → VEHICLE_CLASSES 필터
    {2:car, 3:motorcycle, 5:bus, 7:truck}
    │
    ▼  (1분마다 집계)
TrafficStat DB 저장
    congestion = 차량수 vs [5, 15, 30] 임계값
    │
    ▼
status = DONE
```

- YOLOv8 미설치 시 랜덤 시뮬레이션으로 fallback
- 최초 실행 시 `yolov8n.pt` (~6MB) 자동 다운로드

---

## 8. 환경변수 (common/.env)

| 키 | 기본값 | 설명 |
|----|--------|------|
| JWT_SECRET | dev-local-secret... | JWT 서명 키 (운영 시 반드시 교체) |
| JWT_ALGORITHM | HS256 | |
| DATABASE_URL | postgresql://...@postgres:5432/... | Docker 네트워크용으로 compose에서 오버라이드 |
| REDIS_HOST | redis | |
| REDIS_PORT | 6379 | |
| OPENAI_API_KEY | (미설정) | 향후 GPT-4o 연동용 |
