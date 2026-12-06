from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Artist, Playlist, Track, User
from app.schemas import (
    ArtistCreate,
    ArtistRead,
    PlaylistCreate,
    PlaylistRead,
    TrackCreate,
    TrackRead,
    UserCreate,
    UserRead,
)
from app.security import hash_password

router = APIRouter(prefix="/api", tags=["MusicCatalog"])


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter((User.email == payload.email) | (User.username == payload.username)).first():
        raise HTTPException(status_code=400, detail="Пользователь с таким email или логином уже существует")
    user = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/users", response_model=List[UserRead])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()


@router.post("/artists", response_model=ArtistRead, status_code=status.HTTP_201_CREATED)
def create_artist(payload: ArtistCreate, db: Session = Depends(get_db)):
    artist = Artist(**payload.model_dump())
    db.add(artist)
    db.commit()
    db.refresh(artist)
    return artist


@router.get("/artists", response_model=List[ArtistRead])
def list_artists(name: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Artist)
    if name:
        q = q.filter(Artist.name.ilike(f"%{name}%"))
    return q.all()


@router.post("/tracks", response_model=TrackRead, status_code=status.HTTP_201_CREATED)
def create_track(payload: TrackCreate, db: Session = Depends(get_db)):
    if not db.query(Artist).filter(Artist.id == payload.artist_id).first():
        raise HTTPException(status_code=404, detail="Исполнитель не найден")
    track = Track(**payload.model_dump())
    db.add(track)
    db.commit()
    db.refresh(track)
    return track


@router.get("/tracks", response_model=List[TrackRead])
def list_tracks(
    search: Optional[str] = None,
    artist_id: Optional[int] = None,
    genre: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    q = db.query(Track)
    if search:
        q = q.filter(Track.title.ilike(f"%{search}%"))
    if artist_id:
        q = q.filter(Track.artist_id == artist_id)
    if genre:
        q = q.filter(Track.genre.ilike(f"%{genre}%"))
    return q.offset(offset).limit(limit).all()


@router.post("/playlists", response_model=PlaylistRead, status_code=status.HTTP_201_CREATED)
def create_playlist(payload: PlaylistCreate, db: Session = Depends(get_db)):
    if not db.query(User).filter(User.id == payload.user_id).first():
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    playlist = Playlist(**payload.model_dump())
    db.add(playlist)
    db.commit()
    db.refresh(playlist)
    return playlist


@router.post("/playlists/{playlist_id}/tracks/{track_id}", response_model=PlaylistRead)
def add_track_to_playlist(playlist_id: int, track_id: int, db: Session = Depends(get_db)):
    playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
    track = db.query(Track).filter(Track.id == track_id).first()
    if not playlist or not track:
        raise HTTPException(status_code=404, detail="Плейлист или трек не найден")
    if track not in playlist.tracks:
        playlist.tracks.append(track)
        db.commit()
        db.refresh(playlist)
    return playlist
