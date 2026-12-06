from app.database import SessionLocal
from app.models import Artist, Track

SAMPLE_DATA = [
    {
        "name": "Кино",
        "country": "Россия",
        "tracks": [
            {"title": "Группа крови", "genre": "Рок", "duration_sec": 280, "release_year": 1988},
            {"title": "Звезда по имени Солнце", "genre": "Рок", "duration_sec": 234, "release_year": 1989},
        ],
    },
    {
        "name": "Queen",
        "country": "Великобритания",
        "tracks": [
            {"title": "Bohemian Rhapsody", "genre": "Рок", "duration_sec": 354, "release_year": 1975},
            {"title": "Don't Stop Me Now", "genre": "Рок", "duration_sec": 209, "release_year": 1978},
        ],
    },
    {
        "name": "Daft Punk",
        "country": "Франция",
        "tracks": [
            {"title": "Get Lucky", "genre": "Электроника", "duration_sec": 369, "release_year": 2013},
            {"title": "One More Time", "genre": "Электроника", "duration_sec": 320, "release_year": 2000},
        ],
    },
]


def seed():
    db = SessionLocal()
    try:
        for artist_data in SAMPLE_DATA:
            tracks_data = artist_data["tracks"]
            artist = db.query(Artist).filter(Artist.name == artist_data["name"]).first()
            if artist is None:
                artist = Artist(name=artist_data["name"], country=artist_data["country"])
                db.add(artist)
                db.flush()
            for track_data in tracks_data:
                exists = db.query(Track).filter(
                    Track.artist_id == artist.id,
                    Track.title == track_data["title"],
                ).first()
                if exists is None:
                    db.add(Track(artist_id=artist.id, **track_data))
        db.commit()
        print("Тестовые исполнители и треки добавлены.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
