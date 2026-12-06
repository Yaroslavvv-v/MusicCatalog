# REST API — MusicCatalog

Базовый адрес: `http://127.0.0.1:8000/api`

Формат данных: JSON. Для ошибок FastAPI возвращает JSON с полем `detail`.

| Метод | URL | Назначение |
|---|---|---|
| POST | /users | Создать пользователя |
| GET | /users | Получить пользователей |
| POST | /artists | Создать исполнителя |
| GET | /artists?name=... | Список исполнителей / поиск |
| POST | /tracks | Добавить композицию |
| GET | /tracks | Список композиций с фильтрами |
| GET | /tracks/{track_id} | Получить композицию |
| DELETE | /tracks/{track_id} | Удалить композицию |
| POST | /playlists | Создать плейлист |
| POST | /playlists/{playlist_id}/tracks/{track_id} | Добавить песню в плейлист |
| DELETE | /playlists/{playlist_id}/tracks/{track_id} | Удалить песню из плейлиста |
| GET | /playlists/{playlist_id}/tracks | Получить песни плейлиста |

## Пример запроса POST /artists
```json
{"name": "Кино", "country": "Россия"}
```
Ответ `201 Created`:
```json
{"id": 1, "name": "Кино", "country": "Россия"}
```

## Пример запроса POST /tracks
```json
{
  "title": "Группа крови",
  "album": "Группа крови",
  "release_year": 1988,
  "genre": "Рок",
  "artist_id": 1
}
```

## Фильтрация GET /tracks
- `search` — часть названия композиции;
- `artist_id` — идентификатор исполнителя;
- `genre` — жанр;
- `limit` — размер страницы от 1 до 100;
- `offset` — смещение, начиная с 0.

Swagger UI доступен по адресу `/docs`, OpenAPI JSON — `/openapi.json`.
