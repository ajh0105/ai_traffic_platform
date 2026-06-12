from pydantic import BaseModel, EmailStr
from typing import Optional

class CameraCreate(BaseModel):
    name:      str
    rtsp_url:  str
    location:  Optional[str] = ""

class SignupRequest(BaseModel):
    username:  str
    email:     EmailStr
    password:  str

class LoginRequest(BaseModel):
    identifier: str   # 이메일 또는 사용자명
    password:   str

class ProfileUpdate(BaseModel):
    username: str
    email:    EmailStr

class PasswordChange(BaseModel):
    current_password: str
    new_password:     str

class CCTVAnalyzeRequest(BaseModel):
    cctv_id:      Optional[str] = ""
    cctv_name:    str
    cctv_url:     Optional[str] = ""
    duration_sec: int = 60
