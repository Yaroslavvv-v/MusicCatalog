# MusicCatalog

Веб-приложение «Музыкальный каталог» на Python, FastAPI и PostgreSQL.

## Возможности
- создание пользователей и исполнителей;
- добавление и поиск музыкальных композиций;
- фильтрация по исполнителю и жанру;
- создание плейлистов;
- добавление и удаление композиций в плейлистах.

## Технологии
Python 3.11+, FastAPI, SQLAlchemy, PostgreSQL, Pydantic, Alembic, Swagger/OpenAPI.

## Запуск в Windows (PowerShell)

1. Установить Python 3.11+ и PostgreSQL.
2. Создать базу данных:
   `CREATE DATABASE music_catalog;`
3. Создать виртуальное окружение:
   `py -m venv .venv`
4. Активировать:
   `.venv\\Scripts\\Activate.ps1`
5. Установить зависимости:
   `pip install -r requirements.txt`
6. Скопировать `.env.example` в `.env` и указать пароль PostgreSQL.
7. Скопировать `.env.example` в `.env` и указать пароль PostgreSQL. Приложение загружает `.env` автоматически.
8. Запустить сервер:
   `uvicorn app.main:app --reload`
9. Открыть Swagger:
   http://127.0.0.1:8000/docs

## Основные адреса API
- `POST /api/users`, `GET /api/users`
- `POST /api/artists`, `GET /api/artists?name=...`
- `POST /api/tracks`, `GET /api/tracks?search=...&artist_id=...&genre=...`
- `GET /api/tracks/{track_id}`, `DELETE /api/tracks/{track_id}`
- `POST /api/playlists`
- `POST /api/playlists/{playlist_id}/tracks/{track_id}`
- `DELETE /api/playlists/{playlist_id}/tracks/{track_id}`
- `GET /api/playlists/{playlist_id}/tracks`

## Структура
`app/` — приложение; `app/models.py` — модели БД; `app/schemas.py` — схемы запросов и ответов; `app/routers/` — API-маршруты; `docs/` — документация.

## Примечание
Для учебного прототипа таблицы создаются при запуске через `Base.metadata.create_all`. Для дальнейшей разработки следует применять миграции Alembic. Аутентификация, хеширование паролей и разграничение доступа не входят в базовый объём занятия №0.
