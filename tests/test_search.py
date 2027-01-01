def test_search_finds_tracks_and_public_playlists(client, auth_headers, sample_track):
    client.post("/playlists", headers=auth_headers, json={"name": "Kesariya Hits", "is_public": True})
    client.post("/playlists", headers=auth_headers, json={"name": "Kesariya Secret", "is_public": False})

    response = client.get("/search", params={"q": "kesariya"})
    assert response.status_code == 200
    body = response.json()
    assert [track["id"] for track in body["tracks"]] == [sample_track["id"]]
    assert [playlist["name"] for playlist in body["playlists"]] == ["Kesariya Hits"]

    by_artist = client.get("/search", params={"q": "arijit"})
    assert len(by_artist.json()["tracks"]) == 1

    empty = client.get("/search", params={"q": "nothing-matches-this"})
    assert empty.json() == {"tracks": [], "playlists": []}
