def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_user_create_and_list(client):
    created = client.post(
        "/api/users",
        json={"username": "yaroslav", "email": "yaroslav@example.com"},
    )
    assert created.status_code == 201
    assert created.json()["username"] == "yaroslav"

    listed = client.get("/api/users")
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_duplicate_user_returns_conflict(client):
    data = {"username": "yaroslav", "email": "yaroslav@example.com"}
    assert client.post("/api/users", json=data).status_code == 201

    duplicate = client.post(
        "/api/users",
        json={"username": "yaroslav", "email": "another@example.com"},
    )
    assert duplicate.status_code == 409


def test_invalid_user_email_is_rejected(client):
    response = client.post(
        "/api/users",
        json={"username": "yaroslav", "email": "not-an-email"},
    )
    assert response.status_code == 422


def test_artist_search(client):
    client.post("/api/artists", json={"name": "Кино", "country": "Россия"})
    client.post("/api/artists", json={"name": "Queen", "country": "UK"})

    response = client.get("/api/artists", params={"name": "Ки"})
    assert response.status_code == 200
    assert [artist["name"] for artist in response.json()] == ["Кино"]


def test_track_create_filter_get_and_delete(client):
    artist = client.post(
        "/api/artists", json={"name": "Кино", "country": "Россия"}
    ).json()
    track_data = {
        "title": "Группа крови",
        "album": "Группа крови",
        "release_year": 1988,
        "genre": "Рок",
        "artist_id": artist["id"],
    }

    created = client.post("/api/tracks", json=track_data)
    assert created.status_code == 201
    track_id = created.json()["id"]

    filtered = client.get("/api/tracks", params={"genre": "Рок"})
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1

    found = client.get(f"/api/tracks/{track_id}")
    assert found.status_code == 200
    assert found.json()["title"] == "Группа крови"

    deleted = client.delete(f"/api/tracks/{track_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/tracks/{track_id}").status_code == 404


def test_track_requires_existing_artist(client):
    response = client.post(
        "/api/tracks",
        json={"title": "Track", "artist_id": 999},
    )
    assert response.status_code == 404


def test_playlist_track_lifecycle(client):
    user = client.post(
        "/api/users",
        json={"username": "musicfan", "email": "fan@example.com"},
    ).json()
    artist = client.post("/api/artists", json={"name": "Кино"}).json()
    track = client.post(
        "/api/tracks",
        json={"title": "Пачка сигарет", "artist_id": artist["id"]},
    ).json()
    playlist = client.post(
        "/api/playlists",
        json={"title": "Избранное", "user_id": user["id"]},
    ).json()

    url = f"/api/playlists/{playlist['id']}/tracks/{track['id']}"
    assert client.post(url).status_code == 200
    assert client.post(url).status_code == 200

    listed = client.get(f"/api/playlists/{playlist['id']}/tracks")
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    assert client.delete(url).status_code == 204
    assert client.get(f"/api/playlists/{playlist['id']}/tracks").json() == []


def test_playlist_requires_existing_user(client):
    response = client.post(
        "/api/playlists",
        json={"title": "Избранное", "user_id": 999},
    )
    assert response.status_code == 404
