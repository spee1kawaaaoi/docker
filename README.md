# Изолированная Docker-инфраструктура

Учебный проект по ТЗ: проектирование, развёртывание и проверка инфраструктуры с тремя сетевыми зонами `FRONTEND`, `BACKEND` и `DATABASE`.

## Архитектура

`Пользователь → Nginx:8080 → FastAPI:8000 → PostgreSQL:5432`

- Nginx подключён к `frontend_net` и `backend_net`.
- Backend API подключён к `backend_net` и `database_net`.
- PostgreSQL подключён только к `database_net`.
- `database_net` объявлена как `internal: true`.
- На хост опубликован только порт Nginx `8080`.
- Данные PostgreSQL хранятся в именованном томе `practice_postgres_data`.

Схема: `docs/architecture.png`. Матрица: `docs/network-matrix.md`.

## Требования

- Windows 11 с WSL 2 и Docker Desktop (или совместимый Linux-хост).
- Docker Engine.
- Docker Compose v2.
- Доступ к интернету для загрузки образов и Python-зависимостей.

## Подготовка

В каталоге проекта создайте локальный `.env` на основе примера:

PowerShell:

```powershell
Copy-Item .env.example .env
```

Откройте `.env` и задайте собственный учебный пароль. Файл `.env` исключён из Git.

## Проверка конфигурации и запуск

```powershell
docker compose config
docker compose up -d --build
docker compose ps
```

Откройте в браузере:

- http://localhost:8080/
- http://localhost:8080/health
- http://localhost:8080/items
- http://localhost:8080/docs

## Проверка API

Чтение:

```powershell
curl.exe http://localhost:8080/items
```

Добавление записи:

```powershell
curl.exe -X POST http://localhost:8080/items `
  -H "Content-Type: application/json" `
  -d '{\"name\":\"Запись для проверки Volume\"}'
```

Повторите GET-запрос и убедитесь, что запись появилась.

## Диагностика

```powershell
docker compose ps
docker compose logs --tail=100
docker network ls
docker network inspect practice_frontend_net
docker network inspect practice_backend_net
docker network inspect practice_database_net
docker compose port nginx 80
```

Проверка API → PostgreSQL:

```powershell
docker compose exec backend python -c "import socket; socket.create_connection(('db',5432),3); print('TCP OK')"
```

Проверка изоляции из frontend-only контейнера (запускайте из PowerShell):

```powershell
docker run --rm --network practice_frontend_net alpine:3.20 sh -c "apk add --no-cache netcat-openbsd >/dev/null && nc -zvw3 db 5432"
```

Ожидается, что имя `db` не разрешится в этой сети либо соединение не установится. Это демонстрационная проверка отсутствия общей сети. Дополнительно зафиксируйте сети через `docker network inspect`.

## Проверка постоянства данных

1. Создайте запись через POST `/items`.
2. Выполните `docker compose down` (не добавляйте `-v`).
3. Запустите `docker compose up -d`.
4. Повторите GET `/items`: ранее созданная запись должна сохраниться.

**Важно:** `docker compose down -v` удалит именованный том и данные.

## Отказ и восстановление

```powershell
docker compose stop backend
curl.exe -i http://localhost:8080/health
docker compose logs --tail=50 nginx
docker compose start backend
curl.exe -i http://localhost:8080/health
```

При остановленном Backend запрос через Nginx должен завершиться ошибкой upstream; после запуска Backend работоспособность должна восстановиться.

## Остановка

```powershell
docker compose down
```

Том данных сохраняется. Для полного удаления учебных данных:

```powershell
docker compose down -v
```

## Безопасность и ограничения

Это учебный стенд, не готовая промышленная система. Пароль по умолчанию предназначен только для локального обучения. Не публикуйте `.env` и не используйте реальные секреты. Docker Bridge Networks обеспечивают сегментацию связности контейнеров, но не заменяют полноценный межсетевой экран и промышленную модель безопасности.

## Материалы практики

- `docs/test-report.md` — заполнить фактическими результатами.
- `docs/network-matrix.md` — матрица сетевой сегментации.
- `docs/architecture.png` — схема архитектуры.
- `screenshots/` — добавить реальные скриншоты после выполнения проверок.
