from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.deps import get_current_user, get_current_user_optional
from app.models import Playlist, PlaylistTrack, Track, User
from app.schemas import (
    PlaylistCreate,
    PlaylistRead,
    PlaylistSummary,
    PlaylistTrackAdd,
    PlaylistUpdate,
    TrackRead,
)

router = APIRouter(prefix="/playlists", tags=["playlists"])


def _get_playlist(db: Session, playlist_id: int) -> Playlist:
    playlist = db.scalar(
        select(Playlist)
        .options(selectinload(Playlist.items).selectinload(PlaylistTrack.track))
        .where(Playlist.id == playlist_id)
    )
    if playlist is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Playlist not found")
    return playlist


def _check_owner(playlist: Playlist, user: User) -> None:
    if playlist.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the owner can change this playlist")


def _to_read(playlist: Playlist) -> PlaylistRead:
    return PlaylistRead(
        id=playlist.id,
        name=playlist.name,
        description=playlist.description,
        is_public=playlist.is_public,
        owner_id=playlist.owner_id,
        created_at=playlist.created_at,
        tracks=[TrackRead.model_validate(item.track) for item in playlist.items],
    )


@router.get("", response_model=list[PlaylistSummary])
def list_playlists(
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
) -> list[Playlist]:
    stmt = select(Playlist).order_by(Playlist.id)
    if current_user is not None:
        stmt = stmt.where(or_(Playlist.is_public.is_(True), Playlist.owner_id == current_user.id))
    else:
        stmt = stmt.where(Playlist.is_public.is_(True))
    return list(db.scalars(stmt.offset(offset).limit(limit)).all())


@router.post("", response_model=PlaylistRead, status_code=status.HTTP_201_CREATED)
def create_playlist(
    payload: PlaylistCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PlaylistRead:
    playlist = Playlist(**payload.model_dump(), owner_id=current_user.id)
    db.add(playlist)
    db.commit()
    return _to_read(_get_playlist(db, playlist.id))


@router.get("/{playlist_id}", response_model=PlaylistRead)
def get_playlist(
    playlist_id: int,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
) -> PlaylistRead:
    playlist = _get_playlist(db, playlist_id)
    if not playlist.is_public and (current_user is None or playlist.owner_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Playlist not found")
    return _to_read(playlist)


@router.patch("/{playlist_id}", response_model=PlaylistRead)
def update_playlist(
    playlist_id: int,
    payload: PlaylistUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PlaylistRead:
    playlist = _get_playlist(db, playlist_id)
    _check_owner(playlist, current_user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(playlist, field, value)
    db.commit()
    return _to_read(_get_playlist(db, playlist.id))


@router.delete("/{playlist_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_playlist(
    playlist_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    playlist = _get_playlist(db, playlist_id)
    _check_owner(playlist, current_user)
    db.delete(playlist)
    db.commit()


@router.post("/{playlist_id}/tracks", response_model=PlaylistRead, status_code=status.HTTP_201_CREATED)
def add_track_to_playlist(
    playlist_id: int,
    payload: PlaylistTrackAdd,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PlaylistRead:
    playlist = _get_playlist(db, playlist_id)
    _check_owner(playlist, current_user)
    if db.get(Track, payload.track_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Track not found")
    if db.get(PlaylistTrack, {"playlist_id": playlist.id, "track_id": payload.track_id}) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Track is already in this playlist")

    last_position = db.scalar(
        select(func.coalesce(func.max(PlaylistTrack.position), 0)).where(
            PlaylistTrack.playlist_id == playlist.id
        )
    )
    db.add(PlaylistTrack(playlist_id=playlist.id, track_id=payload.track_id, position=last_position + 1))
    db.commit()
    return _to_read(_get_playlist(db, playlist.id))


@router.delete("/{playlist_id}/tracks/{track_id}", response_model=PlaylistRead)
def remove_track_from_playlist(
    playlist_id: int,
    track_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PlaylistRead:
    playlist = _get_playlist(db, playlist_id)
    _check_owner(playlist, current_user)
    item = db.get(PlaylistTrack, {"playlist_id": playlist.id, "track_id": track_id})
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Track is not in this playlist")
    db.delete(item)
    db.commit()
    return _to_read(_get_playlist(db, playlist.id))
