from sqlalchemy.orm import Session
from sqlalchemy import or_
from app import models, schemas


def get_or_create_organizer(db: Session, name: str | None, website: str | None = None):
    if not name:
        return None
    organizer = db.query(models.Organizer).filter(models.Organizer.name == name).first()
    if organizer:
        if website and organizer.website != website:
            organizer.website = website
        return organizer
    organizer = models.Organizer(name=name, website=website)
    db.add(organizer)
    db.flush()
    return organizer


def get_or_create_tags(db: Session, tag_names: list[str]):
    tags = []
    for name in {t.strip() for t in tag_names if t and t.strip()}:
        tag = db.query(models.Tag).filter(models.Tag.name.ilike(name)).first()
        if not tag:
            tag = models.Tag(name=name)
            db.add(tag)
            db.flush()
        tags.append(tag)
    return tags


def create_hackathon(db: Session, payload: schemas.HackathonCreate):
    existing = db.query(models.Hackathon).filter(models.Hackathon.url == payload.url).first()
    if existing:
        return existing
    organizer = get_or_create_organizer(db, payload.organizer_name, payload.organizer_website)
    hackathon = models.Hackathon(
        title=payload.title,
        description=payload.description,
        start_date=payload.start_date,
        end_date=payload.end_date,
        deadline=payload.deadline,
        location=payload.location,
        prize=payload.prize,
        url=payload.url,
        raw_source=payload.raw_source,
        is_online=payload.is_online,
        organizer=organizer,
    )
    hackathon.tags = get_or_create_tags(db, payload.tags)
    db.add(hackathon)
    db.commit()
    db.refresh(hackathon)
    return hackathon


def list_hackathons(
    db: Session,
    search: str | None = None,
    location: str | None = None,
    tag: str | None = None,
    only_online: bool | None = None,
    limit: int = 20,
    offset: int = 0,
):
    query = db.query(models.Hackathon)
    if search:
        query = query.filter(
            or_(
                models.Hackathon.title.ilike(f"%{search}%"),
                models.Hackathon.description.ilike(f"%{search}%"),
                models.Hackathon.location.ilike(f"%{search}%"),
            )
        )
    if location:
        query = query.filter(models.Hackathon.location.ilike(f"%{location}%"))
    if only_online is not None:
        query = query.filter(models.Hackathon.is_online == only_online)
    if tag:
        query = query.join(models.Hackathon.tags).filter(models.Tag.name.ilike(f"%{tag}%"))
    return query.order_by(models.Hackathon.deadline.is_(None), models.Hackathon.deadline.asc()).offset(offset).limit(limit).all()
