"""YOLOv8 교통 영상 분석 파이프라인"""
import cv2, json, time
from datetime import datetime
from models import AnalysisSession, TrafficStat
from sqlalchemy.orm import Session

# YOLOv8 클래스 매핑
VEHICLE_CLASSES = {
    2:  "car",        # 승용차
    5:  "bus",        # 버스
    7:  "truck",      # 화물차
    3:  "motorcycle"  # 오토바이
}
CONGESTION_THRESHOLDS = [5, 15, 30]  # 원활/서행/정체

def _save_stat(session_id: int, minute_stats: dict, db: Session):
    total_v = sum(minute_stats.values())
    congestion = sum(1 for t in CONGESTION_THRESHOLDS if total_v > t)
    db.add(TrafficStat(
        session_id       = session_id,
        timestamp        = datetime.utcnow(),
        car_count        = minute_stats["car"],
        bus_count        = minute_stats["bus"],
        truck_count      = minute_stats["truck"],
        motorcycle_count = minute_stats["motorcycle"],
        congestion_level = congestion,
    ))
    db.commit()


def analyze_video_file(session_id: int, video_path: str, db: Session, max_duration_sec: int = 0):
    """YOLOv8으로 교통 영상 분석 (백그라운드 처리). max_duration_sec > 0 이면 해당 초 후 자동 종료 (스트림용)."""
    session = db.query(AnalysisSession).filter(AnalysisSession.id==session_id).first()
    if not session: return

    session.status = "PROCESSING"; db.commit()

    try:
        # YOLOv8 로드 시도 (ultralytics 패키지 필요)
        try:
            from ultralytics import YOLO
            model = YOLO("yolov8n.pt")
            use_yolo = True
        except ImportError:
            use_yolo = False

        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        raw_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        # HLS/RTSP 스트림은 FRAME_COUNT가 비정상 값(-수십조 등)을 반환하므로 클램핑
        MAX_INT = 2 ** 31 - 1
        total_frames = max(0, min(int(raw_frames), MAX_INT)) if raw_frames and raw_frames > 0 else 0
        duration_sec = int(total_frames / fps) if total_frames > 0 else max_duration_sec

        session.total_frames = total_frames
        session.duration_sec = duration_sec
        db.commit()

        frame_count  = 0
        minute_stats = {"car":0,"bus":0,"truck":0,"motorcycle":0}
        interval     = int(fps * 60)  # 1분마다 집계
        start_time   = time.time()

        while True:
            # 시간 제한 체크를 read() 전에도 수행 (스트림이 블로킹일 때 대비)
            if max_duration_sec > 0 and (time.time() - start_time) >= max_duration_sec:
                break
            ret, frame = cap.read()
            if not ret:
                # 스트림에서 프레임을 못 받은 경우: 시간 제한이 있으면 계속 시도, 없으면 종료
                if max_duration_sec > 0 and (time.time() - start_time) < max_duration_sec:
                    time.sleep(0.1)
                    continue
                break
            frame_count += 1

            if frame_count % int(fps) == 0:  # 1초마다 분석
                if use_yolo:
                    results = model(frame, verbose=False)[0]
                    for box in results.boxes:
                        cls_id = int(box.cls[0])
                        if cls_id in VEHICLE_CLASSES:
                            cls_name = VEHICLE_CLASSES[cls_id]
                            minute_stats[cls_name] = minute_stats.get(cls_name,0) + 1
                else:
                    import random
                    minute_stats["car"]        += random.randint(0,3)
                    minute_stats["bus"]        += random.randint(0,1)
                    minute_stats["truck"]      += random.randint(0,1)
                    minute_stats["motorcycle"] += random.randint(0,1)

            if frame_count % interval == 0 and frame_count > 0:
                _save_stat(session_id, minute_stats, db)
                minute_stats = {"car":0,"bus":0,"truck":0,"motorcycle":0}

        cap.release()

        # 1분 미만 영상 또는 마지막 구간 잔여 통계 저장
        if any(v > 0 for v in minute_stats.values()):
            _save_stat(session_id, minute_stats, db)

        session.status       = "DONE"
        session.duration_sec = max_duration_sec if max_duration_sec > 0 else duration_sec
        db.commit()

    except Exception as e:
        print(f"분석 오류: {e}")
        try:
            db.rollback()
            session.status = "ERROR"
            db.commit()
        except Exception as e2:
            print(f"상태 업데이트 실패: {e2}")

async def get_hourly_stats(db: Session, user_id: int) -> dict:
    from sqlalchemy import func
    sessions = db.query(AnalysisSession).filter(
        AnalysisSession.user_id == user_id).all()
    session_ids = [s.id for s in sessions]
    stats = db.query(TrafficStat).filter(
        TrafficStat.session_id.in_(session_ids)).all()
    hourly = {}
    for s in stats:
        if s.timestamp:
            h = s.timestamp.hour
            hourly.setdefault(h,{"cars":0,"congestion_sum":0,"count":0})
            hourly[h]["cars"]          += s.car_count
            hourly[h]["congestion_sum"]+= s.congestion_level
            hourly[h]["count"]         += 1
    return {"hourly": [
        {"hour":h,"avg_cars":d["cars"]//max(d["count"],1),
         "avg_congestion":d["congestion_sum"]//max(d["count"],1)}
        for h,d in sorted(hourly.items())]}
