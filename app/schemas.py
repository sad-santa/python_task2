from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DetectedObject(BaseModel):
    label: str
    probability: float = Field(ge=0.0, le=1.0)


class TaskCreateResponse(BaseModel):
    task_id: int
    status: str


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    stored_filename: str
    file_size: int
    status: str
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
    processing_time: float | None = None
    result_path: str | None = None
    objects: list[DetectedObject] = []
    error_message: str | None = None


class HealthResponse(BaseModel):
    status: str
    app: str
