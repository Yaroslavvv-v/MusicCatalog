# Логическая схема базы данных

## Сущности и атрибуты

- users: id (PK), username (UNIQUE), email (UNIQUE)
- artists: id (PK), name, country
- tracks: id (PK), title, album, release_year, genre, artist_id (FK)
- playlists: id (PK), title, description, user_id (FK)
- playlist_tracks: playlist_id (PK, FK), track_id (PK, FK)

## Связи
- artists 1 — N tracks
- users 1 — N playlists
- playlists N — M tracks через playlist_tracks

## Ограничения
- Первичные ключи обеспечивают уникальную идентификацию записей.
- Внешние ключи не позволяют ссылаться на отсутствующего исполнителя, пользователя или плейлист.
- username и email уникальны.
- Составной первичный ключ playlist_tracks не допускает повторного добавления одной песни в один плейлист.
