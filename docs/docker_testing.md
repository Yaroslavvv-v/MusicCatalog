# Проверка Docker Compose

## Локальный запуск

Из корня проекта:

```powershell
Copy-Item .env.example .env
docker compose config
docker compose up --build
```

Проверить адреса:
- http://localhost:8080/ — веб-интерфейс через Nginx;
- http://localhost:8080/docs — Swagger через Nginx;
- http://localhost:8080/health — проверка backend через Nginx;
- http://localhost:8000/docs — прямой Swagger backend.

Проверить контейнеры:

```powershell
docker compose ps
docker compose logs backend
docker compose logs db
docker compose logs frontend
```

Остановить контейнеры:

```powershell
docker compose down
```

## Автоматическая проверка

Workflow Docker Integration проверяет конфигурацию Compose, собирает образы, запускает PostgreSQL, backend и Nginx, затем обращается к странице, Swagger и health endpoint. После проверки workflow останавливает сервисы и удаляет временный volume.
