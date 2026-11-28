# API заметок

Простое FastAPI-приложение с PostgreSQL и Redis.

## Запуск в Docker

Нужны Docker и Docker Compose.

```bash
docker compose up --build
```

После запуска доступны:

- API: https://kt6-fastapi-production.up.railway.app
- Swagger: https://kt6-fastapi-production.up.railway.app/docs
- Проверка подключений: https://kt6-fastapi-production.up.railway.app/health

Остановка контейнеров:

```bash
docker compose down
```

Данные PostgreSQL сохраняются в volume `postgres_data`.

## Настройки

Настройки контейнеров находятся в `.env.docker`. Приложение обращается к базе по имени сервиса `db`, а к Redis по имени `redis`.

## Методы API

- `GET /` — сообщение приложения
- `GET /health` — проверка PostgreSQL и Redis
- `GET /notes` — список заметок
- `POST /notes` — добавление заметки

Пример добавления:

```bash
curl -X POST http://localhost:8000/notes \
  -H "Content-Type: application/json" \
  -d '{"text": "Первая заметка"}'
```

## Тесты

```bash
docker compose up --build -d
docker compose exec app pytest -v
```

После проверки:

```bash
docker compose down
```

## GitHub Actions

Workflow `.github/workflows/tests.yml` запускает `pytest` при каждом push в ветку `main`. Во время тестов GitHub Actions поднимает PostgreSQL и Redis.

## Деплой на VPS

1. Установить Docker и Docker Compose на сервер.
2. Скопировать проект на сервер.
3. Выполнить `docker compose up --build -d`.
4. Открыть порт `8000` в настройках сервера.

Публичный адрес: `указать после деплоя`
Документация: `http://адрес-сервера:8000/docs`
