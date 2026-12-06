# MusicCatalog

MusicCatalog — учебное веб-приложение музыкального каталога. Один проект объединяет пять лабораторных работ: базу данных, REST API, JWT-авторизацию, пользовательский интерфейс и запуск через Docker Compose.

## Возможности

- регистрация пользователей с хешированием паролей;
- вход по email и паролю, выдача JWT;
- защищённые маршруты, смена пароля и отзыв токена при выходе;
- CRUD для исполнителей и треков;
- личные плейлисты пользователя и управление их составом;
- веб-интерфейс на HTML/CSS/JavaScript и Jinja2;
- PostgreSQL, SQLAlchemy 2 и миграции Alembic;
- автоматические тесты API на SQLite в GitHub Actions.

## Технологии

Python 3.12, FastAPI, SQLAlchemy, PostgreSQL 17, Psycopg 3, Pydantic 2, Alembic, PyJWT, Passlib/Bcrypt, Jinja2, HTML, CSS, JavaScript, Docker Compose, pytest.

## Структура проекта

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
- alembic — конфигурация и миграции;
- tests — автоматические тесты;
- Dockerfile, docker-compose.yml, .dockerignore — контейнеризация.

## Запуск через Docker

1. Установите Docker Desktop и запустите его.
2. В PowerShell из папки проекта выполните: Copy-Item .env.example .env
3. В файле .env задайте собственные POSTGRES_PASSWORD и длинный случайный JWT_SECRET. Не публикуйте .env.
4. Запустите: docker compose up --build
5. Откройте веб-интерфейс http://localhost:8000/
6. Swagger: http://localhost:8000/docs
7. Проверка сервера: http://localhost:8000/health

Остановка: docker compose down. Удаление контейнеров вместе с данными БД: docker compose down -v. Последняя команда удаляет данные PostgreSQL.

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

Для входа отправьте POST /api/auth/login с JSON-полями email и password. Для регистрации отправьте POST /api/users с полями username, email и password. Пароль хранится только в виде bcrypt-хеша.

В Swagger нажмите Authorize и вставьте полученный JWT-токен.

## Модель данных

- users — пользователи и хеши паролей;
- artists — исполнители;
- tracks — музыкальные композиции, связанные с исполнителем;
- playlists — плейлисты, принадлежащие пользователю;
- playlist_tracks — связь многие-ко-многим;
- revoked_tokens — отозванные JWT-токены.

Связи: один исполнитель — много треков; один пользователь — много плейлистов; плейлисты и треки связаны отношением многие-ко-многим.

## Тестирование

Запуск: python -m pytest -v

Тесты используют отдельную SQLite-базу и не затрагивают PostgreSQL. GitHub Actions запускает их при push в main и pull request.

## Этапы лабораторных работ

1. База данных: PostgreSQL, ORM, связи, Alembic, тестовые данные.
2. REST API: CRUD, маршруты, HTTP-статусы, Swagger.
3. Авторизация: bcrypt, JWT, проверка доступа, отзыв токена, смена пароля.
4. Интерфейс: Jinja2, HTML, CSS, JavaScript, формы и взаимодействие с API.
5. Docker: контейнер PostgreSQL и backend, Compose, переменные окружения.

## Безопасность

Перед развёртыванием задайте уникальный длинный JWT_SECRET, надёжный пароль PostgreSQL, используйте HTTPS и не храните секреты в Git. Это учебный проект, не готовый к публичной эксплуатации без дополнительного аудита.
