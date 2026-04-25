from __future__ import annotations
import time
from datetime import datetime
from typing import Optional
import requests
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from app.config import settings
from app.db import SessionLocal
from app import schemas, crud

BASE_URL = "http://www.wikicfp.com/cfp/allcat"


def parse_date(value: str) -> Optional[datetime.date]:
    value = value.strip()
    if not value or value.lower() in {"tbd", "n/a"}:
        return None
    for fmt in ("%b %d, %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def fetch_page(page: int) -> str:
    headers = {"User-Agent": settings.collector_user_agent}
    url = f"{BASE_URL}?page={page}"
    last_error = None
    for _ in range(3):
        try:
            response = requests.get(url, headers=headers, timeout=20)
            response.raise_for_status()
            return response.text
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            time.sleep(settings.collector_delay_seconds)
    raise RuntimeError(f"Failed to fetch page {page}: {last_error}")


def collect(limit: int = 50, db: Session | None = None) -> int:
    own_session = db is None
    db = db or SessionLocal()
    collected = 0
    page = 1

    try:
        while collected < limit:
            html = fetch_page(page)
            soup = BeautifulSoup(html, "html.parser")
            container = soup.find("div", class_="contsec")
            table = container.find("table") if container else None
            if not table:
                break
            rows = table.find_all("tr")[1:]
            if not rows:
                break
            for row in rows:
                cols = row.find_all("td")
                if len(cols) < 5:
                    continue
                title_link = cols[0].find("a")
                if not title_link:
                    continue
                title = title_link.get_text(strip=True)
                if not title:
                    continue
                href = title_link.get("href", "")
                full_url = f"http://www.wikicfp.com{href}" if href.startswith("/") else href
                start_date = parse_date(cols[1].get_text(" ", strip=True))
                end_date = parse_date(cols[2].get_text(" ", strip=True))
                deadline = parse_date(cols[3].get_text(" ", strip=True))
                location = cols[4].get_text(" ", strip=True)
                tags = title.split()[:3]
                payload = schemas.HackathonCreate(
                    title=title,
                    start_date=start_date,
                    end_date=end_date,
                    deadline=deadline,
                    location=location,
                    url=full_url,
                    raw_source="WikiCFP",
                    is_online="online" in location.lower(),
                    organizer_name="WikiCFP",
                    tags=tags,
                )
                created = crud.create_hackathon(db, payload)
                if created:
                    collected += 1
                if collected >= limit:
                    break
            page += 1
            time.sleep(settings.collector_delay_seconds)
    finally:
        if own_session:
            db.close()
    return collected


if __name__ == "__main__":
    total = collect(50)
    print(f"Collected {total} records")
