"""프로젝트 18 — AI 스마트 교통 분석 플랫폼"""
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks, Query
from fastapi.responses import StreamingResponse
import io
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text, func
from database import Base, engine, get_db
from models import User, AnalysisSession, TrafficStat, Camera, AiReport
from schemas import CameraCreate, SignupRequest, LoginRequest, ProfileUpdate, PasswordChange, CCTVAnalyzeRequest
from auth import get_current_user, TokenData, hash_password, verify_password, create_access_token
from traffic_analyzer import analyze_video_file, get_hourly_stats
from contextlib import asynccontextmanager
import json, os
from typing import Dict, Optional

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    # 신규 컬럼 마이그레이션 (기존 DB에 컬럼 추가)
    with engine.connect() as conn:
        for col, typedef in [("cctv_id", "VARCHAR(100)"), ("cctv_name", "VARCHAR(200)")]:
            try:
                conn.execute(text(f"ALTER TABLE analysis_sessions ADD COLUMN {col} {typedef}"))
                conn.commit()
            except Exception:
                conn.rollback()
    yield

app = FastAPI(title="AI 스마트 교통 분석 플랫폼", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

os.makedirs("uploads", exist_ok=True)

@app.post("/api/v1/auth/signup")
def signup(body: SignupRequest, db: Session = Depends(get_db)):
    if db.query(User).filter((User.username == body.username) | (User.email == body.email)).first():
        raise HTTPException(400, detail="이미 사용 중인 사용자명 또는 이메일입니다.")
    user = User(username=body.username, email=body.email, password_hash=hash_password(body.password))
    db.add(user); db.commit(); db.refresh(user)
    token = create_access_token({"user_id": user.id, "username": user.username, "role": "USER"})
    return {"access_token": token, "username": user.username}

@app.post("/api/v1/auth/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        (User.email == body.identifier) | (User.username == body.identifier)
    ).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, detail="아이디 또는 비밀번호가 올바르지 않습니다.")
    token = create_access_token({"user_id": user.id, "username": user.username, "role": "USER"})
    return {"access_token": token, "username": user.username}
ws_clients: Dict[int, WebSocket] = {}

@app.post("/api/v1/analysis/upload")
async def upload_video(background_tasks: BackgroundTasks,
                       location_name: str = "미지정",
                       file: UploadFile = File(...),
                       db: Session = Depends(get_db),
                       cur: TokenData = Depends(get_current_user)):
    content = await file.read()
    path    = f"uploads/{cur.user_id}_{file.filename}"
    with open(path,"wb") as f: f.write(content)
    session = AnalysisSession(user_id=cur.user_id, location_name=location_name,
                               video_path=path, status="QUEUED")
    db.add(session); db.commit(); db.refresh(session)
    background_tasks.add_task(analyze_video_file, session.id, path, db)
    return {"session_id": session.id, "status": "QUEUED",
            "message": "분석이 시작되었습니다."}

@app.get("/api/v1/analysis/{session_id}/status")
async def get_status(session_id: int, db: Session = Depends(get_db),
                     cur: TokenData = Depends(get_current_user)):
    s = db.query(AnalysisSession).filter(AnalysisSession.id==session_id,
                                          AnalysisSession.user_id==cur.user_id).first()
    if not s: raise HTTPException(404)
    return {"id":s.id,"status":s.status,"location_name":s.location_name,
            "total_frames":s.total_frames,"duration_sec":s.duration_sec}

@app.get("/api/v1/analysis/{session_id}/stats")
async def get_stats(session_id: int, db: Session = Depends(get_db),
                    cur: TokenData = Depends(get_current_user)):
    s = db.query(AnalysisSession).filter(AnalysisSession.id==session_id,
                                          AnalysisSession.user_id==cur.user_id).first()
    if not s: raise HTTPException(404)
    stats = (db.query(TrafficStat).filter(TrafficStat.session_id==session_id)
               .order_by(TrafficStat.timestamp).all())
    total_cars = sum(st.car_count+st.bus_count+st.truck_count+st.motorcycle_count for st in stats)
    return {
        "session_id": session_id,
        "location_name": s.location_name,
        "total_vehicles": total_cars,
        "stats": [{"timestamp":str(st.timestamp),"car":st.car_count,"bus":st.bus_count,
                   "truck":st.truck_count,"motorcycle":st.motorcycle_count,
                   "congestion":st.congestion_level} for st in stats]
    }

