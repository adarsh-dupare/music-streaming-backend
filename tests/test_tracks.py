def test_track_catalog_operations(client, auth_headers, second_user_headers, sample_track):
    listed = client.get("/tracks")
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["title"] == "Kesariya"

    fetched = client.get(f"/tracks/{sample_track['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["artist"] == "Arijit Singh"

    by_genre = client.get("/tracks", params={"genre": "Bollywood"})
    assert len(by_genre.json()) == 1
    assert client.get("/tracks", params={"genre": "Rock"}).json() == []

    missing = client.get("/tracks/9999")
    assert missing.status_code == 404


def test_track_creation_requires_authentication(client):
    payload = {
        "title": "Track",
        "artist": "Artist",
        "duration_sec": 120,
        "audio_url": "https://cdn.example.com/a.mp3",
    }
    assert client.post("/tracks", json=payload).status_code == 401


def test_track_validation_rejects_bad_duration(client, auth_headers):
    response = client.post(
        "/tracks",
        headers=auth_headers,
        json={
            "title": "Bad",
            "artist": "Artist",
            "duration_sec": 0,
            "audio_url": "https://cdn.example.com/a.mp3",
        },
    )
    assert response.status_code == 422


def test_only_owner_can_delete_track(client, auth_headers, second_user_headers, sample_track):
    forbidden = client.delete(f"/tracks/{sample_track['id']}", headers=second_user_headers)
    assert forbidden.status_code == 403

    deleted = client.delete(f"/tracks/{sample_track['id']}", headers=auth_headers)
    assert deleted.status_code == 204
    assert client.get(f"/tracks/{sample_track['id']}").status_code == 404
