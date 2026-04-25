# Challenge Gateway

Полностью готовый backend + веб-интерфейс для агрегатора хакатонов, олимпиад и техсоревнований.

## Что внутри
- FastAPI + Jinja2
- PostgreSQL + SQLAlchemy + Alembic
- JWT авторизация
- Парсер WikiCFP с retry/delay
- Планировщик APScheduler
- REST API с фильтрацией, пагинацией и поиском
- Bootstrap-интерфейс
- Prometheus + Grafana
- GitHub Actions
- pytest
- k6 сценарий

## Быстрый старт
1. Установи Docker Desktop.
2. Открой проект в терминале.
3. Запусти:
   ```bash
   docker compose up --build
   ```
4. Открой:
   - Сайт: http://localhost:8000
   - Swagger: http://localhost:8000/docs
   - Prometheus: http://localhost:9090
   - Grafana: http://localhost:3000

## Логин
- username: `admin`
- password: `admin123`

## Сбор данных
Внутри контейнера:
```bash
python -m app.collector
```

## Тесты
```bash
pytest
```

## k6
```bash
# локально, если установлен k6
k6 run tests/load_test.js
```