@app.get("/api/v1/user/profile")
def get_profile(db: Session = Depends(get_db), cur: TokenData = Depends(get_current_user)):
    user = db.query(User).filter(User.id == cur.user_id).first()
    if not user: raise HTTPException(404)
    return {"id": user.id, "username": user.username, "email": user.email,
            "created_at": str(user.created_at)}

@app.put("/api/v1/user/profile")
def update_profile(body: ProfileUpdate, db: Session = Depends(get_db), cur: TokenData = Depends(get_current_user)):
    user = db.query(User).filter(User.id == cur.user_id).first()
    if not user: raise HTTPException(404)
    dup = db.query(User).filter(
        ((User.username == body.username) | (User.email == body.email)),
        User.id != cur.user_id
    ).first()
    if dup: raise HTTPException(400, detail="이미 사용 중인 사용자명 또는 이메일입니다.")
    user.username = body.username
    user.email    = body.email
    db.commit()
    token = create_access_token({"user_id": user.id, "username": user.username, "role": "USER"})
    return {"message": "프로필이 업데이트되었습니다.", "access_token": token, "username": user.username}

@app.put("/api/v1/user/password")
def change_password(body: PasswordChange, db: Session = Depends(get_db), cur: TokenData = Depends(get_current_user)):
    user = db.query(User).filter(User.id == cur.user_id).first()
    if not user or not verify_password(body.current_password, user.password_hash):
        raise HTTPException(401, detail="현재 비밀번호가 올바르지 않습니다.")
    user.password_hash = hash_password(body.new_password)
    db.commit()
    return {"message": "비밀번호가 변경되었습니다."}

@app.get("/api/v1/history")
def get_history(db: Session = Depends(get_db), cur: TokenData = Depends(get_current_user)):
    sessions = (db.query(AnalysisSession)
                .filter(AnalysisSession.user_id == cur.user_id)
                .order_by(AnalysisSession.id.desc()).all())
    result = []
    for s in sessions:
        stats = db.query(TrafficStat).filter(TrafficStat.session_id == s.id).all()
        total = sum(st.car_count + st.bus_count + st.truck_count + st.motorcycle_count for st in stats)
        result.append({
            "id": s.id, "location_name": s.location_name, "status": s.status,
            "total_frames": s.total_frames, "duration_sec": s.duration_sec,
            "created_at": str(s.created_at), "total_vehicles": total,
            "stat_count": len(stats),
            "cctv_id": s.cctv_id, "cctv_name": s.cctv_name,
        })
    return {"sessions": result}

@app.get("/api/v1/history/{session_id}")
def get_history_detail(session_id: int, db: Session = Depends(get_db), cur: TokenData = Depends(get_current_user)):
    s = db.query(AnalysisSession).filter(AnalysisSession.id == session_id,
                                          AnalysisSession.user_id == cur.user_id).first()
    if not s: raise HTTPException(404)
    stats = db.query(TrafficStat).filter(TrafficStat.session_id == session_id).order_by(TrafficStat.timestamp).all()
    return {
        "id": s.id, "location_name": s.location_name, "status": s.status,
        "total_frames": s.total_frames, "duration_sec": s.duration_sec,
        "created_at": str(s.created_at),
        "cctv_id": s.cctv_id, "cctv_name": s.cctv_name,
        "stats": [{"timestamp": str(st.timestamp), "car": st.car_count, "bus": st.bus_count,
                   "truck": st.truck_count, "motorcycle": st.motorcycle_count,
                   "congestion": st.congestion_level} for st in stats]
    }

@app.delete("/api/v1/history/{session_id}")
def delete_history(session_id: int, db: Session = Depends(get_db), cur: TokenData = Depends(get_current_user)):
    s = db.query(AnalysisSession).filter(AnalysisSession.id == session_id,
                                          AnalysisSession.user_id == cur.user_id).first()
    if not s: raise HTTPException(404)
    db.query(TrafficStat).filter(TrafficStat.session_id == session_id).delete()
    db.delete(s)
    db.commit()
    return {"message": "삭제되었습니다."}

