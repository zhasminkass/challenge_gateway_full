from contextlib import asynccontextmanager
from datetime import timedelta
from fastapi import FastAPI, Request, Depends, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from prometheus_fastapi_instrumentator import Instrumentator
from apscheduler.schedulers.background import BackgroundScheduler

from app.db import get_db
from app.auth import authenticate_user, create_access_token, get_current_user
from app import crud, schemas
from app.config import settings
from app.collector import collect

scheduler = BackgroundScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not scheduler.running:
        scheduler.add_job(lambda: collect(20), "interval", hours=12, id="collector_job", replace_existing=True)
        scheduler.start()
    yield
    if scheduler.running:
        scheduler.shutdown()


app = FastAPI(title="Challenge Gateway", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
Instrumentator().instrument(app).expose(app)


@app.get("/", response_class=HTMLResponse)
def home(
    request: Request,
    search: str | None = None,
    location: str | None = None,
    tag: str | None = None,
    only_online: bool | None = None,
    db: Session = Depends(get_db),
):
    hackathons = crud.list_hackathons(db, search=search, location=location, tag=tag, only_online=only_online, limit=100, offset=0)
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "hackathons": hackathons,
            "search": search or "",
            "location": location or "",
            "tag": tag or "",
            "only_online": only_online,
        },
    )


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})


@app.post("/login", response_class=HTMLResponse)
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    if not authenticate_user(username, password):
        return templates.TemplateResponse("login.html", {"request": request, "error": "Неверный логин или пароль"}, status_code=400)
    token = create_access_token({"sub": username}, timedelta(minutes=settings.access_token_expire_minutes))
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie("access_token", token, httponly=True)
    return response


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.post("/api/auth/login", response_model=schemas.Token)
def api_login(payload: schemas.LoginRequest):
    if not authenticate_user(payload.username, payload.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": payload.username}, timedelta(minutes=settings.access_token_expire_minutes))
    return {"access_token": token, "token_type": "bearer"}


@app.get("/api/hackathons", response_model=list[schemas.HackathonOut])
def api_list_hackathons(
    search: str | None = None,
    location: str | None = None,
    tag: str | None = None,
    only_online: bool | None = None,
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    return crud.list_hackathons(db, search=search, location=location, tag=tag, only_online=only_online, limit=limit, offset=offset)


@app.post("/api/hackathons", response_model=schemas.HackathonOut)
def api_create_hackathon(payload: schemas.HackathonCreate, db: Session = Depends(get_db), _: str = Depends(get_current_user)):
    return crud.create_hackathon(db, payload)


@app.post("/api/collect")
def run_collection(limit: int = 50, _: str = Depends(get_current_user)):
    total = collect(limit)
    return {"status": "ok", "collected": total}
