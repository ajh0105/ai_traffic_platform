// GitHub Pages 데모 모드용 목업 데이터

export const DEMO_TOKEN = 'demo-portfolio-token'
export const DEMO_USER  = { username: 'demo', email: 'demo@ai-traffic.io' }
export const DEMO_CREDENTIALS = { identifier: 'demo', password: 'demo123' }

export const DEMO_SESSIONS = [
  {
    id: 1,
    user_id: 1,
    location_name: '강남대로 교차로',
    status: 'DONE',
    total_frames: 3600,
    duration_sec: 60,
    created_at: '2026-06-10T09:32:00',
    total_vehicles: 87,
    stat_count: 1,
    cctv_id: null,
    cctv_name: null,
    video_path: null,
  },
  {
    id: 2,
    user_id: 1,
    location_name: '올림픽대로 잠실IC',
    status: 'DONE',
    total_frames: 3600,
    duration_sec: 60,
    created_at: '2026-06-11T18:15:00',
    total_vehicles: 134,
    stat_count: 1,
    cctv_id: null,
    cctv_name: null,
    video_path: null,
  },
  {
    id: 3,
    user_id: 1,
    location_name: '테헤란로 삼성역',
    status: 'DONE',
    total_frames: 1800,
    duration_sec: 60,
    created_at: '2026-06-12T07:48:00',
    total_vehicles: 52,
    stat_count: 1,
    cctv_id: null,
    cctv_name: null,
    video_path: null,
  },
  {
    id: 4,
    user_id: 1,
    location_name: 'CCTV: 경부고속도로 서초IC',
    status: 'DONE',
    total_frames: 0,
    duration_sec: 60,
    created_at: '2026-06-13T14:05:00',
    total_vehicles: 201,
    stat_count: 1,
    cctv_id: 'ITS-00124',
    cctv_name: '경부고속도로 서초IC',
    video_path: null,
  },
  {
    id: 5,
    user_id: 1,
    location_name: '광화문 세종대로',
    status: 'DONE',
    total_frames: 3600,
    duration_sec: 60,
    created_at: '2026-06-16T12:00:00',
    total_vehicles: 76,
    stat_count: 1,
    cctv_id: null,
    cctv_name: null,
    video_path: null,
  },
]

// 세션별 분석 통계
export const DEMO_STATS = {
  1: [
    { timestamp: '2026-06-10T09:32:00', car: 54, bus: 12, truck: 9, motorcycle: 12, congestion_level: 2 },
  ],
  2: [
    { timestamp: '2026-06-11T18:15:00', car: 89, bus: 18, truck: 14, motorcycle: 13, congestion_level: 3 },
  ],
  3: [
    { timestamp: '2026-06-12T07:48:00', car: 32, bus: 8,  truck: 5,  motorcycle: 7,  congestion_level: 1 },
  ],
  4: [
    { timestamp: '2026-06-13T14:05:00', car: 134, bus: 24, truck: 28, motorcycle: 15, congestion_level: 3 },
  ],
  5: [
    { timestamp: '2026-06-16T12:00:00', car: 48, bus: 10, truck: 8,  motorcycle: 10, congestion_level: 1 },
  ],
}

// 시간대별 평균 교통량 (서울 도심 패턴)
export const DEMO_HOURLY = [
  { hour: 0,  avg_cars: 3,  avg_congestion: 0 },
  { hour: 1,  avg_cars: 2,  avg_congestion: 0 },
  { hour: 2,  avg_cars: 1,  avg_congestion: 0 },
  { hour: 3,  avg_cars: 1,  avg_congestion: 0 },
  { hour: 4,  avg_cars: 2,  avg_congestion: 0 },
  { hour: 5,  avg_cars: 5,  avg_congestion: 0 },
  { hour: 6,  avg_cars: 18, avg_congestion: 1 },
  { hour: 7,  avg_cars: 52, avg_congestion: 2 },
  { hour: 8,  avg_cars: 89, avg_congestion: 3 },
  { hour: 9,  avg_cars: 54, avg_congestion: 2 },
  { hour: 10, avg_cars: 38, avg_congestion: 1 },
  { hour: 11, avg_cars: 44, avg_congestion: 1 },
  { hour: 12, avg_cars: 48, avg_congestion: 2 },
  { hour: 13, avg_cars: 42, avg_congestion: 1 },
  { hour: 14, avg_cars: 36, avg_congestion: 1 },
  { hour: 15, avg_cars: 41, avg_congestion: 1 },
  { hour: 16, avg_cars: 58, avg_congestion: 2 },
  { hour: 17, avg_cars: 82, avg_congestion: 3 },
  { hour: 18, avg_cars: 93, avg_congestion: 3 },
  { hour: 19, avg_cars: 71, avg_congestion: 2 },
  { hour: 20, avg_cars: 45, avg_congestion: 1 },
  { hour: 21, avg_cars: 30, avg_congestion: 1 },
  { hour: 22, avg_cars: 18, avg_congestion: 0 },
  { hour: 23, avg_cars: 9,  avg_congestion: 0 },
]

