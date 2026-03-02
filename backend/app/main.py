from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Query, status
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from typing import Optional
import os

app = FastAPI(title="Notes API", version="1.0.0")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo:27017")
DB_NAME = os.getenv("DB_NAME", "notes_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "notes")

mongo_client: Optional[AsyncIOMotorClient] = None
collection = None


class NoteCreate(BaseModel):
    id: Optional[str] = Field(None, min_length=1, max_length=100)
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    tags: list[str] = Field(default_factory=list)
    pinned: bool = False


class NoteUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    tags: Optional[list[str]] = None
    pinned: Optional[bool] = None


class NoteResponse(BaseModel):
    id: str
    title: str
    content: str
    tags: list[str]
    pinned: bool
    created_at: str
    updated_at: str


def serialize_note(note: dict) -> NoteResponse:
    return NoteResponse(
        id=str(note["_id"]),
        title=note["title"],
        content=note["content"],
        tags=note.get("tags", []),
        pinned=note.get("pinned", False),
        created_at=note.get("created_at", ""),
        updated_at=note.get("updated_at", ""),
    )


def build_id_query(note_id: str) -> dict:
    clean_id = note_id.strip()
    if not clean_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid note id")

    if ObjectId.is_valid(clean_id):
        return {"$or": [{"_id": clean_id}, {"_id": ObjectId(clean_id)}]}
    return {"_id": clean_id}


def clean_tags(tags: list[str]) -> list[str]:
    cleaned = []
    seen = set()
    for tag in tags:
        value = tag.strip().lower()
        if value and value not in seen:
            cleaned.append(value)
            seen.add(value)
    return cleaned


@app.on_event("startup")
async def startup_event() -> None:
    global mongo_client, collection
    mongo_client = AsyncIOMotorClient(MONGO_URI)
    collection = mongo_client[DB_NAME][COLLECTION_NAME]


@app.on_event("shutdown")
async def shutdown_event() -> None:
    if mongo_client is not None:
        mongo_client.close()


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.post("/notes", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(payload: NoteCreate) -> NoteResponse:
    now = datetime.now(timezone.utc).isoformat()
    document = {
        "_id": payload.id.strip() if payload.id else str(ObjectId()),
        "title": payload.title,
        "content": payload.content,
        "tags": clean_tags(payload.tags),
        "pinned": payload.pinned,
        "created_at": now,
        "updated_at": now,
    }
    try:
        await collection.insert_one(document)
    except DuplicateKeyError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Note id already exists")

    created = await collection.find_one({"_id": document["_id"]})
    return serialize_note(created)


@app.get("/notes", response_model=list[NoteResponse])
async def list_notes(
    search: Optional[str] = Query(None),
    pinned: Optional[bool] = Query(None),
    tag: Optional[str] = Query(None),
) -> list[NoteResponse]:
    query = {}
    if search and search.strip():
        pattern = search.strip()
        query["$or"] = [
            {"title": {"$regex": pattern, "$options": "i"}},
            {"content": {"$regex": pattern, "$options": "i"}},
        ]
    if pinned is not None:
        query["pinned"] = pinned
    if tag and tag.strip():
        query["tags"] = tag.strip().lower()

    notes = []
    cursor = collection.find(query).sort([("pinned", -1), ("updated_at", -1)])
    async for note in cursor:
        notes.append(serialize_note(note))
    return notes


@app.get("/notes/stats")
async def notes_stats() -> dict:
    total = await collection.count_documents({})
    pinned = await collection.count_documents({"pinned": True})
    return {"total": total, "pinned": pinned}


@app.get("/notes/{note_id}", response_model=NoteResponse)
async def get_note(note_id: str) -> NoteResponse:
    note = await collection.find_one(build_id_query(note_id))
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return serialize_note(note)


@app.put("/notes/{note_id}", response_model=NoteResponse)
async def update_note(note_id: str, payload: NoteUpdate) -> NoteResponse:
    update_fields = {k: v for k, v in payload.model_dump().items() if v is not None}

    if not update_fields:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields to update")
    if "tags" in update_fields:
        update_fields["tags"] = clean_tags(update_fields["tags"])
    update_fields["updated_at"] = datetime.now(timezone.utc).isoformat()

    result = await collection.update_one(build_id_query(note_id), {"$set": update_fields})
    if result.matched_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")

    updated = await collection.find_one(build_id_query(note_id))
    return serialize_note(updated)


@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(note_id: str) -> None:
    result = await collection.delete_one(build_id_query(note_id))
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
