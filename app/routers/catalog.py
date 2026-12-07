from datetime import datetime
from typing import List, Optional

import jwt
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Artist, Playlist, RevokedToken, Track, User
from app.schemas import (
    ArtistCreate,
    ArtistRead,
    LoginRequest,
    PasswordChange,
    PlaylistCreate,
    PlaylistRead,
    TokenResponse,
    TrackCreate,
    TrackRead,
    UserCreate,
    UserRead,
    UserUpdate,
    AccountDelete,
)
from app.security import (
    ACCESS_TOKEN_MINUTES,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/api", tags=["MusicCatalog"])
bearer_scheme = HTTPBearer(auto_error=False)


def commit_or_conflict(db: Session):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Нарушено ограничение базы данных или запись уже существует")


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Требуется действующий токен авторизации",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
        jti = payload["jti"]
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise unauthorized
    if db.query(RevokedToken).filter(RevokedToken.jti == jti).first():
        raise unauthorized
    user = db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()
    if user is None:
        raise unauthorized
    return user


def get_owned_playlist(db: Session, playlist_id: int, user: User) -> Playlist:
    playlist = db.query(Playlist).filter(
        Playlist.id == playlist_id,
        Playlist.user_id == user.id,
    ).first()
    if playlist is None:
        raise HTTPException(status_code=404, detail="Плейлист не найден")
    return playlist


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter((User.email == payload.email) | (User.username == payload.username)).first():
        raise HTTPException(status_code=409, detail="Пользователь с таким email или логином уже существует")
    user = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    commit_or_conflict(db)
    db.refresh(user)
    return user


@router.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    token, _, _ = create_access_token(user.id)
    return TokenResponse(access_token=token, expires_in=ACCESS_TOKEN_MINUTES * 60)


@router.get("/auth/me", response_model=UserRead)
def read_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/auth/logout", status_code=status.HTTP_200_OK)
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    payload = decode_access_token(credentials.credentials)
    expires_at = datetime.fromtimestamp(payload["exp"], tz=None)
    db.add(RevokedToken(jti=payload["jti"], expires_at=expires_at))
    commit_or_conflict(db)
    return {"message": "Выход выполнен"}


@router.post("/auth/change-password")
def change_password(
    payload: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Текущий пароль указан неверно")
    current_user.password_hash = hash_password(payload.new_password)
    commit_or_conflict(db)
    return {"message": "Пароль успешно изменён"}


@router.get("/users", response_model=List[UserRead])
def list_users(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(User).order_by(User.id).all()


@router.put("/users/me", response_model=UserRead)
def update_my_profile(
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    changes = {key: value for key, value in payload.model_dump(exclude_unset=True).items() if value is not None}
    if not changes:
        raise HTTPException(status_code=400, detail="Не указаны данные для изменения")
    if "username" in changes and db.query(User).filter(
        User.username == changes["username"], User.id != current_user.id
    ).first():
        raise HTTPException(status_code=409, detail="Такой логин уже занят")
    if "email" in changes and db.query(User).filter(
        User.email == changes["email"], User.id != current_user.id
    ).first():
        raise HTTPException(status_code=409, detail="Такой email уже используется")
    for key, value in changes.items():
        setattr(current_user, key, value)
    commit_or_conflict(db)
    db.refresh(current_user)
    return current_user


@router.delete("/users/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_account(
    payload: AccountDelete,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(payload.password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Пароль указан неверно")
    db.delete(current_user)
    commit_or_conflict(db)


@router.get("/artists", response_model=List[ArtistRead])
def list_artists(name: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Artist)
    if name:
        query = query.filter(Artist.name.ilike(f"%{name}%"))
    return query.order_by(Artist.name).all()


@router.post("/artists", response_model=ArtistRead, status_code=status.HTTP_201_CREATED)
def create_artist(payload: ArtistCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    artist = Artist(**payload.model_dump())
    db.add(artist)
    commit_or_conflict(db)
    db.refresh(artist)
    return artist


@router.get("/artists/{artist_id}", response_model=ArtistRead)
def get_artist(artist_id: int, db: Session = Depends(get_db)):
    artist = db.query(Artist).filter(Artist.id == artist_id).first()
    if artist is None:
        raise HTTPException(status_code=404, detail="Исполнитель не найден")
    return artist


@router.put("/artists/{artist_id}", response_model=ArtistRead)
def update_artist(artist_id: int, payload: ArtistCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    artist = db.query(Artist).filter(Artist.id == artist_id).first()
    if artist is None:
        raise HTTPException(status_code=404, detail="Исполнитель не найден")
    for key, value in payload.model_dump().items():
        setattr(artist, key, value)
    commit_or_conflict(db)
    db.refresh(artist)
    return artist


@router.delete("/artists/{artist_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_artist(artist_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    artist = db.query(Artist).filter(Artist.id == artist_id).first()
    if artist is None:
        raise HTTPException(status_code=404, detail="Исполнитель не найден")
    db.delete(artist)
    commit_or_conflict(db)


@router.get("/tracks", response_model=List[TrackRead])
def list_tracks(
    search: Optional[str] = None,
    artist_id: Optional[int] = None,
    genre: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Track)
    if search:
        query = query.filter(Track.title.ilike(f"%{search}%"))
    if artist_id is not None:
        query = query.filter(Track.artist_id == artist_id)
    if genre:
        query = query.filter(Track.genre.ilike(f"%{genre}%"))
    return query.order_by(Track.title).offset(offset).limit(limit).all()


@router.post("/tracks", response_model=TrackRead, status_code=status.HTTP_201_CREATED)
def create_track(payload: TrackCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if db.query(Artist).filter(Artist.id == payload.artist_id).first() is None:
        raise HTTPException(status_code=404, detail="Исполнитель не найден")
    track = Track(**payload.model_dump())
    db.add(track)
    commit_or_conflict(db)
    db.refresh(track)
    return track


@router.get("/tracks/{track_id}", response_model=TrackRead)
def get_track(track_id: int, db: Session = Depends(get_db)):
    track = db.query(Track).filter(Track.id == track_id).first()
    if track is None:
        raise HTTPException(status_code=404, detail="Трек не найден")
    return track


@router.put("/tracks/{track_id}", response_model=TrackRead)
def update_track(track_id: int, payload: TrackCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    track = db.query(Track).filter(Track.id == track_id).first()
    if track is None:
        raise HTTPException(status_code=404, detail="Трек не найден")
    if db.query(Artist).filter(Artist.id == payload.artist_id).first() is None:
        raise HTTPException(status_code=404, detail="Исполнитель не найден")
    for key, value in payload.model_dump().items():
        setattr(track, key, value)
    commit_or_conflict(db)
    db.refresh(track)
    return track


@router.delete("/tracks/{track_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_track(track_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    track = db.query(Track).filter(Track.id == track_id).first()
    if track is None:
        raise HTTPException(status_code=404, detail="Трек не найден")
    db.delete(track)
    commit_or_conflict(db)


@router.post("/playlists", response_model=PlaylistRead, status_code=status.HTTP_201_CREATED)
def create_playlist(payload: PlaylistCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    playlist = Playlist(user_id=current_user.id, **payload.model_dump())
    db.add(playlist)
    commit_or_conflict(db)
    db.refresh(playlist)
    return playlist


@router.get("/playlists", response_model=List[PlaylistRead])
def list_playlists(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Playlist).filter(Playlist.user_id == current_user.id).order_by(Playlist.id).all()


@router.get("/playlists/{playlist_id}", response_model=PlaylistRead)
def get_playlist(playlist_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_owned_playlist(db, playlist_id, current_user)


@router.put("/playlists/{playlist_id}", response_model=PlaylistRead)
def update_playlist(playlist_id: int, payload: PlaylistCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    playlist = get_owned_playlist(db, playlist_id, current_user)
    for key, value in payload.model_dump().items():
        setattr(playlist, key, value)
    commit_or_conflict(db)
    db.refresh(playlist)
    return playlist


@router.delete("/playlists/{playlist_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_playlist(playlist_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    playlist = get_owned_playlist(db, playlist_id, current_user)
    db.delete(playlist)
    commit_or_conflict(db)


@router.post("/playlists/{playlist_id}/tracks/{track_id}", response_model=PlaylistRead)
def add_track_to_playlist(playlist_id: int, track_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    playlist = get_owned_playlist(db, playlist_id, current_user)
    track = db.query(Track).filter(Track.id == track_id).first()
    if track is None:
        raise HTTPException(status_code=404, detail="Трек не найден")
    if track not in playlist.tracks:
        playlist.tracks.append(track)
        commit_or_conflict(db)
        db.refresh(playlist)
    return playlist


@router.delete("/playlists/{playlist_id}/tracks/{track_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_track_from_playlist(playlist_id: int, track_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    playlist = get_owned_playlist(db, playlist_id, current_user)
    track = db.query(Track).filter(Track.id == track_id).first()
    if track is None or track not in playlist.tracks:
        raise HTTPException(status_code=404, detail="Трек не найден в плейлисте")
    playlist.tracks.remove(track)
    commit_or_conflict(db)
