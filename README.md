# Music Streaming Backend

A Spotify-style music streaming backend built with **FastAPI**, **SQLAlchemy** and **SQLite**.
It provides user accounts, a music catalog, playlists and search through a documented REST API.

## Features

- **User accounts**: register, login and profile. Passwords are stored as salted PBKDF2-SHA256 hashes.
- **JWT authentication**: protected endpoints use Bearer tokens (PyJWT, HS256).
- **Track catalog**: create, list, filter by genre, paginate, fetch and delete tracks.
- **Playlists**: create, update, delete and control visibility (public or private).
- **Playlist tracks**: add and remove tracks with automatic ordering; duplicate adds are rejected.
- **Search**: search tracks by title, artist, album or genre and search public playlists by name.
- **Ownership rules**: only the owner can edit or delete a track or playlist.
- **Tests**: pytest suite with an isolated SQLite database per test.

## Tech Stack

| Layer | Choice |
| --- | --- |
| Web framework | FastAPI |
| ORM | SQLAlchemy 2.0 |
| Database | SQLite (switch by changing `DATABASE_URL`) |
| Validation | Pydantic v2 + pydantic-settings |
| Auth | OAuth2 password flow + JWT (PyJWT) |
| Testing | pytest + FastAPI TestClient |

## Project Structure

```
.
├── app/
│   ├── main.py          # FastAPI app, routers, startup table creation
│   ├── config.py        # Settings loaded from environment / .env
│   ├── database.py      # Engine, session factory, get_db dependency
│   ├── models.py        # User, Track, Playlist, PlaylistTrack tables
│   ├── schemas.py       # Pydantic request and response models
│   ├── security.py      # Password hashing and JWT helpers
│   ├── deps.py          # Current-user dependencies
│   └── routers/
│       ├── auth.py      # /auth endpoints
│       ├── tracks.py    # /tracks endpoints
│       ├── playlists.py # /playlists endpoints
│       └── search.py    # /search endpoint
├── tests/               # API tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # edit SECRET_KEY for production
uvicorn app.main:app --reload
```

Open the interactive docs at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).
The SQLite database file `music.db` is created on first start.

### Run with Docker

```bash
docker compose up --build
```

## API Endpoints

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| GET | `/health` | No | Health check |
| POST | `/auth/register` | No | Create an account |
| POST | `/auth/login` | No | Get a JWT (form fields `username`, `password`) |
| GET | `/auth/me` | Yes | Current user profile |
| GET | `/tracks` | No | List tracks (`genre`, `limit`, `offset`) |
| POST | `/tracks` | Yes | Add a track to the catalog |
| GET | `/tracks/{track_id}` | No | Get one track |
| DELETE | `/tracks/{track_id}` | Yes (owner) | Delete a track |
| GET | `/playlists` | Optional | Public playlists plus your own when logged in |
| POST | `/playlists` | Yes | Create a playlist |
| GET | `/playlists/{playlist_id}` | Optional | Playlist with ordered tracks |
| PATCH | `/playlists/{playlist_id}` | Yes (owner) | Update name, description or visibility |
| DELETE | `/playlists/{playlist_id}` | Yes (owner) | Delete a playlist |
| POST | `/playlists/{playlist_id}/tracks` | Yes (owner) | Add a track to a playlist |
| DELETE | `/playlists/{playlist_id}/tracks/{track_id}` | Yes (owner) | Remove a track from a playlist |
| GET | `/search?q=...` | No | Search tracks and public playlists |

## Example Usage

```bash
# 1. Register
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"adarsh@example.com","display_name":"Adarsh","password":"strongpass123"}'

# 2. Login and save the token
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/auth/login \
  -d "username=adarsh@example.com&password=strongpass123" | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# 3. Create a track
curl -X POST http://127.0.0.1:8000/tracks \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"title":"Kesariya","artist":"Arijit Singh","album":"Brahmastra","genre":"Bollywood","duration_sec":268,"audio_url":"https://cdn.example.com/kesariya.mp3"}'

# 4. Create a playlist and add the track
curl -X POST http://127.0.0.1:8000/playlists \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"Study Focus","description":"Songs for study time","is_public":true}'

curl -X POST http://127.0.0.1:8000/playlists/1/tracks \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"track_id":1}'

# 5. Search
curl "http://127.0.0.1:8000/search?q=kesariya"
```

## Run Tests

```bash
pytest -q
```

## Design Notes

- Passwords use PBKDF2-HMAC-SHA256 with a random salt per user, so the project needs no native build tools.
- Private playlists return `404` to other users to avoid leaking their existence.
- Duplicate tracks in a playlist return `409 Conflict`.
- The database layer is standard SQLAlchemy, so PostgreSQL or MySQL can be used by changing `DATABASE_URL`.

## Possible Next Steps

- Audio uploads to object storage and streaming with range requests
- Refresh tokens and token revocation
- Likes, listening history and recommendations
- Rate limiting and pagination links on list endpoints
- Alembic database migrations
