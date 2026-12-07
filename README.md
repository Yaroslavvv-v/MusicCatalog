# MusicCatalog

MusicCatalog — единое учебное веб-приложение музыкального каталога, объединяющее лабораторные работы №0–5: проектирование архитектуры, база данных, REST API, JWT-авторизация, пользовательский интерфейс и Docker.

## Возможности

- регистрация пользователей и bcrypt-хеширование паролей;
- вход по email и паролю, выдача JWT;
- защищённые маршруты, смена пароля и отзыв токена при выходе;
- CRUD для исполнителей, треков и плейлистов;
- поиск и фильтрация музыкальных композиций;
- добавление и удаление треков в плейлистах;
- проверка владельца личного плейлиста;
- веб-интерфейс Jinja2, HTML, CSS и JavaScript;
- PostgreSQL 17, SQLAlchemy 2 и миграции Alembic;
- Nginx как frontend reverse proxy;
- автоматические тесты и GitHub Actions.

## Технологии

Python 3.12, FastAPI, SQLAlchemy, PostgreSQL 17, Psycopg 3, Pydantic 2, Alembic, PyJWT, Passlib/Bcrypt, Jinja2, HTML, CSS, JavaScript, Nginx, Docker Compose, pytest, Git, GitHub, Draw.io, PlantUML, OpenAPI/Swagger.

## Архитектура приложения

Приложение построено на клиент-серверной архитектуре.

- Клиент — веб-браузер пользователя.
- Frontend — Nginx, принимающий HTTP-запросы и передающий их backend.
- Backend — FastAPI, реализующий бизнес-логику, REST API, авторизацию и формирование HTML-страниц.
- База данных — PostgreSQL 17.
- ORM — SQLAlchemy.
- Миграции базы данных — Alembic.
- DBeaver — инструмент администрирования базы данных.

Компоненты приложения запускаются в отдельных Docker-контейнерах и взаимодействуют через сеть Docker Compose.

### Схема архитектуры

![Схема архитектуры приложения](docs/architecture_bw.png)

[Исходный файл диаграммы Draw.io](docs/architecture_bw.drawio)

[Описание архитектуры](docs/architecture.md)

## Модель данных

- users — пользователи и хеши паролей;
- artists — исполнители;
- tracks — музыкальные композиции;
- playlists — плейлисты пользователей;
- playlist_tracks — промежуточная таблица связи многие-ко-многим;
- revoked_tokens — отозванные JWT.

Основные связи:

- artists → tracks — один ко многим (1:N);
- users → playlists — один ко многим (1:N);
- playlists ↔ tracks — многие ко многим (M:N) через playlist_tracks.

### ER-диаграмма базы данных

![ER-диаграмма базы данных](docs/database_bw.png)

[Исходный файл ER-диаграммы Draw.io](docs/database_bw.drawio)

[Описание базы данных](docs/database.md)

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
- frontend — Nginx reverse proxy;
- alembic — миграции;
- tests — автоматические тесты;
- scripts/seed.py — заполнение тестовыми исполнителями и треками;
- docs — документация и диаграммы проекта;
- Dockerfile — сборка backend;
- docker-compose.yml — конфигурация контейнеров;
- requirements.txt — зависимости Python;
- .env.example — пример переменных окружения;
- .gitignore — исключения для системы контроля версий.

## Запуск через Docker

1. Установите Docker Desktop и запустите его.
2. Откройте PowerShell в папке проекта.
3. Если файл .env отсутствует, создайте его командой: `Copy-Item .env.example .env`
4. В файле .env задайте собственные POSTGRES_PASSWORD и длинный случайный JWT_SECRET. Не публикуйте .env.
5. Запустите контейнеры: `docker compose up --build -d`
6. Проверьте состояние контейнеров: `docker compose ps`

### Адреса приложения

| Компонент | Адрес |
|---|---|
| Веб-интерфейс через Nginx | http://localhost:8080/ |
| Swagger UI | http://localhost:8080/docs |
| Backend | http://localhost:8000/ |
| Проверка сервера | http://localhost:8080/health |
| PostgreSQL | 127.0.0.1:5433 |

### Заполнение базы данных

Для заполнения каталога тестовыми исполнителями и треками выполните:

`docker compose exec backend python -m scripts.seed`

PostgreSQL внутри Docker слушает порт 5432, а на Windows доступен через порт 5433. Это позволяет избежать конфликта с локально установленным PostgreSQL.

Остановка контейнеров:

`docker compose down`

Удаление контейнеров вместе с данными БД:

`docker compose down -v`

Внимание: последняя команда удаляет данные PostgreSQL, хранящиеся в томах Compose.

## Подключение DBeaver

| Параметр | Значение |
|---|---|
| Host | 127.0.0.1 |
| Port | 5433 |
| Database | music_catalog |
| Username | music_user |
| Password | Значение POSTGRES_PASSWORD из .env |

[Подробная инструкция по подключению DBeaver](docs/dbeaver_connection.md)

## Локальный запуск без Docker

1. Установите Python 3.12 и PostgreSQL 17.
2. Создайте виртуальное окружение: `py -m venv .venv`
3. Активируйте его: `.\.venv\Scripts\Activate.ps1`
4. Установите зависимости: `python -m pip install -r requirements.txt`
5. Проверьте зависимости: `python -m pip check`
6. Если файл .env отсутствует, создайте его: `Copy-Item .env.example .env`
7. Укажите правильный пароль и DATABASE_URL в .env.
8. Выполните миграции: `alembic upgrade head`
9. Запустите сервер: `uvicorn app.application:app --reload`

## Основные API-маршруты

| Метод | Путь | Назначение | Доступ |
|---|---|---|---|
| POST | /api/users | Регистрация | Публичный |
| GET | /api/users | Список пользователей | JWT |
| PUT | /api/users/me | Изменение профиля | JWT |
| DELETE | /api/users/me | Удаление аккаунта | JWT |
| POST | /api/auth/login | Получение JWT | Публичный |
| GET | /api/auth/me | Текущий пользователь | JWT |
| POST | /api