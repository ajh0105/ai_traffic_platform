# 구현 현황 및 사용 가능 여부

> 기준일: 2026-06-09 | 실행 환경: Docker Compose

---

## 전체 요약

| 영역 | 구현 | 동작 |
|------|------|------|
| Docker 실행 환경 | ✅ 완료 | ✅ 정상 |
| 회원가입 / 로그인 | ✅ 완료 | ✅ 정상 |
| 영상 업로드 & 분석 | ✅ 완료 | ✅ 정상 |
| 교통 통계 조회 API | ✅ 완료 | ✅ 정상 |
| 시간대별 대시보드 API | ✅ 완료 | ✅ 정상 |
| 교통 분석 대시보드 UI | ⚠️ 미연결 | ⚠️ 직접 URL 접근 필요 |
| WebSocket 실시간 스트림 | ⚠️ 골격만 | ❌ 미사용 |
| 메인 허브 기능 카드 | ⚠️ 플레이스홀더 | ❌ 클릭 불가 |
| Redis 활용 | ❌ 미구현 | — |
| OpenAI GPT-4o 연동 | ❌ 미구현 | — |
| 카메라 관리 UI | ❌ 미구현 | — |

---

## 상세 현황

### ✅ 완전히 동작하는 기능

#### 인증 (Auth)
- **회원가입** `POST /api/v1/auth/signup`
  - username / email / password 입력 → JWT 발급
  - 중복 username·email 검증
- **로그인** `POST /api/v1/auth/login`
  - 이메일 또는 사용자명으로 로그인 가능
  - 잘못된 자격증명 시 401 반환
- **JWT 보호 라우트**
  - Bearer 토큰 검증 완료
  - 프론트엔드 라우트 가드 (로그인 전 `/login` 리다이렉트)

#### 영상 분석 파이프라인
- **업로드** `POST /api/v1/analysis/upload`
  - multipart/form-data 영상 파일 수신
  - `uploads/` 디렉터리에 저장 (Docker 볼륨으로 영속화)
  - 백그라운드 태스크로 분석 즉시 시작
- **상태 폴링** `GET /api/v1/analysis/{id}/status`
  - QUEUED → PROCESSING → DONE / ERROR 순서 반환
- **결과 조회** `GET /api/v1/analysis/{id}/stats`
  - 1분 단위 차량 유형별 카운트 + 혼잡도 반환
- **YOLOv8 탐지**
  - 승용차(2)·오토바이(3)·버스(5)·화물차(7) 클래스 탐지
  - ultralytics 미설치 환경에서는 랜덤 시뮬레이션으로 fallback
  - 첫 실행 시 `yolov8n.pt` 자동 다운로드 (~6MB)

#### 시간대별 통계
- **대시보드** `GET /api/v1/dashboard/hourly`
  - 내 전체 분석 세션의 시간대별 평균 차량수·혼잡도 반환

#### 인프라
- Docker Compose 4개 컨테이너 정상 기동
- PostgreSQL healthcheck → backend depends_on 순서 보장
- uploads 데이터 Docker named volume으로 컨테이너 재시작에도 유지

---

### ⚠️ 부분 구현 — 직접 접근 필요

#### 교통 분석 대시보드 UI (`TrafficDashboard.vue`)
- **구현 완료**: 영상 업로드 버튼, 지점명 입력, 상태 배지, 통계 테이블
- **문제**: `router/index.js`에 라우트 등록 누락 → 메인 화면에서 이동 불가
- **현재 사용법**: 직접 라우트 추가 후 접근 가능

  ```js
  // frontend/src/router/index.js 에 추가
  { path: '/dashboard', component: () => import('@/views/TrafficDashboard.vue'), meta: { requiresAuth: true } }
  ```

#### WebSocket 실시간 스트림
- **구현 완료**: `WS /ws/analysis/{id}` 서버 엔드포인트 (클라이언트 연결 수락·보관)
- **문제**: 분석 진행 중 서버가 클라이언트로 진행률을 push하는 로직 미구현
- **현재 사용법**: REST API 폴링(3초 간격)으로 대체 동작 중

---

### ❌ 미구현 — 사용 불가

#### 메인 허브 기능 카드 (MainView.vue)
모든 카드의 `action: null` — 클릭해도 아무 동작 없음

| 카드 | 상태 |
|------|------|
| AI 핵심 기능 | ❌ 미구현 |
| 대시보드 | ❌ 라우트 미연결 |
| 설정 | ❌ 미구현 |
| 이력 관리 | ❌ 미구현 |
| API 연동 | ❌ 미구현 |
| 내보내기 | ❌ 미구현 |

#### Redis
- 환경변수·컨테이너는 준비됨
- 백엔드 코드에서 실제 연결·사용 없음 (향후 캐시·큐 용도 예약)

#### OpenAI GPT-4o
- README·`.env`에 `OPENAI_API_KEY` 자리 있음
- 실제 호출 코드 없음

#### 카메라 관리
- `cameras` 테이블·`Camera` 모델 정의됨
- `CameraCreate` 스키마 정의됨
- API 엔드포인트·UI 없음

---

## 접근 방법 (현재 기준)

### 정상 사용 가능한 경로

```
1. http://localhost:5173/login   → 회원가입 후 로그인
2. http://localhost:5173/        → 메인 허브 (기능 카드는 비활성)
3. http://localhost:8017/docs    → Swagger UI — 전체 API 직접 테스트
```

### Swagger에서 분석 테스트 순서

```
1. POST /api/v1/auth/login       → access_token 복사
2. 우측 상단 Authorize 버튼 → Bearer <token> 입력
3. POST /api/v1/analysis/upload  → 영상 파일 업로드
4. GET  /api/v1/analysis/{id}/status  → DONE 될 때까지 폴링
5. GET  /api/v1/analysis/{id}/stats   → 결과 확인
```

---

## 버그 및 수정 이력

| 날짜 | 내용 |
|------|------|
| 2026-06-09 | `libGL.so.1` 누락 → backend Dockerfile에 `libgl1` 추가 |
| 2026-06-09 | `passlib 1.7.4` + `bcrypt 5.0` 비호환 → `bcrypt` 직접 사용으로 교체 |
| 2026-06-09 | auth/signup·login 엔드포인트 누락 → `main.py`에 추가 구현 |
| 2026-06-09 | `uploads/` 컨테이너 재시작 소실 → Docker named volume 추가 |

---

## 다음 구현 우선순위 (제안)

1. **즉시 필요** — `TrafficDashboard` 라우트 등록 (1줄 수정)
2. **고우선순위** — 메인 허브 카드에 대시보드 라우트 연결
3. **중우선순위** — WebSocket push 구현 (분석 진행률 실시간 표시)
4. **선택** — Redis 캐시 적용 (hourly stats 캐싱)
5. **선택** — OpenAI GPT-4o 분석 요약 기능
