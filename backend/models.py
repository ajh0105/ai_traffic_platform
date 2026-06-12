from sqlalchemy import Column, Integer, String, Text, DateTime, SmallInteger
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True); email = Column(String(100), unique=True)
    password_hash = Column(String(255)); created_at = Column(DateTime, default=datetime.utcnow)

class Camera(Base):
    __tablename__ = "cameras"
    id = Column(Integer, primary_key=True)
    name = Column(String(100)); rtsp_url = Column(Text)
    location = Column(String(200)); status = Column(String(20), default="OFFLINE")
    created_at = Column(DateTime, default=datetime.utcnow)

class AnalysisSession(Base):
    __tablename__ = "analysis_sessions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    location_name = Column(String(200), default="미지정")
    video_path = Column(Text)
    status = Column(String(20), default="QUEUED")
    total_frames = Column(Integer, default=0)
    duration_sec = Column(Integer, default=0)
    created_at   = Column(DateTime, default=datetime.utcnow)
    cctv_id      = Column(String(100), nullable=True)
    cctv_name    = Column(String(200), nullable=True)

class TrafficStat(Base):
    __tablename__ = "traffic_stats"
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    car_count = Column(Integer, default=0)
    bus_count = Column(Integer, default=0)
    truck_count = Column(Integer, default=0)
    motorcycle_count = Column(Integer, default=0)
    congestion_level = Column(SmallInteger, default=0)

class AiReport(Base):
    __tablename__ = "ai_reports"
    id          = Column(Integer, primary_key=True)
    user_id     = Column(Integer, nullable=False)
    session_key = Column(String(500))   # 정렬된 세션 ID 쉼표 구분 or "all"
    model_type  = Column(String(20))    # claude | gpt | template
    model_name  = Column(String(100), default="")
    content     = Column(Text)
    created_at  = Column(DateTime, default=datetime.utcnow)
