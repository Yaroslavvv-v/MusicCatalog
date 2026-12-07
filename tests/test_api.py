def test_home_page_serves_jinja_template(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Открой свой музыкальный каталог" in response.text
    assert "/static/app.js" in response.text


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_register_hashes_password_and_lists_user(client, registered_user, auth_headers):
    assert registered_user["username"] == "yaroslav"
    assert "password_hash" not in registered_user
    listed = client.get("/api/users", headers=auth_headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_duplicate_user_returns_conflict(client):
    data = {"username": "yaroslav", "email": "yaroslav@example.com", "password": "StrongPass123"}
    assert client.post("/api/users", json=data).status_code == 201
    duplicate = client.post(
        "/api/users",
        json={"username": "yaroslav", "email": "another@example.com", "password": "StrongPass123"},
    )
    assert duplicate.status_code == 409


def test_invalid_user_email_is_rejected(client):
    response = client.post(
        "/api/users",
        json={"username": "yaroslav", "email": "not-an-email", "password": "StrongPass123"},
    )
    assert response.status_code == 422


def test_authentication_and_protected_endpoint(client, registered_user):
    assert client.get("/api/users").status_code == 401
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "yaroslav@example.com", "password": "wrong-password"},
    )
    assert bad_login.status_code == 401
    login = client.post(
        "/api/auth/login",
        json={"email": "yaroslav@example.com", "password": "StrongPass123"},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    assert client.get("/api/auth/me", headers=headers).status_code == 200
    assert client.get("/api/users", headers=headers).status_code == 200


def test_logout_revokes_token(client, auth_headers):
    logout = client.post("/api/auth/logout", headers=auth_headers)
    assert logout.status_code == 200
    assert client.get("/api/auth/me", headers=auth_headers).status_code == 401


def test_change_password(client, auth_headers):
    changed = client.post(
        "/api/auth/change-password",
        headers=auth_headers,
        json={"current_password": "StrongPass123", "new_password": "NewStrongPass456"},
    )
    assert changed.status_code == 200
    old_login = client.post(
        "/api/auth/login",
        json={"email": "yaroslav@example.com", "password": "StrongPass123"},
    )
    new_login = client.post(
        "/api/auth/login",
        json={"email": "yaroslav@example.com", "password": "NewStrongPass456"},
    )
    assert old_login.status_code == 401
    assert new_login.status_code == 200


def test_artist_and_track_crud(client, auth_headers):
    artist = client.post(
        "/api/artists",
        headers=auth_headers,
        json={"name": "Кино", "country": "Россия"},
    )
    assert artist.status_code == 201
    artist_id = artist.json()["id"]

    track = client.post(
        "/api/tracks",
        headers=auth_headers,
        json={"artist_id": artist_id, "title": "Группа крови", "genre": "Рок", "duration_sec": 280, "release_year": 1988},
    )
    assert track.status_code == 201
    track_id = track.json()["id"]
    assert client.get("/api/tracks", params={"genre": "Рок"}).status_code == 200
    assert client.get(f"/api/tracks/{track_id}").status_code == 200
    assert client.put(
        f"/api/tracks/{track_id}",
        headers=auth_headers,
        json={"artist_id": artist_id, "title": "Звезда по имени Солнце", "genre": "Рок", "duration_sec": 240, "release_year": 1989},
    ).status_code == 200
    assert client.delete(f"/api/tracks/{track_id}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/tracks/{track_id}").status_code == 404


def test_playlist_belongs_to_authenticated_user(client, auth_headers):
    playlist = client.post(
        "/api/playlists",
        headers=auth_headers,
        json={"title": "Избранное", "description": "Любимые треки"},
    )
    assert playlist.status_code == 201
    playlist_id = playlist.json()["id"]
    assert client.get("/api/playlists", headers=auth_headers).status_code == 200
    assert client.get(f"/api/playlists/{playlist_id}", headers=auth_headers).status_code == 200
    assert client.delete(f"/api/playlists/{playlist_id}", headers=auth_headers).status_code == 204


def test_playlist_rejects_anonymous_access(client):
    assert client.post("/api/playlists", json={"title": "Private"}).status_code == 401


def test_user_can_update_profile_and_delete_account(client, auth_headers):
    updated = client.put(
        "/api/users/me",
        headers=auth_headers,
        json={"username": "new_yaroslav"},
    )
    assert updated.status_code == 200
    assert updated.json()["username"] == "new_yaroslav"

    deleted = client.request(
        "DELETE",
        "/api/users/me",
        headers=auth_headers,
        json={"password": "StrongPass123"},
    )
    assert deleted.status_code == 204
    assert client.get("/api/auth/me", headers=auth_headers).status_code == 401


def test_playlist_can_add_and_remove_track(client, auth_headers):
    artist = client.post(
        "/api/artists",
        headers=auth_headers,
        json={"name": "Queen"},
    ).json()
    track = client.post(
        "/api/tracks",
        headers=auth_headers,
        json={
            "artist_id": artist["id"],
            "title": "Don't Stop Me Now",
            "genre": "Рок",
            "duration_sec": 209,
            "release_year": 1978,
        },
    ).json()
    playlist = client.post(
        "/api/playlists",
        headers=auth_headers,
        json={"title": "Rock"},
    ).json()

    url = f"/api/playlists/{playlist['id']}/tracks/{track['id']}"
    added = client.post(url, headers=auth_headers)
    assert added.status_code == 200
    assert len(added.json()["tracks"]) == 1
    assert client.post(url, headers=auth_headers).status_code == 200

    removed = client.delete(url, headers=auth_headers)
    assert removed.status_code == 204
    refreshed = client.get(
        f"/api/playlists/{playlist['id']}",
        headers=auth_headers,
    )
    assert refreshed.status_code == 200
    assert refreshed.json()["tracks"] == []
