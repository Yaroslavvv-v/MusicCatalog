from sqlalchemy.orm import Session
from app.database import Base, SessionLocal, engine
from app.models import Artist, Playlist, Track, User
from app.security import hash_password


def seed_database():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        if db.query(User).first():
            print("База данных уже содержит тестовые записи.")
            return

        # 1. Создание пользователей с хешированием паролей
        user1 = User(
            username="yaroslav",
            email="yaroslav@musiccatalog.local",
            password_hash=hash_password("SecurePass123!"),
        )
        user2 = User(
            username="listener_pro",
            email="listener@musiccatalog.local",
            password_hash=hash_password("MusicFan2026!"),
        )
        db.add_all([user1, user2])
        db.flush()

        # 2. Создание исполнителей
        artist1 = Artist(name="Кино", country="Россия", bio="Советская рок-группа")
        artist2 = Artist(name="Daft Punk", country="Франция", bio="Электронный дуэт")
        artist3 = Artist(name="Linkin Park", country="США", bio="Альтернативная рок-группа")
        db.add_all([artist1, artist2, artist3])
        db.flush()

        # 3. Создание композиций
        t1 = Track(artist_id=artist1.id, title="Группа крови", genre="Рок", duration_sec=285, release_year=1988)
        t2 = Track(artist_id=artist1.id, title="Звезда по имени Солнце", genre="Рок", duration_sec=225, release_year=1989)
        t3 = Track(artist_id=artist2.id, title="Get Lucky", genre="Электроника", duration_sec=369, release_year=2013)
        t4 = Track(artist_id=artist2.id, title="Around the World", genre="Хаус", duration_sec=429, release_year=1997)
        t5 = Track(artist_id=artist3.id, title="Numb", genre="Альтернатива", duration_sec=187, release_year=2003)
        db.add_all([t1, t2, t3, t4, t5])
        db.flush()

        # 4. Создание плейлистов и заполнение связи M:N
        pl1 = Playlist(user_id=user1.id, title="Избранный рок", is_public=True, tracks=[t1, t2, t5])
        pl2 = Playlist(user_id=user2.id, title="Для тренировок", is_public=True, tracks=[t3, t4, t5])
        db.add_all([pl1, pl2])

        db.commit()
        print("База данных успешно заполнена тестовыми данными!")
    except Exception as exc:
        db.rollback()
        print(f"Ошибка при заполнении БД: {exc}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
