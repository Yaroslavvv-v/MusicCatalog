# Подключение DBeaver к MusicCatalog

## Запуск PostgreSQL

1. Установите и запустите Docker Desktop.
2. В корне проекта выполните docker compose up --build.
3. Дождитесь, пока контейнер musiccatalog-db станет healthy.

## Создание подключения

1. Откройте DBeaver.
2. Выберите Database → New Database Connection.
3. Выберите PostgreSQL.
4. Заполните поля:

| Поле | Значение |
|---|---|
| Host | localhost |
| Port | 5433 |
| Database | music_catalog |
| Username | music_user |
| Password | значение POSTGRES_PASSWORD из .env |

5. Нажмите Test Connection.
6. Если DBeaver предложит скачать драйвер PostgreSQL, согласитесь.
7. Нажмите Finish.

## Просмотр таблиц

Раскройте подключение → Databases → music_catalog → Schemas → public → Tables.

Должны быть таблицы:
- users;
- artists;
- tracks;
- playlists;
- playlist_tracks;
- revoked_tokens;
- alembic_version.

Таблица alembic_version появляется после успешного выполнения миграций Alembic.

## Если порт занят

В docker-compose.yml внешний порт PostgreSQL настроен как 5433, внутренний контейнерный порт — 5432. Если 5433 занят другой программой, измените левую часть записи 5433:5432 на свободный порт и используйте его в DBeaver.