// 사전 생성된 AI 리포트
export const DEMO_REPORTS = {
  all: {
    claude: {
      id: 10,
      model_name: 'claude-sonnet-4-6',
      created_at: '2026-06-16T12:30:00',
      content: `## 전체 교통 분석 리포트 — AI 인사이트

### 핵심 요약
분석된 5개 세션(총 550대 차량)을 종합하면, 서울 주요 간선도로의 교통 패턴이 뚜렷한 첨두 시간대 집중 현상을 보입니다.

### 주요 발견사항

**1. 시간대별 혼잡 패턴**
- 오전 첨두 (07:00–09:00): 평균 차량 70대/분, 혼잡도 2–3단계
- 오후 첨두 (17:00–19:00): 평균 차량 82대/분, 혼잡도 3단계 지속
- 심야 (00:00–05:00): 평균 차량 3대/분 이하, 도로 원활

**2. 차종 구성 분석**
- 승용차 비율 약 74% — 대중교통 전환 여지 있음
- 화물차 비율 13% — 경부고속도로 서초IC에서 특히 높음 (14%)
- 오토바이 11% — 도심 구간에서 위험 주행 모니터링 필요

**3. 위험 구간 식별**
- 경부고속도로 서초IC: 혼잡도 3단계, 화물차 혼재로 사고 위험 높음
- 올림픽대로 잠실IC: 퇴근 시간대 134대/분 기록, 병목 현상 심각

### 권고사항
1. **교통 신호 최적화**: 서초IC 진입로 신호 주기를 45→35초로 단축 권고
2. **화물차 시간대 제한**: 첨두 시간대 5톤 이상 화물차 진입 제한 검토
3. **버스 노선 증편**: 강남대로 9호선 연계 급행버스 배차 간격 단축
4. **스마트 차로제**: 올림픽대로 가변 차로 운영으로 방향별 용량 조절

### 결론
현재 모니터링 구간의 교통량은 도로 설계 용량의 약 78%에 달하며, 추가 증가 시 교통 마비 가능성이 있습니다. 실시간 모니터링 확대와 연계 신호 체계 구축을 우선 과제로 권고합니다.`,
    },
    gpt: {
      id: 11,
      model_name: 'gpt-4o-mini',
      created_at: '2026-06-16T12:35:00',
      content: `## 교통 분석 리포트 (GPT-4o mini)

### 데이터 개요
- 분석 세션: 5건 | 총 차량: 550대
- 분석 기간: 2026-06-10 ~ 2026-06-16

### 교통량 분석

**오전 첨두 시간대 (07–09시)**
승용차 위주의 통근 트래픽이 집중됩니다. 강남대로 및 테헤란로 구간의 버스 이용률이 낮아 승용차 의존도가 높습니다.

**오후 첨두 시간대 (17–19시)**
퇴근 트래픽으로 올림픽대로가 가장 높은 혼잡도(3단계)를 기록했습니다. 화물차와 승용차가 혼재하는 경부고속도로 구간이 위험요소입니다.

### 개선 제안
- 출퇴근 시간대 공유차량 우선 차로 지정
- ITS 연계 실시간 우회 경로 안내 시스템 강화
- 야간 시간대(22–06시) 도로 유지보수 집중 배치로 주간 차선 확보`,
    },
    template: {
      id: 12,
      model_name: 'template',
      created_at: '2026-06-16T12:40:00',
      content: `## 교통 분석 리포트 (템플릿 기반)

분석 세션 수: 5건
총 집계 차량: 550대

--- 시간대별 요약 ---
혼잡 첨두: 08시 (89대), 18시 (93대)
원활 구간: 02–05시 (1–2대)

--- 차종별 합계 ---
승용차: 357대 | 버스: 72대 | 화물차: 64대 | 오토바이: 57대

--- 혼잡도 분포 ---
원활(0): 12시간 | 서행(1): 7시간 | 정체(2): 3시간 | 심각(3): 2시간`,
    },
  },
}

export const DEMO_CCTV_LIST = [
  { cctvid:'ITS-00124', cctvname:'경부고속도로 서초IC',  cctvurl:'', cctvtype:'1', cctvformat:'HLS', coordx:'127.0004', coordy:'37.4696' },
  { cctvid:'ITS-00201', cctvname:'강남대로 신논현역',     cctvurl:'', cctvtype:'1', cctvformat:'HLS', coordx:'127.0249', coordy:'37.5044' },
  { cctvid:'ITS-00315', cctvname:'올림픽대로 잠실대교',   cctvurl:'', cctvtype:'1', cctvformat:'HLS', coordx:'127.0900', coordy:'37.5139' },
  { cctvid:'ITS-00422', cctvname:'테헤란로 삼성역',       cctvurl:'', cctvtype:'1', cctvformat:'HLS', coordx:'127.0629', coordy:'37.5088' },
  { cctvid:'ITS-00508', cctvname:'광화문 세종대로',       cctvurl:'', cctvtype:'1', cctvformat:'HLS', coordx:'126.9769', coordy:'37.5759' },
]
