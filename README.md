# MusicCatalog

Учебный музыкальный каталог на Python, FastAPI и PostgreSQL. API позволяет управлять пользователями, исполнителями, композициями и плейлистами.

## Возможности
- создание и просмотр пользователей;
- создание и поиск исполнителей;
- добавление, просмотр, поиск и удаление композиций;
- фильтрация композиций по названию, исполнителю и жанру;
- создание плейлистов и управление композициями в них.

## Технологии
Python 3.11+, FastAPI, SQLAlchemy 2, PostgreSQL, Psycopg 3, Pydantic 2, Alembic, Swagger/OpenAPI.

## Структура проекта
```text
MusicCatalog/
├── app/
│   ├── routers/
│   │   └── catalog.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── docs/
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Установка и запуск в Windows (PowerShell)

1. Установите Python 3.11+ и PostgreSQL.
2. Создайте базу данных PostgreSQL с именем `music_catalog`:
   ```sql
   CREATE DATABASE music_catalog;
   ```
3. Откройте PowerShell в папке проекта и создайте виртуальное окружение:
   ```powershell
   py -m venv .venv
   ```
4. Активируйте его:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   Если PowerShell запрещает запуск скриптов, выполните:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```
5. Установите зависимости:
   ```powershell
   python -m pip install -r requirements.txt
   ```
6. Создайте локальный файл настроек:
   ```powershell
   Copy-Item .env.example .env
   ```
7. Откройте `.env` и замените `YOUR_PASSWORD` на пароль пользователя PostgreSQL. Файл `.env` не нужно отправлять на GitHub.
8. Запустите приложение:
   ```powershell
   uvicorn app.main:app --reload
   ```
9. Откройте документацию API: http://127.0.0.1:8000/docs  
   Проверка состояния: http://127.0.0.1:8000/health

## Основные маршруты API

| Метод | Адрес | Назначение |
|---|---|---|
| POST | `/api/users` | Создать пользователя |
| GET | `/api/users` | Получить пользователей |
| POST | `/api/artists` | Создать исполнителя |
| GET | `/api/artists` | Получить исполнителей; параметр `name` — поиск по имени |
| POST | `/api/tracks` | Добавить композицию |
| GET | `/api/tracks` | Получить композиции; параметры `search`, `artist_id`, `genre`, `limit`, `offset` |
| GET | `/api/tracks/{track_id}` | Получить одну композицию |
| DELETE | `/api/tracks/{track_id}` | Удалить композицию |
| POST | `/api/playlists` | Создать плейлист |
| POST | `/api/playlists/{playlist_id}/tracks/{track_id}` | Добавить композицию в плейлист |
| DELETE | `/api/playlists/{playlist_id}/tracks/{track_id}` | Удалить композицию из плейлиста |
| GET | `/api/playlists/{playlist_id}/tracks` | Получить композиции плейлиста |

## База данных

Основные таблицы: `users`, `artists`, `tracks`, `playlists`, `playlist_tracks`. Исполнитель связан с композициями отношением один-ко-многим. Пользователь связан с плейлистами отношением один-ко-многим. Плейлисты и композиции связаны отношением многие-ко-многим через таблицу `playlist_tracks`.

Описание структуры БД и схемы находятся в папке `docs/`. При запуске таблицы создаются через SQLAlchemy `Base.metadata.create_all`. Alembic добавлен в зависимости, но миграции в текущей учебной версии ещё не настроены.

## Ограничения учебной версии

В проекте пока нет аутентификации, хеширования паролей и разграничения прав доступа. Это учебный API-прототип, а не готовое к публикации production-приложение.
