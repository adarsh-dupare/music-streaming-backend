from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Playlist, Track
from app.schemas import PlaylistSummary, SearchResult, TrackRead

router = APIRouter(tags=["search"])


@router.get("/search", response_model=SearchResult)
def search(
    q: str = Query(min_length=1, max_length=100),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> SearchResult:
    pattern = f"%{q.strip()}%"
    tracks = db.scalars(
        select(Track)
        .where(
            or_(
                Track.title.ilike(pattern),
                Track.artist.ilike(pattern),
                Track.album.ilike(pattern),
                Track.genre.ilike(pattern),
            )
        )
        .order_by(Track.title)
        .limit(limit)
    ).all()
    playlists = db.scalars(
        select(Playlist)
        .where(Playlist.is_public.is_(True), Playlist.name.ilike(pattern))
        .order_by(Playlist.name)
        .limit(limit)
    ).all()
    return SearchResult(
        tracks=[TrackRead.model_validate(track) for track in tracks],
        playlists=[PlaylistSummary.model_validate(playlist) for playlist in playlists],
    )
