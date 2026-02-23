"""""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from uuid import UUID, uuid4
from datetime import datetime, timezone
from typing import Optional

app = FastAPI(title="Maintenance Records API")

# In-memory data store
records: dict[UUID, dict] = {}


# --- Pydantic Models ---

class MaintenanceRecord(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    equipment_name: str
    description: str
    priority: str
    status: str
    technician: str
    department: str


class MaintenanceRecordUpdate(BaseModel):
    equipment_name: str | None = None
    description: str | None = None
    priority: str | None = None
    status: str | None = None
    technician: str | None = None
    department: str | None = None


# --- Endpoints ---

@app.post("/records", response_model=MaintenanceRecord, status_code=201)
def create_record(record: MaintenanceRecord):
    new_record = MaintenanceRecord(
        equipment_name=record.equipment_name,
        description=record.description,
        priority=record.priority,
        status=record.status,
        technician=record.technician,
        department=record.department,
    )
    records[new_record.id] = new_record.model_dump()
    return new_record


@app.get("/records", response_model=list[MaintenanceRecord])
def get_all_records():
    return list(records.values())


@app.get("/records/{record_id}", response_model=MaintenanceRecord)
def get_record(record_id: UUID):
    if record_id not in records:
        raise HTTPException(status_code=404, detail=f"Record with id '{record_id}' not found.")
    return records[record_id]


@app.put("/records/{record_id}", response_model=MaintenanceRecord)
def put_record(record_id: UUID, record: MaintenanceRecord):
    now = datetime.now(timezone.utc)
    if record_id in records:
        existing = records[record_id]
        updated = MaintenanceRecord(
            id=record_id,
            created_at=existing["created_at"],
            updated_at=now,
            equipment_name=record.equipment_name,
            description=record.description,
            priority=record.priority,
            status=record.status,
            technician=record.technician,
            department=record.department,
        )
        records[record_id] = updated.model_dump()
        return updated
    else:
        new_record = MaintenanceRecord(
            id=record_id,
            created_at=now,
            updated_at=now,
            equipment_name=record.equipment_name,
            description=record.description,
            priority=record.priority,
            status=record.status,
            technician=record.technician,
            department=record.department,
        )
        records[record_id] = new_record.model_dump()
        from fastapi.responses import JSONResponse
        return JSONResponse(content=new_record.model_dump(mode="json"), status_code=201)


@app.patch("/records/{record_id}", response_model=MaintenanceRecord)
def patch_record(record_id: UUID, updates: MaintenanceRecordUpdate):
    if record_id not in records:
        raise HTTPException(status_code=404, detail=f"Record with id '{record_id}' not found.")
    existing = records[record_id]
    patch_data = updates.model_dump(exclude_unset=True)
    existing.update(patch_data)
    existing["updated_at"] = datetime.now(timezone.utc)
    records[record_id] = existing
    return existing


@app.delete("/records/{record_id}", status_code=204)
def delete_record(record_id: UUID):
    if record_id not in records:
        raise HTTPException(status_code=404, detail=f"Record with id '{record_id}' not found.")
    del records[record_id]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
"""""

from fastapi import FastAPI

app = FastAPI()

@app.get("/items")
def get_items():
    return {"message": "Hello, World!", "items": ["item1", "item2", "item3"]}

@app.get("/items/{item_id}")
def get_item(item_id: int):
    return {"item_id": item_id, "name": f"Item {item_id}"}