@app.get("/api/v1/ai/sessions")
async def ai_sessions(db: Session = Depends(get_db), cur: TokenData = Depends(get_current_user)):
    sessions = db.query(AnalysisSession).filter(AnalysisSession.user_id == cur.user_id).order_by(AnalysisSession.id.desc()).all()
    return {"sessions": [
        {"id": s.id, "location_name": s.location_name, "status": s.status,
         "total_frames": s.total_frames, "duration_sec": s.duration_sec,
         "created_at": str(s.created_at)} for s in sessions
    ]}

def _make_session_key(session_ids_str: Optional[str], session_id: Optional[int] = None) -> str:
    """session_ids 문자열로부터 정렬된 고유 키를 만든다."""
    ids = []
    if session_ids_str:
        try:
            ids = sorted(int(x.strip()) for x in session_ids_str.split(",") if x.strip())
        except ValueError:
            pass
    elif session_id:
        ids = [session_id]
    return ",".join(str(i) for i in ids) if ids else "all"


def _save_report(db: Session, user_id: int, session_key: str, model_type: str, model_name: str, content: str):
    """리포트를 DB에 저장(있으면 덮어쓰기)."""
    from datetime import datetime as _dt
    existing = db.query(AiReport).filter(
        AiReport.user_id     == user_id,
        AiReport.session_key == session_key,
        AiReport.model_type  == model_type,
    ).first()
    if existing:
        existing.content    = content
        existing.model_name = model_name
        existing.created_at = _dt.utcnow()
    else:
        db.add(AiReport(
            user_id=user_id, session_key=session_key,
            model_type=model_type, model_name=model_name, content=content,
        ))
    db.commit()


