# Проверка сервиса «Листок»

- tests.txt — pytest для SQLite с измерением покрытия.
- pg-tests.txt — тот же набор на PostgreSQL 16.2.
- coverage.txt — покрытие Python-модулей notes и logs при запуске с SQLite.
- sql-results.txt — результат выполнения sql/practice.sql клиентом psql.
- http.txt — ответы реального HTTP-сервера на запросы коллекции, отправленные scripts/smoke.py.
- bench.txt — медианы пяти запусков на 50 000 событиях и 100 сервисах. Машинозависимый результат.

## Публичное демо и сборка

14 декабря 2026 года Postman CLI 1.99.0 отправил на Render 12 запросов. Выполнены все 13 проверок, включая проверку количества заметок после фильтрации. [Протокол Postman](postman-render.txt) содержит адреса запросов и статусы HTTP. Ключ блокнота создаётся заново при каждом прогоне. Последние запросы удаляют тестовую запись и категорию.

```bash
postman collection run postman/notes.postman_collection.json --env-var "baseUrl=https://listok-notes-api-mb8g.onrender.com" --timeout-request 30000
```

Команду запускают из корня проекта. Для локального сервера на порту 5000 параметр `--env-var` можно опустить.

[GitHub Actions](https://github.com/SamSamsa1/listok/actions/runs/49302444248) проверил обе базы, собрал образ Docker и выполнил 12 запросов к контейнеру с помощью scripts/smoke.py.
