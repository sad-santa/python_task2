import time

from app.config import get_settings
from app.database import SessionLocal, init_db
from app.services.task_processor import get_next_pending_task, process_task

settings = get_settings()


def run_worker() -> None:
    init_db()
    print("Worker started. Press Ctrl+C to stop.")

    while True:
        with SessionLocal() as db:
            task = get_next_pending_task(db)
            if task is None:
                time.sleep(settings.worker_sleep_seconds)
                continue

            print(f"Processing task #{task.id}: {task.original_filename}")
            process_task(db, task)
            print(f"Task #{task.id} finished with status={task.status}")


if __name__ == "__main__":
    run_worker()
