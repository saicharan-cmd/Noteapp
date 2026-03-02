# FastAPI + MongoDB + Streamlit Notes App

## Run

```bash
docker compose up --build
```

## URLs

- Streamlit: http://localhost:8501
- FastAPI docs: http://localhost:8000/docs
- MongoDB: mongodb://localhost:27017

## CRUD API

- `POST /notes`
- `GET /notes`
- `GET /notes/{id}`
- `PUT /notes/{id}`
- `DELETE /notes/{id}`
- `GET /notes/stats`

## Useful Features Added

- Custom note ID support
- Find note by ID in UI
- Light and dark mode toggle in sidebar
- Tags and pinned notes
- Search by title/content (`GET /notes?search=...`)
- Filter by pinned (`GET /notes?pinned=true`)
- Filter by tag (`GET /notes?tag=work`)
- Created/updated timestamps
- Dashboard stats (total/pinned)

## Run Tests (Pytest)

```bash
pip install -r backend/requirements.txt -r backend/requirements-dev.txt
pytest backend/tests -q
```
