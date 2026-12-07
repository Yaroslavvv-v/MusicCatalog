# MusicCatalog

MusicCatalog — единое учебное веб-приложение музыкального каталога, объединяющее лабораторные работы №1–5: база данных, REST API, JWT-авторизация, пользовательский интерфейс и Docker.

## Возможности

- регистрация пользователей и bcrypt-хеширование паролей;
- вход по email и паролю, выдача JWT;
- защищённые маршруты, смена пароля и отзыв токена при выходе;
- CRUD для исполнителей, треков и плейлистов;
- проверка владельца личного плейлиста;
- веб-интерфейс Jinja2, HTML, CSS и JavaScript;
- PostgreSQL 17, SQLAlchemy 2 и миграции Alembic;
- Nginx как frontend reverse proxy;
- тесты API на SQLite и GitHub Actions.

## Технологии

Python 3.12, FastAPI, SQLAlchemy, PostgreSQL 17, Psycopg 3, Pydantic 2, Alembic, PyJWT, Passlib/Bcrypt, Jinja2, HTML, CSS, JavaScript, Nginx, Docker Compose, pytest.

## Структура

- app/application.py — объединённое веб-приложение и API;
- app/main.py — API entrypoint;
- app/database.py — подключение к БД;
- app/models.py — ORM-модели;
- app/schemas.py — Pydantic-схемы;
- app/security.py — хеширование паролей и JWT;
- app/routers/catalog.py — REST API;
- app/routers/frontend.py — Jinja2 страницы;
- templates/index.html — страница приложения;
- static — CSS и JavaScript;
- frontend — Nginx reverse proxy;
- alembic — миграции;
- tests — автоматические тесты;
- scripts/seed.py — заполнение тестовыми исполнителями и треками.

## Запуск через Docker

1. Установите Docker Desktop и запустите его.
2. В PowerShell из папки проекта выполните: Copy-Item .env.example .env
3. В файле .env задайте собственные POSTGRES_PASSWORD и длинный случайный JWT_SECRET. Не публикуйте .env.
4. Запустите контейнеры: docker compose up --build
5. Веб-интерфейс через Nginx: http://localhost:8080/
6. Swagger через Nginx: http://localhost:8080/docs
7. Прямой адрес backend: http://localhost:8000/
8. Проверка сервера: http://localhost:8080/health

Для заполнения каталога тестовыми данными откройте второе окно PowerShell и выполните: docker compose exec backend python scripts/seed.py

PostgreSQL внутри Docker слушает порт 5432, а на Windows доступен на localhost:5433. Это позволяет не конфликтовать с локально установленным PostgreSQL.

Остановка: docker compose down. Удаление контейнеров вместе с данными БД: docker compose down -v. Последняя команда удаляет данные PostgreSQL.

## Подключение DBeaver

- Host: localhost
- Port: 5433
- Database: music_catalog
- Username: music_user
- Password: значение POSTGRES_PASSWORD из .env

Подробные шаги находятся в docs/dbeaver_connection.md.

## Локальный запуск без Docker

1. Установите Python 3.12 и PostgreSQL 17.
2. Создайте виртуальное окружение: py -m venv .venv
3. Активируйте его: .\.venv\Scripts\Activate.ps1
4. Установите зависимости: python -m pip install -r requirements.txt
5. Скопируйте настройки: Copy-Item .env.example .env
6. Укажите правильный пароль и DATABASE_URL в .env.
7. Выполните миграции: alembic upgrade head
8. Запустите сервер: uvicorn app.application:app --reload

## Основные API-маршруты

| Метод | Путь | Назначение | Доступ |
|---|---|---|---|
| POST | /api/users | Регистрация | Публичный |
| POST | /api/auth/login | Получить JWT | Публичный |
| GET | /api/auth/me | Текущий пользователь | JWT |
| POST | /api/auth/logout | Отозвать токен | JWT |
| POST | /api/auth/change-password | Сменить пароль | JWT |
| GET | /api/artists | Список и поиск исполнителей | Публичный |
| POST/PUT/DELETE | /api/artists | CRUD исполнителей | JWT |
| GET | /api/tracks | Список и фильтрация треков | Публичный |
| POST/GET/PUT/DELETE | /api/tracks | CRUD треков | Чтение публичное, запись JWT |
| GET/POST | /api/playlists | Список и создание своих плейлистов | JWT |
| GET/PUT/DELETE | /api/playlists/{id} | Работа со своим плейлистом | JWT |
| POST/DELETE | /api/playlists/{id}/tracks/{track_id} | Изменить состав плейлиста | JWT |

Регистрация: POST /api/users с полями username, email, password. Вход: POST /api/auth/login с email и password. Для защищённых запросов передавайте заголовок Authorization: Bearer <JWT>. В Swagger нажмите Authorize и вставьте токен.

## Модель данных

- users — пользователи и хеши паролей;
- artists — исполнители;
- tracks — музыкальные композиции;
- playlists — плейлисты пользователей;
- playlist_tracks — связь многие-ко-многим;
- revoked_tokens — отозванные JWT.

Связи: один исполнитель — много треков; один пользователь — много плейлистов; плейлисты и треки связаны отношением многие-ко-многим.

## Тестирование

Запуск: python -m pytest -v

Тесты используют отдельную SQLite-базу и не затрагивают PostgreSQL. GitHub Actions запускает их при push в main и pull request.

## Этапы лабораторных работ

1. База данных: PostgreSQL, ORM, связи, Alembic, тестовые данные.
2. REST API: CRUD, маршруты, HTTP-статусы, Swagger.
3. Авторизация: bcrypt, JWT, проверка доступа, отзыв токена, смена пароля.
4. Интерфейс: Jinja2, HTML, CSS, JavaScript и взаимодействие с API.
5. Docker: backend, PostgreSQL, Nginx, Compose, переменные окружения.

## Безопасность

Перед развёртыванием задайте уникальный длинный JWT_SECRET и надёжный пароль PostgreSQL. Не публикуйте .env. Для реального публичного запуска необходимы HTTPS и дополнительный аудит безопасности. Это учебный проект.
