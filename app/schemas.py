from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    display_name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=128)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    display_name: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TrackCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    artist: str = Field(min_length=1, max_length=200)
    album: str | None = Field(default=None, max_length=200)
    genre: str | None = Field(default=None, max_length=80)
    duration_sec: int = Field(gt=0, le=24 * 60 * 60)
    audio_url: str = Field(min_length=1)


class TrackRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    artist: str
    album: str | None
    genre: str | None
    duration_sec: int
    audio_url: str
    owner_id: int
    created_at: datetime


class PlaylistCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str | None = None
    is_public: bool = False


class PlaylistUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None
    is_public: bool | None = None


class PlaylistSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    is_public: bool
    owner_id: int
    created_at: datetime


class PlaylistRead(PlaylistSummary):
    tracks: list[TrackRead] = []


class PlaylistTrackAdd(BaseModel):
    track_id: int


class SearchResult(BaseModel):
    tracks: list[TrackRead]
    playlists: list[PlaylistSummary]
