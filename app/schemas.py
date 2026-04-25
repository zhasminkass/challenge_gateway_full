from datetime import date
from typing import Optional, List
from pydantic import BaseModel, HttpUrl


class Token(BaseModel):
    access_token: str
    token_type: str


class LoginRequest(BaseModel):
    username: str
    password: str


class OrganizerOut(BaseModel):
    id: int
    name: str
    website: Optional[str] = None

    class Config:
        from_attributes = True


class TagOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class HackathonCreate(BaseModel):
    title: str
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    deadline: Optional[date] = None
    location: Optional[str] = None
    prize: Optional[str] = None
    url: str
    raw_source: str = "manual"
    is_online: bool = False
    organizer_name: Optional[str] = None
    organizer_website: Optional[str] = None
    tags: List[str] = []


class HackathonOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    deadline: Optional[date] = None
    location: Optional[str] = None
    prize: Optional[str] = None
    url: str
    raw_source: str
    is_online: bool
    organizer: Optional[OrganizerOut] = None
    tags: List[TagOut] = []

    class Config:
        from_attributes = True
