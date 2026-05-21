import json

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import Task, TaskStatus
from app.schemas import HealthResponse, TaskCreateResponse, TaskRead
from app.services.storage import save_upload_file
from app.services.task_processor import deserialize_objects

settings = get_settings()
router = APIRouter()


def task_to_schema(task: Task) -> TaskRead:
    return TaskRead(
        id=task.id,
        original_filename=task.original_filename,
        stored_filename=task.stored_filename,
        file_size=task.file_size,
        status=task.status,
        created_at=task.created_at,
        started_at=task.started_at,
        finished_at=task.finished_at,
        processing_time=task.processing_time,
        result_path=task.result_path,
        objects=deserialize_objects(task.objects_json),
        error_message=task.error_message,
    )


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", app=settings.app_name)


@router.post("/tasks/upload", response_model=TaskCreateResponse, status_code=status.HTTP_202_ACCEPTED)
def upload_image(file: UploadFile = File(...), db: Session = Depends(get_db)) -> TaskCreateResponse:
    stored_filename, file_path, file_size = save_upload_file(file)

    task = Task(
        original_filename=file.filename or stored_filename,
        stored_filename=stored_filename,
        file_path=file_path,
        file_size=file_size,
        status=TaskStatus.pending.value,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    return TaskCreateResponse(task_id=task.id, status=task.status)


@router.get("/tasks/{task_id}", response_model=TaskRead)
def get_task(task_id: int, db: Session = Depends(get_db)) -> TaskRead:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task_to_schema(task)


@router.get("/tasks", response_model=list[TaskRead])
def list_tasks(db: Session = Depends(get_db)) -> list[TaskRead]:
    tasks = db.query(Task).order_by(Task.created_at.desc()).all()
    return [task_to_schema(task) for task in tasks]


@router.get("/tasks/{task_id}/result")
def get_task_result(task_id: int, db: Session = Depends(get_db)) -> dict:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    if task.status == TaskStatus.failed.value:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=task.error_message or "Task failed",
        )

    if task.result_path is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Result is not ready")

    with open(task.result_path, encoding="utf-8") as f:
        return json.load(f)
