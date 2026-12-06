# REST API: примеры запросов и ответов

Адрес сервера: http://localhost:8000

## Регистрация — 201 Created

POST /api/users

```json
{
  "username": "musicfan",
  "email": "musicfan@example.com",
  "password": "StrongPass123"
}
```

Ответ содержит id, username, email, is_active и created_at. Пароль и password_hash не возвращаются.

## Вход — 200 OK

POST /api/auth/login

```json
{
  "email": "musicfan@example.com",
  "password": "StrongPass123"
}
```

Ответ: access_token, token_type и expires_in.

## Получение текущего пользователя — 200 OK

GET /api/auth/me

Заголовок: Authorization: Bearer <JWT>

## Создание исполнителя — 201 Created

POST /api/artists

```json
{
  "name": "Кино",
  "country": "Россия",
  "bio": "Российская рок-группа"
}
```

Требуется JWT.

## Создание трека — 201 Created

POST /api/tracks

```json
{
  "artist_id": 1,
  "title": "Группа крови",
  "genre": "Рок",
  "duration_sec": 280,
  "release_year": 1988
}
```

Требуется JWT.

## Создание плейлиста — 201 Created

POST /api/playlists

```json
{
  "title": "Любимые песни",
  "description": "Моя подборка",
  "is_public": true
}
```

Владелец определяется по JWT, поэтому пользователь не может создать плейлист от имени другого аккаунта.

## HTTP-статусы

| Код | Значение |
|---|---|
| 200 | Запрос выполнен успешно |
| 201 | Ресурс создан |
| 204 | Ресурс удалён |
| 400 | Неверные данные, например старый пароль |
| 401 | Нет токена, токен недействителен или неверный пароль |
| 404 | Исполнитель, трек или плейлист не найден |
| 409 | Дубликат или нарушение ограничения БД |
| 422 | Ошибка проверки входных данных |

## Выход и отзыв токена

POST /api/auth/logout

Требуется Authorization: Bearer <JWT>. Идентификатор токена записывается в revoked_tokens, после чего этот JWT больше не принимается.

## Смена пароля

POST /api/auth/change-password

```json
{
  "current_password": "StrongPass123",
  "new_password": "NewStrongPass456"
}
```

Требуется JWT. Новый пароль хешируется перед сохранением.