@app.post("/api/v1/ai/report")
async def generate_ai_report(
    session_id:   Optional[int] = Query(default=None, description="단일 세션 ID (하위호환)"),
    session_ids:  Optional[str] = Query(default=None, description="복수 세션 ID, 쉼표 구분 (예: 1,2,3)"),
    model_choice: str           = Query(default="claude", alias="model", description="claude | gpt | template"),
    db:  Session    = Depends(get_db),
    cur: TokenData  = Depends(get_current_user),
):
    anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
    openai_key    = os.getenv("OPENAI_API_KEY", "")
    GPT_MODEL     = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    SYSTEM_PROMPT = "당신은 교통 분석 전문가입니다. 교통량 데이터를 분석하여 한국어로 핵심 인사이트와 권고사항을 제공하세요."

    def _call_claude(user_content: str):
        if not anthropic_key or anthropic_key in ("your-anthropic-api-key-here", ""):
            return None, None
        try:
            import anthropic as _ant
            msg = _ant.Anthropic(api_key=anthropic_key).messages.create(
                model      = "claude-sonnet-4-6",
                max_tokens = 2048,
                system     = SYSTEM_PROMPT,
                messages   = [{"role": "user", "content": user_content}],
            )
            return "claude-sonnet-4-6", msg.content[0].text
        except Exception as e:
            print(f"[Claude API 오류] {e}")
            return None, None

    def _call_gpt(user_content: str):
        if not openai_key or openai_key in ("your-openai-api-key-here", ""):
            return None, None
        try:
            import openai as _oai
            res = _oai.OpenAI(api_key=openai_key).chat.completions.create(
                model    = GPT_MODEL,
                messages = [{"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user",   "content": user_content}],
            )
            return GPT_MODEL, res.choices[0].message.content
        except Exception as e:
            print(f"[GPT API 오류] {e}")
            return None, None

    def _call_ai(user_content: str):
        if model_choice == "claude":
            return _call_claude(user_content)
        if model_choice == "gpt":
            return _call_gpt(user_content)
        return None, None  # template

    def _build_session_block(s, stats) -> str:
        rows = "\n".join(
            f"{str(st.timestamp)[11:16]} 승용차 {st.car_count}대 버스 {st.bus_count}대 "
            f"화물차 {st.truck_count}대 오토바이 {st.motorcycle_count}대 혼잡도 {st.congestion_level}/3"
            for st in stats
        )
        return f"[세션 #{s.id} · {s.location_name}]\n{rows}"

    # ── 세션 키 계산 ──────────────────────────────────────────
    sess_key = _make_session_key(session_ids, session_id)

    # ── 다중 세션 리포트 ──────────────────────────────────────
    ids = []
    if session_ids:
        try:
            ids = [int(x.strip()) for x in session_ids.split(",") if x.strip()]
        except ValueError:
            raise HTTPException(400, "session_ids 형식 오류 (예: 1,2,3)")
    elif session_id:
        ids = [session_id]

    if ids:
        sess_list = db.query(AnalysisSession).filter(
            AnalysisSession.id.in_(ids),
            AnalysisSession.user_id == cur.user_id,
        ).all()
        if not sess_list:
            raise HTTPException(404)

        if model_choice != "template":
            blocks = []
            for s in sess_list:
                stats = db.query(TrafficStat).filter(
                    TrafficStat.session_id == s.id
                ).order_by(TrafficStat.timestamp).all()
                blocks.append(_build_session_block(s, stats))
            combined = "\n\n".join(blocks)
            prompt = (f"{len(sess_list)}개 세션 통합 분석을 해주세요.\n\n{combined}"
                      if len(sess_list) > 1
                      else f"지점명: {sess_list[0].location_name}\n분석 데이터:\n{blocks[0]}")
            ai_model, text = _call_ai(prompt)
            if text:
                _save_report(db, cur.user_id, sess_key, model_choice, ai_model, text)
                return {"report": text, "source": ai_model}

        # 템플릿 fallback: 세션별 리포트를 구분선으로 이어붙임
        parts = []
        for s in sess_list:
            stats = db.query(TrafficStat).filter(
                TrafficStat.session_id == s.id
            ).order_by(TrafficStat.timestamp).all()
            parts.append(_session_template_report(s, stats))
        text = "\n\n---\n\n".join(parts)
        _save_report(db, cur.user_id, sess_key, "template", "template", text)
        return {"report": text, "source": "template"}

    # ── 전체 세션 리포트 ─────────────────────────────────────
    hourly_data = await get_hourly_stats(db, cur.user_id)
    sessions    = db.query(AnalysisSession).filter(AnalysisSession.user_id == cur.user_id).all()
    hourly      = hourly_data.get("hourly", [])

    if model_choice != "template":
        stats_text = "\n".join([f"{h['hour']}시: 평균 {h['avg_cars']}대, 혼잡도 {h['avg_congestion']}/3" for h in hourly])
        ai_model, text = _call_ai(f"분석 세션 {len(sessions)}건의 시간대별 데이터:\n{stats_text}")
        if text:
            _save_report(db, cur.user_id, "all", model_choice, ai_model, text)
            return {"report": text, "source": ai_model}
    text = _template_report(hourly, sessions)
    _save_report(db, cur.user_id, "all", "template", "template", text)
    return {"report": text, "source": "template"}


@app.get("/api/v1/ai/reports")
async def get_saved_reports(
    session_ids: Optional[str] = Query(default=None),
    db:  Session   = Depends(get_db),
    cur: TokenData = Depends(get_current_user),
):
    """저장된 리포트를 session_key 기준으로 조회. {claude:…, gpt:…, template:…} 형태로 반환."""
    key = _make_session_key(session_ids)
    rows = db.query(AiReport).filter(
        AiReport.user_id     == cur.user_id,
        AiReport.session_key == key,
    ).all()
    result = {}
    for r in rows:
        result[r.model_type] = {
            "id":         r.id,
            "content":    r.content,
            "model_name": r.model_name,
            "created_at": r.created_at.isoformat(),
        }
    return {"reports": result, "session_key": key}


