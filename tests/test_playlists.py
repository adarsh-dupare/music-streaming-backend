def test_playlist_lifecycle(client, auth_headers, sample_track):
    created = client.post(
        "/playlists",
        headers=auth_headers,
        json={"name": "Study Focus", "description": "Songs for study time", "is_public": True},
    )
    assert created.status_code == 201
    playlist_id = created.json()["id"]
    assert created.json()["tracks"] == []

    added = client.post(
        f"/playlists/{playlist_id}/tracks",
        headers=auth_headers,
        json={"track_id": sample_track["id"]},
    )
    assert added.status_code == 201
    assert [track["id"] for track in added.json()["tracks"]] == [sample_track["id"]]

    duplicate = client.post(
        f"/playlists/{playlist_id}/tracks",
        headers=auth_headers,
        json={"track_id": sample_track["id"]},
    )
    assert duplicate.status_code == 409

    renamed = client.patch(
        f"/playlists/{playlist_id}",
        headers=auth_headers,
        json={"name": "Deep Focus"},
    )
    assert renamed.status_code == 200
    assert renamed.json()["name"] == "Deep Focus"

    removed = client.delete(
        f"/playlists/{playlist_id}/tracks/{sample_track['id']}",
        headers=auth_headers,
    )
    assert removed.status_code == 200
    assert removed.json()["tracks"] == []

    deleted = client.delete(f"/playlists/{playlist_id}", headers=auth_headers)
    assert deleted.status_code == 204
    assert client.get(f"/playlists/{playlist_id}").status_code == 404


def test_private_playlist_is_hidden_from_other_users(client, auth_headers, second_user_headers, sample_track):
    created = client.post(
        "/playlists",
        headers=auth_headers,
        json={"name": "Private Mix", "is_public": False},
    )
    playlist_id = created.json()["id"]

    assert client.get(f"/playlists/{playlist_id}").status_code == 404
    assert client.get(f"/playlists/{playlist_id}", headers=second_user_headers).status_code == 404
    assert client.get(f"/playlists/{playlist_id}", headers=auth_headers).status_code == 200

    public_list = client.get("/playlists")
    assert all(item["id"] != playlist_id for item in public_list.json())

    forbidden = client.post(
        f"/playlists/{playlist_id}/tracks",
        headers=second_user_headers,
        json={"track_id": sample_track["id"]},
    )
    assert forbidden.status_code == 403


def test_adding_unknown_track_returns_404(client, auth_headers):
    created = client.post("/playlists", headers=auth_headers, json={"name": "Mix"})
    playlist_id = created.json()["id"]
    response = client.post(
        f"/playlists/{playlist_id}/tracks",
        headers=auth_headers,
        json={"track_id": 424242},
    )
    assert response.status_code == 404
