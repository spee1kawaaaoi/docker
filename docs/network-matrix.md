# Матрица сетевого доступа

| Источник | Назначение | Протокол/порт | Результат |
|---|---|---:|---|
| Хост | Nginx | TCP 8080 → 80 | Разрешено |
| Nginx | Backend API | HTTP/TCP 8000 | Разрешено |
| Backend API | PostgreSQL | TCP 5432 | Разрешено |
| Nginx | PostgreSQL | TCP 5432 | Запрещено: нет общей сети |
| Frontend-only контейнер | PostgreSQL | TCP 5432 | Запрещено: нет общей сети |

## Участники сетей

- `practice_frontend_net`: только Nginx.
- `practice_backend_net`: Nginx и Backend API.
- `practice_database_net`: Backend API и PostgreSQL; сеть `internal: true`.

Публикуется только порт Nginx `8080:80`. Порты Backend API и PostgreSQL на хост не публикуются.