def _session_template_report(session, stats: list) -> str:
    if not stats:
        return (f"## {session.location_name} — 분석 데이터 없음\n\n"
                "통계 데이터가 없습니다. DONE 상태 세션만 리포트를 생성할 수 있습니다.")

    total_car   = sum(st.car_count        for st in stats)
    total_bus   = sum(st.bus_count        for st in stats)
    total_truck = sum(st.truck_count      for st in stats)
    total_moto  = sum(st.motorcycle_count for st in stats)
    total       = total_car + total_bus + total_truck + total_moto

    peak_st    = max(stats, key=lambda s: s.car_count + s.bus_count + s.truck_count + s.motorcycle_count)
    peak_total = peak_st.car_count + peak_st.bus_count + peak_st.truck_count + peak_st.motorcycle_count
    avg_cong   = sum(st.congestion_level for st in stats) / len(stats)
    congested  = sum(1 for st in stats if st.congestion_level >= 2)
    levels     = ["원활", "서행", "혼잡", "정체"]
    pct        = lambda n: f"{n * 100 // max(total, 1)}%"

    lines = [
        f"## {session.location_name} — 세션 분석 리포트", "",
        f"**세션 ID** #{session.id}  ·  "
        f"**분석일** {str(session.created_at)[:16]}  ·  "
        f"**소요** {session.duration_sec}초" if session.duration_sec else
        f"**세션 ID** #{session.id}  ·  **분석일** {str(session.created_at)[:16]}",
        "",
        "### 차량 감지 현황",
        f"- 총 감지 차량: **{total}대**",
        f"- 🚗 승용차: {total_car}대 ({pct(total_car)})",
        f"- 🚌 버스: {total_bus}대 ({pct(total_bus)})",
        f"- 🚛 화물차: {total_truck}대 ({pct(total_truck)})",
        f"- 🏍 오토바이: {total_moto}대 ({pct(total_moto)})",
        "",
        "### 혼잡도 분석",
        f"- 평균 혼잡도: **{levels[round(min(avg_cong, 3))]}** ({avg_cong:.1f}/3)",
        f"- 최고 혼잡 시점: **{str(peak_st.timestamp)[11:16]}** — {peak_total}대 감지",
        f"- 혼잡 구간: {congested}회 / 전체 {len(stats)}개 집계 구간",
        "",
        "### 권고사항",
    ]

    if avg_cong >= 2:
        lines += [
            f"- **{session.location_name}** 지점은 혼잡도가 높습니다. 신호 주기 최적화 및 우회로 안내를 권장합니다.",
            "- 지속적인 모니터링과 CCTV 추가 설치를 검토하세요.",
        ]
    elif avg_cong >= 1:
        lines.append(f"- **{session.location_name}** 지점은 간헐적 서행이 발생합니다. 첨두 시간대 집중 관리를 권장합니다.")
    else:
        lines.append(f"- **{session.location_name}** 지점은 원활한 소통 상태입니다.")

    lines += ["", "> *YOLOv8 탐지 데이터 기반 자동 생성 리포트*"]
    return "\n".join(lines)

def _template_report(hourly: list, sessions: list) -> str:
    if not hourly:
        return "## 분석 데이터 없음\n\n대시보드에서 교통 영상을 업로드하면\nYOLOv8 AI 모델이 자동으로 차량을 감지하고\n시간대별 통계를 생성합니다."

    peak      = max(hourly, key=lambda h: h["avg_cars"])
    low       = min(hourly, key=lambda h: h["avg_cars"])
    total_avg = sum(h["avg_cars"] for h in hourly) // max(len(hourly), 1)
    congested = [h for h in hourly if h["avg_congestion"] >= 2]
    morning   = [h for h in hourly if 7 <= h["hour"] <= 9]
    evening   = [h for h in hourly if 17 <= h["hour"] <= 19]
    levels    = ["원활", "서행", "혼잡", "정체"]

    lines = [
        "## 교통 분석 AI 리포트", "",
        f"**총 분석 세션** {len(sessions)}건 · **데이터 구간** {len(hourly)}개 시간대", "",
        "### 교통량 현황",
        f"- 시간대 평균: **{total_avg}대**",
        f"- 최고 혼잡: **{peak['hour']}시** (평균 {peak['avg_cars']}대)",
        f"- 최저 교통: **{low['hour']}시** (평균 {low['avg_cars']}대)", "",
        "### 혼잡 구간",
    ]
    if congested:
        for h in congested:
            lines.append(f"- {h['hour']}시 → **{levels[min(h['avg_congestion'], 3)]}** ({h['avg_congestion']}/3)")
    else:
        lines.append("- 혼잡 구간 없음 (전 시간대 원활)")

    lines += ["", "### 시간대 패턴"]
    if morning:
        lines.append(f"- 출근(7~9시) 평균 {sum(h['avg_cars'] for h in morning)//len(morning)}대")
    if evening:
        lines.append(f"- 퇴근(17~19시) 평균 {sum(h['avg_cars'] for h in evening)//len(evening)}대")

    lines += [
        "", "### 권고사항",
        f"- {peak['hour']}시 전후 신호 주기 최적화 권장",
        "- 지속적 데이터 수집으로 예측 정확도 향상 가능",
        "", "> *YOLOv8 탐지 데이터 기반 자동 생성 리포트*",
    ]
    return "\n".join(lines)

