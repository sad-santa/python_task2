# Architecture

## Общий поток данных

```text
client
  ↓ POST /tasks/upload
FastAPI API
  ↓ save file
SQLite task row: pending
  ↓ response: task_id
worker
  ↓ finds pending task
SQLite task row: processing
  ↓ ResNet50 inference
result JSON file
  ↓
SQLite task row: done / failed
client
  ↓ GET /tasks/{task_id}/result
classification result
```

## Почему используется отдельный worker

Классификация изображения — тяжёлая операция. Если выполнять её прямо внутри HTTP endpoint-а, пользователь будет ждать завершения модели. В этом проекте endpoint только сохраняет файл и создаёт задачу в базе данных. Поэтому он быстро возвращает `task_id`.

Worker — отдельный процесс. Он периодически смотрит в базу данных, ищет задачи со статусом `pending`, переводит их в `processing`, запускает модель и сохраняет результат.

## Роль SQLite

SQLite используется как:

1. история запросов;
2. простая очередь задач;
3. хранилище статусов;
4. место хранения метаданных результата.

Сами файлы не кладутся в БД. В БД сохраняются только пути к ним.

## Почему ResNet50

ResNet50 — готовая предобученная модель из torchvision. Она классифицирует изображение целиком и возвращает классы ImageNet с вероятностями.

Это не detector с bounding boxes. Поэтому результат называется `objects` в смысле учебного задания, но технически это список top-k классов изображения.
