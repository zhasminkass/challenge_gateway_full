from sqlalchemy.orm import Session
from app.db import SessionLocal
from app import crud, models, schemas


def seed_data(db: Session):
    if db.query(models.Hackathon).count() > 0:
        return
    samples = [
        schemas.HackathonCreate(
            title="AI Builders Hackathon",
            description="24-hour online hackathon for AI products.",
            location="Online",
            prize="$10,000",
            url="https://example.com/ai-builders",
            raw_source="seed",
            is_online=True,
            organizer_name="Open Innovation Lab",
            organizer_website="https://example.com",
            tags=["AI", "LLM", "Backend"],
        ),
        schemas.HackathonCreate(
            title="Cyber Defense Challenge",
            description="Capture-the-flag and security engineering competition.",
            location="Almaty",
            prize="$5,000",
            url="https://example.com/cyber-defense",
            raw_source="seed",
            is_online=False,
            organizer_name="Security Hub",
            tags=["Cybersecurity", "CTF"],
        ),
        schemas.HackathonCreate(
            title="Data Science Olympiad",
            description="Competition for students in ML and analytics.",
            location="Astana",
            prize="Internship + grants",
            url="https://example.com/ds-olympiad",
            raw_source="seed",
            is_online=False,
            organizer_name="EduTech Kazakhstan",
            tags=["ML", "Analytics", "Education"],
        ),
    ]
    for sample in samples:
        crud.create_hackathon(db, sample)


def main():
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