@app.get("/api/v1/export/csv")
def export_csv(
    session_ids: str = Query(default="", description="쉼표 구분 세션 ID. 비우면 전체"),
    db: Session = Depends(get_db),
    cur: TokenData = Depends(get_current_user),
):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment

    ids = [int(i) for i in session_ids.split(",") if i.strip().isdigit()]
    q   = db.query(AnalysisSession).filter(AnalysisSession.user_id == cur.user_id)
    if ids:
        q = q.filter(AnalysisSession.id.in_(ids))
    sessions = q.all()

    wb = Workbook()
    ws = wb.active
    ws.title = "교통 통계"

    HEADERS = ["세션ID", "지점명", "시각", "승용차", "버스", "화물차", "오토바이", "혼잡도"]
    CONGESTION = ["원활", "서행", "혼잡", "정체"]

    header_font  = Font(name="나눔고딕", bold=True, color="FFFFFF", size=10)
    header_fill  = PatternFill(fill_type="solid", fgColor="2563EB")
    header_align = Alignment(horizontal="center", vertical="center")
    cell_font    = Font(name="나눔고딕", size=10)
    cell_align   = Alignment(horizontal="center", vertical="center")

    # 헤더 행
    for col, h in enumerate(HEADERS, 1):
        c             = ws.cell(row=1, column=col, value=h)
        c.font        = header_font
        c.fill        = header_fill
        c.alignment   = header_align

    # 데이터 행
    row = 2
    for s in sessions:
        stats = db.query(TrafficStat).filter(TrafficStat.session_id == s.id).order_by(TrafficStat.timestamp).all()
        for st in stats:
            values = [s.id, s.location_name, st.timestamp,
                      st.car_count, st.bus_count, st.truck_count,
                      st.motorcycle_count, CONGESTION[min(st.congestion_level, 3)]]
            for col, v in enumerate(values, 1):
                c           = ws.cell(row=row, column=col, value=v)
                c.font      = cell_font
                c.alignment = cell_align
            row += 1

    # 열 너비 자동 조정
    col_widths = [8, 20, 22, 8, 8, 8, 10, 8]
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = w

    # 행 높이
    ws.row_dimensions[1].height = 20
    for r in range(2, row):
        ws.row_dimensions[r].height = 18

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=traffic_stats.xlsx"},
    )

@app.get("/api/v1/export/json")
def export_json(
    session_ids: str = Query(default="", description="쉼표 구분 세션 ID. 비우면 전체"),
    db: Session = Depends(get_db),
    cur: TokenData = Depends(get_current_user),
):
    ids = [int(i) for i in session_ids.split(",") if i.strip().isdigit()]
    q   = db.query(AnalysisSession).filter(AnalysisSession.user_id == cur.user_id)
    if ids:
        q = q.filter(AnalysisSession.id.in_(ids))
    sessions = q.all()

    result = []
    for s in sessions:
        stats = db.query(TrafficStat).filter(TrafficStat.session_id == s.id).order_by(TrafficStat.timestamp).all()
        result.append({
            "session_id": s.id, "location_name": s.location_name,
            "status": s.status, "duration_sec": s.duration_sec,
            "created_at": str(s.created_at),
            "stats": [{"timestamp": str(st.timestamp), "car": st.car_count,
                       "bus": st.bus_count, "truck": st.truck_count,
                       "motorcycle": st.motorcycle_count,
                       "congestion_level": st.congestion_level} for st in stats],
        })

    import json as _json
    content = _json.dumps(result, ensure_ascii=False, indent=2)
    return StreamingResponse(
        iter([content]),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=traffic_stats.json"},
    )

@app.get("/api/v1/dashboard/hourly")
async def hourly_dashboard(db: Session = Depends(get_db),
                            cur: TokenData = Depends(get_current_user)):
    return await get_hourly_stats(db, cur.user_id)

