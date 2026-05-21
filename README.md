# Image Classifier Service

Учебный сервис по заданию №2: пользователь загружает изображение, сервис сразу возвращает `task_id`, а классификация выполняется отдельно worker-процессом.

## Что реализовано

- FastAPI API.
- SQLite для хранения задач, статусов и результатов.
- Отдельный worker вместо FastAPI `BackgroundTasks`.
- Реальная модель `ResNet50` из `torchvision`, без заглушки.
- CUDA PyTorch через `uv` и PyTorch CUDA 12.8 index.
- Docker Compose с двумя сервисами: `api` и `worker`.
- Тесты без monkeypatch-заглушек модели: integration-тесты запускают реальную модель.
- Хранение оригиналов отдельно от результатов:
  - `data/uploads/`
  - `data/results/`

## Быстрый запуск через Docker

Требуется установленный NVIDIA-драйвер и рабочий Docker с GPU-доступом.

Проверка GPU на хосте:

```powershell
nvidia-smi
```

Сборка и запуск:

```powershell
docker compose up --build
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

Остановка:

```powershell
docker compose down
```

## Запуск тестов через Docker

```powershell
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit
```

Первый запуск может быть долгим, потому что torchvision скачивает веса ResNet50.

## Локальный запуск через uv

Установка зависимостей:

```powershell
uv sync
```

Проверка CUDA:

```powershell
uv run python -c "import torch; print(torch.__version__); print(torch.version.cuda); print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

Терминал 1:

```powershell
uv run uvicorn app.main:app --reload
```

Терминал 2:

```powershell
uv run python -m app.worker
```

Тесты:

```powershell
uv run pytest
```

## API

### GET /health

Проверка, что API живой.

### POST /tasks/upload

Загрузка изображения.

Пример:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/tasks/upload" -F "file=@C:\path\to\image.jpg"
```

Ответ:

```json
{
  "task_id": 1,
  "status": "pending"
}
```

### GET /tasks/{task_id}

Получение статуса задачи.

### GET /tasks/{task_id}/result

Получение результата классификации, когда задача перешла в `done`.

### GET /tasks

Список всех задач.

## Настройки через .env

Можно создать файл `.env`:

```env
CLASSIFIER_DEVICE=auto
CLASSIFIER_TOP_K=5
MAX_UPLOAD_SIZE_MB=10
DATABASE_URL=sqlite:///./data/app.sqlite3
WORKER_SLEEP_SECONDS=1
```

`CLASSIFIER_DEVICE`:

- `auto` — использовать CUDA, если доступна, иначе CPU.
- `cuda` — требовать GPU. Если CUDA недоступна, проект упадёт с ошибкой.
- `cpu` — принудительно использовать CPU.
