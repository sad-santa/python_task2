import json
import time
from datetime import datetime

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Task, TaskStatus
from app.schemas import DetectedObject
from app.services.classifier import classify_image

settings = get_settings()


def serialize_objects(objects: list[DetectedObject]) -> str:
    return json.dumps([obj.model_dump() for obj in objects], ensure_ascii=False)


def deserialize_objects(objects_json: str | None) -> list[DetectedObject]:
    if not objects_json:
        return []
    return [DetectedObject(**item) for item in json.loads(objects_json)]


def save_result_file(task_id: int, objects: list[DetectedObject]) -> str:
    result_path = settings.result_dir / f"task_{task_id}_result.json"
    payload = {"task_id": task_id, "objects": [obj.model_dump() for obj in objects]}
    result_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(result_path)


def process_task(db: Session, task: Task) -> Task:
    task.status = TaskStatus.processing.value
    task.started_at = datetime.utcnow()
    task.error_message = None
    db.commit()
    db.refresh(task)

    started = time.perf_counter()

    try:
        objects = classify_image(task.file_path)
        result_path = save_result_file(task.id, objects)

        task.status = TaskStatus.done.value
        task.result_path = result_path
        task.objects_json = serialize_objects(objects)
    except Exception as exc:
        task.status = TaskStatus.failed.value
        task.error_message = str(exc)
    finally:
        task.finished_at = datetime.utcnow()
        task.processing_time = round(time.perf_counter() - started, 4)
        db.commit()
        db.refresh(task)

    return task


def get_next_pending_task(db: Session) -> Task | None:
    return (
        db.query(Task)
        .filter(Task.status == TaskStatus.pending.value)
        .order_by(Task.created_at.asc())
        .first()
    )