@app.get("/api/v1/user/summary")
def user_summary(db: Session = Depends(get_db), cur: TokenData = Depends(get_current_user)):
    sessions = db.query(AnalysisSession).filter(AnalysisSession.user_id == cur.user_id).all()
    session_ids = [s.id for s in sessions]
    total_vehicles = 0
    if session_ids:
        row = db.query(
            func.coalesce(func.sum(
                TrafficStat.car_count + TrafficStat.bus_count +
                TrafficStat.truck_count + TrafficStat.motorcycle_count
            ), 0)
        ).filter(TrafficStat.session_id.in_(session_ids)).scalar()
        total_vehicles = int(row or 0)
    return {
        "total_sessions":    len(sessions),
        "total_vehicles":    total_vehicles,
        "done_count":        sum(1 for s in sessions if s.status == "DONE"),
        "processing_count":  sum(1 for s in sessions if s.status in ("QUEUED", "PROCESSING")),
    }

def _demo_cctvs(min_x, max_x, min_y, max_y):
    """ITS API 불가 시 bbox 내 데모 CCTV 데이터 반환"""
    all_demo = [
        {"cctvid":"demo-001","cctvname":"강남대로 교차로","cctvurl":"","coordx":"127.0276","coordy":"37.4979","cctvtype":"3"},
        {"cctvid":"demo-002","cctvname":"테헤란로 삼성역","cctvurl":"","coordx":"127.0629","coordy":"37.5088"},
        {"cctvid":"demo-003","cctvname":"종로 광화문","cctvurl":"","coordx":"126.9769","coordy":"37.5759"},
        {"cctvid":"demo-004","cctvname":"올림픽대로 잠실","cctvurl":"","coordx":"127.0999","coordy":"37.5139"},
        {"cctvid":"demo-005","cctvname":"경부고속도로 서초IC","cctvurl":"","coordx":"127.0004","coordy":"37.4696"},
        {"cctvid":"demo-006","cctvname":"강변북로 동호대교","cctvurl":"","coordx":"127.0068","coordy":"37.5260"},
        {"cctvid":"demo-007","cctvname":"서울외곽순환 구리","cctvurl":"","coordx":"127.1305","coordy":"37.5985"},
        {"cctvid":"demo-008","cctvname":"부산 해운대로","cctvurl":"","coordx":"129.1604","coordy":"35.1631"},
        {"cctvid":"demo-009","cctvname":"부산 광안대교","cctvurl":"","coordx":"129.1183","coordy":"35.1497"},
        {"cctvid":"demo-010","cctvname":"인천 인하로","cctvurl":"","coordx":"126.7290","coordy":"37.4500"},
        {"cctvid":"demo-011","cctvname":"대구 달구벌대로","cctvurl":"","coordx":"128.6014","coordy":"35.8714"},
        {"cctvid":"demo-012","cctvname":"광주 무등로","cctvurl":"","coordx":"126.9020","coordy":"35.1595"},
        {"cctvid":"demo-013","cctvname":"대전 둔산대로","cctvurl":"","coordx":"127.3845","coordy":"36.3504"},
    ]
    return [c for c in all_demo
            if min_x <= float(c["coordx"]) <= max_x
            and min_y <= float(c["coordy"]) <= max_y]

