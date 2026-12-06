from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)

class ArtistCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    country: str | None = None

class ArtistOut(BaseModel):
    id: int
    name: str
    country: str | None
    model_config = ConfigDict(from_attributes=True)

class TrackCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    album: str | None = None
    release_year: int | None = Field(default=None, ge=1900, le=2100)
    genre: str | None = None
    artist_id: int

class TrackOut(BaseModel):
    id: int
    title: str
    album: str | None
    release_year: int | None
    genre: str | None
    artist_id: int
    model_config = ConfigDict(from_attributes=True)

class PlaylistCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str | None = None
    user_id: int

class PlaylistOut(BaseModel):
    id: int
    title: str
    description: str | None
    user_id: int
    model_config = ConfigDict(from_attributes=True)
