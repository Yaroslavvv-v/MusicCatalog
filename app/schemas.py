from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6)


class UserRead(BaseModel):
    id: int
    username: str
    email: EmailStr
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ArtistCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    country: Optional[str] = None
    bio: Optional[str] = None


class ArtistRead(BaseModel):
    id: int
    name: str
    country: Optional[str]
    bio: Optional[str]

    class Config:
        from_attributes = True


class TrackCreate(BaseModel):
    artist_id: int
    title: str = Field(..., min_length=1, max_length=200)
    genre: str = Field(..., min_length=1, max_length=80)
    duration_sec: int = Field(..., gt=0)
    release_year: Optional[int] = None


class TrackRead(BaseModel):
    id: int
    artist_id: int
    title: str
    genre: str
    duration_sec: int
    release_year: Optional[int]

    class Config:
        from_attributes = True


class PlaylistCreate(BaseModel):
    user_id: int
    title: str = Field(..., min_length=1, max_length=150)
    is_public: bool = True


class PlaylistRead(BaseModel):
    id: int
    user_id: int
    title: str
    is_public: bool
    created_at: datetime
    tracks: List[TrackRead] = []

    class Config:
        from_attributes = True