@app.get("/api/v1/cctv/list")
def cctv_list(
    road_type: str = Query(default="1", description="1:실시간스트리밍 2:동영상 3:정지영상"),
    min_x: float   = Query(default=126.73),
    max_x: float   = Query(default=127.18),
    min_y: float   = Query(default=37.42),
    max_y: float   = Query(default=37.70),
    cur: TokenData = Depends(get_current_user),
):
    api_key = os.getenv("ITS_API_KEY", "")
    demo    = _demo_cctvs(min_x, max_x, min_y, max_y)

    if not api_key or api_key == "your-its-api-key-here":
        return {"cctvs": demo, "api_key_set": False, "demo": True,
                "message": "ITS_API_KEY 미설정 — 데모 데이터 표시 중"}

    its_msg = ""
    try:
        import requests as req, urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        resp = req.get(
            "https://openapi.its.go.kr:9443/cctvInfo",
            params={"apiKey": api_key, "type": "its", "cctvType": road_type,
                    "minX": min_x, "maxX": max_x, "minY": min_y, "maxY": max_y, "getType": "json"},
            timeout=(5, 15),  # ITS API 응답이 느림 — 최대 20초 대기
            verify=False,
        )
        body = resp.json()
        # 정상 응답: {"response": {"data": [...]}} — header 키 없음
        # 오류 응답: {"header": {"resultCode": 4009, ...}, "body": ""}
        if "response" in body:
            cctvs = body["response"].get("data", []) or []
            if cctvs:
                return {"cctvs": cctvs, "api_key_set": True, "demo": False}
            its_msg = "해당 조건의 CCTV 없음"
        else:
            code = body.get("header", {}).get("resultCode")
            msg  = body.get("header", {}).get("resultMsg", "")
            if code == 4009:
                its_msg = "ITS cctvInfo 서비스 점검 중"
            else:
                its_msg = f"ITS 오류 {code}: {msg}"
    except Exception as e:
        its_msg = str(e)[:80]

    return {"cctvs": demo, "api_key_set": True, "demo": True,
            "message": its_msg}


@app.get("/api/v1/cctv/viewer-list")
def cctv_viewer_list(
    min_x: float = Query(default=126.73),
    max_x: float = Query(default=127.18),
    min_y: float = Query(default=37.42),
    max_y: float = Query(default=37.70),
    cctv_type: str = Query(default="1", description="1:실시간스트리밍 2:동영상 3:정지영상 all:전체"),
    cur: TokenData = Depends(get_current_user),
):
    """CCTV 뷰어용 — cctvurl 포함한 전체 정보 반환"""
    api_key = os.getenv("ITS_API_KEY", "")
    if not api_key or api_key == "your-its-api-key-here":
        return {"cctvs": [], "error": "ITS_API_KEY 미설정", "raw_response": None}

    import requests as req, urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    results = {}
    # cctvType 1·2·3 모두 조회해서 합침
    for ct in (["1","2","3"] if cctv_type == "all" else [cctv_type]):
        try:
            r = req.get(
                "https://openapi.its.go.kr:9443/cctvInfo",
                params={"apiKey": api_key, "type": "its", "cctvType": ct,
                        "minX": min_x, "maxX": max_x,
                        "minY": min_y, "maxY": max_y, "getType": "json"},
                timeout=(5, 20), verify=False,
            )
            body = r.json()
            if "response" in body:
                for c in (body["response"].get("data", []) or []):
                    results[c.get("cctvid", c.get("cctvname",""))] = c
            else:
                code = body.get("header", {}).get("resultCode")
                msg  = body.get("header", {}).get("resultMsg", "")
                if code == 4009:
                    return {"cctvs": [], "error": "ITS CCTV 서비스 점검 중입니다. 잠시 후 다시 시도해주세요.", "raw_response": None}
                return {"cctvs": [], "error": f"ITS 오류 {code}: {msg}", "raw_response": body}
        except Exception as e:
            return {"cctvs": [], "error": "ITS 서버 연결 실패. 잠시 후 다시 시도해주세요.", "raw_response": None}

    return {"cctvs": list(results.values()), "error": None, "raw_response": None}

@app.post("/api/v1/cctv/analyze")
async def analyze_cctv(
    body: CCTVAnalyzeRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    cur: TokenData = Depends(get_current_user),
):
    session = AnalysisSession(
        user_id       = cur.user_id,
        location_name = f"CCTV: {body.cctv_name}",
        video_path    = body.cctv_url,
        status        = "QUEUED",
        cctv_id       = body.cctv_id,
        cctv_name     = body.cctv_name,
    )
    db.add(session); db.commit(); db.refresh(session)
    background_tasks.add_task(analyze_video_file, session.id, body.cctv_url, db, body.duration_sec)
    return {"session_id": session.id, "status": "QUEUED", "message": "CCTV 분석이 시작되었습니다."}

@app.websocket("/ws/analysis/{session_id}")
async def ws_analysis(websocket: WebSocket, session_id: int):
    await websocket.accept()
    ws_clients[session_id] = websocket
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_clients.pop(session_id, None)

if __name__ == "__main__":
    import uvicorn; uvicorn.run("main:app", host="0.0.0.0", port=8017, reload=True)
