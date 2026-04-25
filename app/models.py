from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Table, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship
from app.db import Base

hackathon_tag = Table(
    "hackathon_tag",
    Base.metadata,
    Column("hackathon_id", Integer, ForeignKey("hackathons.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class Organizer(Base):
    __tablename__ = "organizers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True)
    website = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    hackathons = relationship("Hackathon", back_populates="organizer")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    hackathons = relationship("Hackathon", secondary=hackathon_tag, back_populates="tags")


class Hackathon(Base):
    __tablename__ = "hackathons"
    __table_args__ = (UniqueConstraint("url", name="uq_hackathon_url"),)

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    start_date = Column(Date, nullable=True, index=True)
    end_date = Column(Date, nullable=True)
    deadline = Column(Date, nullable=True, index=True)
    location = Column(String(255), nullable=True, index=True)
    prize = Column(String(255), nullable=True)
    url = Column(String(1000), nullable=False)
    raw_source = Column(String(100), nullable=False, default="manual")
    is_online = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    organizer_id = Column(Integer, ForeignKey("organizers.id"), nullable=True)
    organizer = relationship("Organizer", back_populates="hackathons")
    tags = relationship("Tag", secondary=hackathon_tag, back_populates="hackathons")
