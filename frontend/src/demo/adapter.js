import {
  DEMO_TOKEN, DEMO_USER, DEMO_CREDENTIALS,
  DEMO_SESSIONS, DEMO_STATS, DEMO_HOURLY, DEMO_REPORTS, DEMO_CCTV_LIST,
} from './data'

function ok(data, delay = 300) {
  return new Promise(resolve =>
    setTimeout(() => resolve({
      data,
      status: 200,
      statusText: 'OK',
      headers: { 'content-type': 'application/json' },
    }), delay)
  )
}

function err(status, detail, delay = 200) {
  return new Promise((_, reject) =>
    setTimeout(() => reject({ response: { status, data: { detail } } }), delay)
  )
}

export function createDemoAdapter() {
  return function demoAdapter(config) {
    const method = (config.method || 'get').toLowerCase()
    const url    = config.url || ''
    const params = config.params || {}

    // ── 인증 ───────────────────────────────────────────────────
    if (method === 'post' && url.includes('/auth/login')) {
      const body = JSON.parse(config.data || '{}')
      if (
        (body.identifier === DEMO_CREDENTIALS.identifier ||
         body.identifier === 'demo@ai-traffic.io') &&
        body.password === DEMO_CREDENTIALS.password
      ) {
        return ok({ access_token: DEMO_TOKEN, username: DEMO_USER.username })
      }
      return err(401, '데모 계정: demo / demo123')
    }
    if (method === 'post' && url.includes('/auth/signup')) {
      return err(400, '데모 모드에서는 회원가입을 사용할 수 없습니다.')
    }

    // ── 사용자 ─────────────────────────────────────────────────
    if (url.includes('/user/summary')) {
      const done = DEMO_SESSIONS.filter(s => s.status === 'DONE')
      return ok({
        username:     DEMO_USER.username,
        email:        DEMO_USER.email,
        session_count: DEMO_SESSIONS.length,
        done_count:    done.length,
        total_vehicles: done.reduce((a, s) => a + (s.total_vehicles || 0), 0),
      })
    }
    if (url.includes('/user/profile') && method === 'put') {
      return ok({ message: '데모 모드에서는 저장되지 않습니다.' })
    }
    if (url.includes('/user/password') && method === 'put') {
      return err(400, '데모 모드에서는 비밀번호를 변경할 수 없습니다.')
    }

    // ── 세션 / 이력 ────────────────────────────────────────────
    if (url.includes('/history') || url.includes('/ai/sessions')) {
      return ok({ sessions: DEMO_SESSIONS })
    }

    // ── 세션별 통계 ─────────────────────────────────────────────
    const statsMatch = url.match(/\/analysis\/(\d+)\/stats/)
    if (statsMatch) {
      const sid  = parseInt(statsMatch[1])
      const rows = DEMO_STATS[sid] || []
      return ok({ stats: rows.map(r => ({
        timestamp:    r.timestamp,
        car:          r.car,
        bus:          r.bus,
        truck:        r.truck,
        motorcycle:   r.motorcycle,
        congestion:   r.congestion_level,
      })) })
    }

    // ── 대시보드 시간대별 ────────────────────────────────────────
    if (url.includes('/dashboard/hourly')) {
      return ok({ hourly: DEMO_HOURLY })
    }

    // ── AI 리포트 ────────────────────────────────────────────────
    if (method === 'get' && url.includes('/ai/reports')) {
      // session_ids 무관하게 전체 리포트 반환 (데모)
      const saved = DEMO_REPORTS.all
      return ok({ reports: saved, session_key: params.session_ids || 'all' })
    }
    if (method === 'post' && url.includes('/ai/report')) {
      const model = params.model || 'claude'
      const src   = DEMO_REPORTS.all[model]
      return ok({
        report: src?.content || '',
        source: src?.model_name || model,
      }, 1200) // AI 생성 느낌 딜레이
    }

    // ── CCTV ────────────────────────────────────────────────────
    if (url.includes('/cctv/list') || url.includes('/cctv/viewer-list')) {
      return ok({ cctvs: DEMO_CCTV_LIST, error: null })
    }
    if (method === 'post' && url.includes('/cctv/analyze')) {
      return ok({ session_id: 99, status: 'QUEUED', message: '데모 모드: 실제 분석은 실행되지 않습니다.' })
    }

    // ── 영상 업로드 분석 ─────────────────────────────────────────
    if (method === 'post' && url.includes('/analysis/upload')) {
      return ok({ session_id: 99, status: 'QUEUED' }, 800)
    }

    // ── 내보내기 ────────────────────────────────────────────────
    if (url.includes('/export/')) {
      const csv = 'session_id,location_name,timestamp,car,bus,truck,motorcycle,congestion\n' +
        '1,강남대로 교차로,2026-06-10 09:32:00,54,12,9,12,2\n' +
        '2,올림픽대로 잠실IC,2026-06-11 18:15:00,89,18,14,13,3\n'
      return new Promise(resolve => setTimeout(() => resolve({
        data: new Blob([csv], { type: 'text/csv' }),
        status: 200,
        statusText: 'OK',
        headers: { 'content-type': 'text/csv' },
      }), 400))
    }

    // ── 설정 ────────────────────────────────────────────────────
    if (url.includes('/cameras')) {
      return ok({ cameras: [] })
    }

    // fallback
    return ok({})
  }
}
