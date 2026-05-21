from pathlib import Path

from fastapi.testclient import TestClient


def test_health(client: TestClient):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_upload_image_creates_pending_task(client: TestClient, temp_image: Path):
    with temp_image.open("rb") as f:
        response = client.post("/tasks/upload", files={"file": ("test.jpg", f, "image/jpeg")})

    assert response.status_code == 202
    payload = response.json()
    assert payload["task_id"] == 1
    assert payload["status"] == "pending"

    task_response = client.get("/tasks/1")
    assert task_response.status_code == 200
    task = task_response.json()
    assert task["id"] == 1
    assert task["original_filename"] == "test.jpg"
    assert task["status"] == "pending"
    assert task["file_size"] > 0


def test_upload_rejects_non_image(client: TestClient, tmp_path: Path):
    bad_file = tmp_path / "bad.txt"
    bad_file.write_text("not an image", encoding="utf-8")

    with bad_file.open("rb") as f:
        response = client.post("/tasks/upload", files={"file": ("bad.txt", f, "text/plain")})

    assert response.status_code == 400


def test_get_unknown_task_returns_404(client: TestClient):
    response = client.get("/tasks/999")

    assert response.status_code == 404
