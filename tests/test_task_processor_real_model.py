from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from app.models import Task, TaskStatus
from app.services.task_processor import deserialize_objects, process_task


@pytest.mark.model
def test_process_task_with_real_model(db_session: Session, temp_image: Path):
    task = Task(
        original_filename="test_image.jpg",
        stored_filename="stored_test_image.jpg",
        file_path=str(temp_image),
        file_size=temp_image.stat().st_size,
        status=TaskStatus.pending.value,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    processed = process_task(db_session, task)

    assert processed.status == TaskStatus.done.value
    assert processed.processing_time is not None
    assert processed.processing_time >= 0
    assert processed.result_path is not None
    assert Path(processed.result_path).exists()

    objects = deserialize_objects(processed.objects_json)
    assert len(objects) > 0
    assert all(obj.label for obj in objects)
    assert all(0.0 <= obj.probability <= 1.0 for obj in objects)
