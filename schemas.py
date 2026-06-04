from datetime import datetime

from pydantic import BaseModel, EmailStr

from models import UserRole


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class RoleUpdate(BaseModel):
    role: UserRole


class UploadedFileResponse(BaseModel):
    id: int
    original_filename: str
    saved_filename: str
    file_path: str
    file_size: int
    file_extension: str
    owner_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class FolderScanRequest(BaseModel):
    folder_name: str
