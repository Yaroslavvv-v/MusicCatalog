from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from ..database import get_db
from .. import models, schemas

router = APIRouter(tags=["Catalog"])


def commit_changes(db: Session):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Запись с такими данными уже существует или нарушено ограничение базы данных")

@router.post("/users", response_model=schemas.UserOut, status_code=201)
def create_user(data: schemas.UserCreate, db: Session = Depends(get_db)):
    user = models.User(**data.model_dump())
    db.add(user)
    commit_changes(db)
    db.refresh(user)
    return user

@router.get("/users", response_model=list[schemas.UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.scalars(select(models.User).order_by(models.User.id)).all()

@router.post("/artists", response_model=schemas.ArtistOut, status_code=201)
def create_artist(data: schemas.ArtistCreate, db: Session = Depends(get_db)):
    artist = models.Artist(**data.model_dump())
    db.add(artist)
    commit_changes(db)
    db.refresh(artist)
    return artist

@router.get("/artists", response_model=list[schemas.ArtistOut])
def list_artists(name: str | None = None, db: Session = Depends(get_db)):
    query = select(models.Artist)
    if name:
        query = query.where(models.Artist.name.ilike(f"%{name}%"))
    return db.scalars(query.order_by(models.Artist.name)).all()

@router.post("/tracks", response_model=schemas.TrackOut, status_code=201)
def create_track(data: schemas.TrackCreate, db: Session = Depends(get_db)):
    if not db.get(models.Artist, data.artist_id):
        raise HTTPException(status_code=404, detail="Исполнитель не найден")
    track = models.Track(**data.model_dump())
    db.add(track)
    commit_changes(db)
    db.refresh(track)
    return track

@router.get("/tracks", response_model=list[schemas.TrackOut])
def list_tracks(
    search: str | None = None,
    artist_id: int | None = None,
    genre: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    query = select(models.Track)
    if search:
        query = query.where(models.Track.title.ilike(f"%{search}%"))
    if artist_id:
        query = query.where(models.Track.artist_id == artist_id)
    if genre:
        query = query.where(models.Track.genre.ilike(f"%{genre}%"))
    return db.scalars(query.order_by(models.Track.id).limit(limit).offset(offset)).all()

@router.get("/tracks/{track_id}", response_model=schemas.TrackOut)
def get_track(track_id: int, db: Session = Depends(get_db)):
    track = db.get(models.Track, track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Композиция не найдена")
    return track

@router.delete("/tracks/{track_id}", status_code=204)
def delete_track(track_id: int, db: Session = Depends(get_db)):
    track = db.get(models.Track, track_id)
    if not track:
        raise HTTPException(status_code=404, detail="Композиция не найдена")
    db.delete(track)
    commit_changes(db)

@router.post("/playlists", response_model=schemas.PlaylistOut, status_code=201)
def create_playlist(data: schemas.PlaylistCreate, db: Session = Depends(get_db)):
    if not db.get(models.User, data.user_id):
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    playlist = models.Playlist(**data.model_dump())
    db.add(playlist)
    commit_changes(db)
    db.refresh(playlist)
    return playlist

@router.post("/playlists/{playlist_id}/tracks/{track_id}", status_code=200)
def add_track_to_playlist(playlist_id: int, track_id: int, db: Session = Depends(get_db)):
    playlist = db.get(models.Playlist, playlist_id)
    track = db.get(models.Track, track_id)
    if not playlist or not track:
        raise HTTPException(status_code=404, detail="Плейлист или композиция не найдены")
    if track not in playlist.tracks:
        playlist.tracks.append(track)
        commit_changes(db)
    return {"message": "Композиция добавлена в плейлист"}

@router.delete("/playlists/{playlist_id}/tracks/{track_id}", status_code=204)
def remove_track_from_playlist(playlist_id: int, track_id: int, db: Session = Depends(get_db)):
    playlist = db.get(models.Playlist, playlist_id)
    track = db.get(models.Track, track_id)
    if not playlist or not track:
        raise HTTPException(status_code=404, detail="Плейлист или композиция не найдены")
    if track in playlist.tracks:
        playlist.tracks.remove(track)
        commit_changes(db)

@router.get("/playlists/{playlist_id}/tracks", response_model=list[schemas.TrackOut])
def get_playlist_tracks(playlist_id: int, db: Session = Depends(get_db)):
    playlist = db.get(models.Playlist, playlist_id)
    if not playlist:
        raise HTTPException(status_code=404, detail="Плейлист не найден")
    return playlist.tracks
