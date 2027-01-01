from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.database import Base, engine
from app.routers import auth, playlists, search, tracks

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "A Spotify-style music streaming backend built with FastAPI, SQLAlchemy and SQLite. "
        "It supports user accounts, a music catalog, playlists and catalog search."
    ),
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(tracks.router)
app.include_router(playlists.router)
app.include_router(search.router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}
