# Листок

Учебное приложение для заметок на Python 3.13, Flask и SQLAlchemy. Работает с SQLite и PostgreSQL. Второй мини-проект в этой же папке сравнивает два способа подсчёта ошибок в журнале.

[Открыть блокнот](https://listok-notes-api-mb8g.onrender.com/) · [Проверить API](https://listok-notes-api-mb8g.onrender.com/health) · [Результаты GitHub Actions](https://github.com/SamSamsa1/listok/actions/workflows/tests.yml)

## Демо за минуту

Откройте [демонстрационную версию](https://listok-notes-api-mb8g.onrender.com/). Первый запрос после простоя может занять около минуты. Сервер работает на бесплатном тарифе Render. Срок действия демонстрационной базы PostgreSQL заканчивается 13 января 2027 года. Используйте учебные данные, которые можно потерять.

1. В пустом блокноте нажмите «Загрузить примеры». Появятся четыре заметки.
2. Выберите категорию «Практика». Поиск по слову «ПЛАН» найдёт «План защиты».
3. Откройте запись, измените текст, снимите закрепление и сохраните. Обновите страницу для проверки.
4. Создайте и удалите пробную заметку. Категорию с записями удалить нельзя.
5. [Проверка соединения с базой](https://listok-notes-api-mb8g.onrender.com/health) возвращает `{"status":"ok"}`.

### Запуск из репозитория

```bash
git clone https://github.com/SamSamsa1/listok.git
cd listok
```

Для Windows x64 с Python 3.13 запустите **start.cmd**. Скрипт создаёт окружение .venv и устанавливает пакеты. В комплекте для автономного запуска оставьте папки **practice** и **wheels** рядом и запустите **practice/start.cmd**. После появления сообщения Running on откройте [локальную страницу](http://127.0.0.1:5000/). Остановить процесс можно сочетанием Ctrl+C. Сохранённые записи останутся в notes.db.

Для Linux и macOS используйте [инструкцию по установке](#установка-вручную).

## Устройство проекта

| Путь | Содержимое |
| --- | --- |
| wsgi.py | Точка входа локального сервера и Gunicorn |
| notes/__init__.py | Фабрика Flask, сессия БД, CORS и обработка ошибок |
| notes/models.py | Модели SQLAlchemy и подключение к БД |
| notes/routes.py | Валидация, маршруты и запросы к БД |
| notes/static/ | HTML, CSS и JavaScript интерфейса |
| logs/ | Скрипт подсчёта ошибок и входной файл |
| sql/practice.sql | Учебная транзакция PostgreSQL |
| postman/ | Коллекция из 12 запросов с проверками |
| scripts/smoke.py | Прогон запросов из коллекции по HTTP |
| tests/ | Тесты pytest и фикстуры |
| .github/workflows/tests.yml | Проверки SQLite, PostgreSQL и Docker для GitHub Actions |
| deploy/, Dockerfile, compose.yaml, render.yaml | Конфигурация для VPS, Docker и Render |
| results/ | Вывод локальных проверок и замеров |

## Установка вручную

Понадобятся Python 3.13, pip и Git. Удобно открыть корень проекта в VS Code командой `code .` и выбрать интерпретатор .venv. Для ручных запросов можно установить [Postman](https://www.postman.com/downloads/), а для просмотра базы [DBeaver Community](https://dbeaver.io/download/).

Windows PowerShell, из папки с README. Активацию можно пропустить и вызывать .venv\Scripts\python.exe напрямую.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pip freeze | Set-Content -Encoding utf8 local-freeze.txt
python wsgi.py
```

Для автономной установки на Windows x64 с CPython 3.13 вместо установки из сети используйте `python -m pip install --no-index --find-links ../wheels -r requirements-windows.txt`. Файл requirements-windows.txt содержит результат pip freeze на проверенной системе. Папка wheels входит только в комплект для Windows, это оригинальные файлы пакетов PyPI с лицензиями внутри.

Linux или macOS с Python 3.13

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
python wsgi.py
```

## Как устроен API

Клиент обращается по HTTP к ресурсам notes и categories. Для JSON-тела задайте Content-Type application/json. Для всех запросов /api, кроме предварительного OPTIONS, нужен заголовок Authorization со значением Bearer и ключом из 32 строчных шестнадцатеричных символов. Сгенерируйте ключ случайно и используйте один и тот же ключ во всех запросах к своему блокноту. Не передавайте ключ в URL или в репозитории.

Браузер создаёт ключ и хранит его в localStorage. База хранит SHA-256 ключа. Знание ключа даёт полный доступ к блокноту. Очистка данных браузера лишает доступа к его записям. Postman, curl и браузер по умолчанию работают с разными блокнотами. Это учебная схема без регистрации, восстановления доступа и квот. Для публичной демонстрации используйте только вымышленные записи и HTTPS.

| Метод и путь | Назначение | Успех |
| --- | --- | --- |
| GET /health | Проверить SELECT 1 | 200 |
| POST /api/categories | Создать категорию с полем name | 201 |
| GET /api/categories | Получить категории | 200 |
| DELETE /api/categories/ID | Удалить пустую категорию | 204 |
| POST /api/notes | Создать заметку и вернуть её путь в Location | 201 |
| GET /api/notes | Получить страницу заметок | 200 |
| GET /api/notes/ID | Получить запись | 200 |
| PATCH /api/notes/ID | Изменить переданные поля | 200 |
| DELETE /api/notes/ID | Удалить запись | 204 |

Заголовок title обязателен при создании, до 120 символов. Поле body вмещает до 10 000 символов. pinned принимает true или false. category_id принимает целое число либо null для снятия категории. Максимум для name составляет 60 символов. Уникальность имени проверяется в пределах одного блокнота без учёта регистра.

Параметры списка можно сочетать. q ищет по заголовку и тексту, category_id фильтрует по категории, pinned принимает true или false. page начинается с 1, per_page по умолчанию равен 10, максимум 50. Сначала идут закреплённые заметки, затем более свежие, при совпадении времени используется id по убыванию. Ответ содержит items, total, page, pages и per_page.

Ошибки возвращают JSON с полями status и error. Код 400 означает ошибку данных, 401 указывает на отсутствие подходящего ключа, 404 соответствует отсутствующей или недоступной записи, 405 означает неверный метод, 409 возникает при конфликте категорий, 413 при превышении 64 КиБ, 415 при неверном типе тела.

Интерфейс и API обычно работают на одном адресе. Для отдельного клиента укажите точное значение CORS_ORIGIN, например http://localhost:5173, без завершающего слеша. Браузер проверит ответ OPTIONS и заголовки Access-Control-Allow-Origin, Allow-Methods и Allow-Headers. Сервер проверяет ключ независимо от CORS.

## Рабочий пример curl

Выполните в Bash или Git Bash с активной .venv во втором окне. Идентификаторы берутся из ответов сервера.

```bash
BASE=http://127.0.0.1:5000
KEY=$(python -c 'import secrets; print(secrets.token_hex(16))')
AUTH="Authorization: Bearer $KEY"
JSON='Content-Type: application/json'
get_id() { python -c 'import sys,json; print(json.load(sys.stdin)["id"])'; }
curl -fsS "$BASE/health"
CAT=$(curl -fsS -H "$AUTH" -H "$JSON" -d '{"name":"Study"}' "$BASE/api/categories" | get_id)
ID=$(curl -fsS -H "$AUTH" -H "$JSON" -d "{\"title\":\"Flask\",\"category_id\":$CAT}" "$BASE/api/notes" | get_id)
curl -fsS -H "$AUTH" "$BASE/api/notes/$ID"
curl -fsS -X PATCH -H "$AUTH" -H "$JSON" -d '{"pinned":true}' "$BASE/api/notes/$ID"
curl -fsS -H "$AUTH" "$BASE/api/notes?q=flask&category_id=$CAT&page=1&per_page=5"
curl -i -X DELETE -H "$AUTH" "$BASE/api/notes/$ID"
curl -i -X DELETE -H "$AUTH" "$BASE/api/categories/$CAT"
```

В Postman импортируйте [коллекцию](postman/notes.postman_collection.json), укажите baseUrl без завершающего слеша и запустите Run collection сверху вниз. Первый запрос генерирует ключ, следующие запоминают categoryId и noteId. Финальный запрос удаляет тестовую категорию. Для аналогичной проверки без приложения Postman запустите `python scripts/smoke.py http://127.0.0.1:5000` при работающем сервере.

## Тестирование

```bash
python -m pytest -q
python -m coverage run --source=notes,logs -m pytest -q
python -m coverage report -m
```

По умолчанию тесты создают отдельные файлы SQLite. Для проверки PostgreSQL задайте TEST_DATABASE_URL для отдельной учебной БД и повторите pytest. Не используйте рабочую базу. В переменной DATABASE_URL задаётся адрес самой программы. Если переменная отсутствует, приложение использует локальный файл notes.db. Таблицы создаются при запуске. Для изменения существующей схемы понадобятся миграции.

В локальном прогоне 30 тестов прошли на каждой СУБД. Покрытие исполняемых строк модулей notes и logs на SQLite составило 93 %. Также проверены все 12 HTTP-запросов скриптом smoke.py. [GitHub Actions](https://github.com/SamSamsa1/listok/actions/workflows/tests.yml) повторяет тесты в Linux, проверяет порог покрытия 85 %, собирает Docker-образ и отправляет 12 запросов контейнеру после ответа /health.

## Обработчик логов

```bash
python -m logs.analyze logs/example.txt
python -m logs.analyze logs/example.txt --compare
python -m logs.analyze --benchmark
```

Строка включает дату и время ISO, уровень, сервис и сообщение. Пример даёт 2 ошибки web и 1 ошибку db. Одна строка пропущена. Режим --compare сверяет оба словаря. Обычный режим читает файл построчно. Для N событий и K сервисов вложенный цикл делает N × K сравнений принадлежности, а Counter за один проход выполняет в среднем O(N) операций и хранит O(K) счётчиков. В замере на 50 000 событиях и 100 сервисах медианы пяти запусков составили 100,751 и 6,404 мс. Чтение файла и разбор строк в замер не входят.

## Docker и PostgreSQL

Установите Docker с Compose v2. В корне новой копии проекта один раз создайте .env с паролем из случайных шестнадцатеричных символов. Команда не перезаписывает существующий файл.

```bash
python -c "import secrets; open('.env','x').write('DB_PASSWORD='+secrets.token_hex(24))"
docker build -t listok .
docker compose up --build -d
docker compose ps
curl http://127.0.0.1:8000/health
python scripts/smoke.py http://127.0.0.1:8000
docker compose down
```

В Compose PostgreSQL работает в контейнере db, данные сохраняются в именованном томе. Gunicorn обслуживает веб-приложение на порту 8000. Для запуска только образа с временной SQLite используйте `docker run --rm -p 127.0.0.1:8000:8000 listok` после остановки Compose.

### Подключение из DBeaver

При запущенном Compose выберите New Database Connection, затем PostgreSQL. Host 127.0.0.1, Port 5433, Database notes, Username student, Password берётся из .env. Нажмите Test Connection и Finish. Откройте схему public, затем SQL Editor и [учебный запрос](sql/practice.sql). Выполните весь файл как сценарий в отдельном соединении. В строке JOIN должны быть «Защита», true и «Практика». ROLLBACK отменит изменения. При подключении к обычному PostgreSQL замените порт и реквизиты на свои.

## Git и GitHub

[Репозиторий проекта](https://github.com/SamSamsa1/listok) содержит код, тесты, команды для запуска и конфигурацию деплоя. Обновить клон можно командой `git pull --ff-only origin main`. В отдельном архиве для Windows сохранена исходная история локальной разработки с веткой feature/notes. Для просмотра выполните `git clone listok.bundle listok-local`, затем `git -C listok-local log --graph --oneline --all`. При публикации на GitHub изменения сгруппированы по этапам, поэтому хеши коммитов отличаются.

В учебной работе команда `git init -b main` создала репозиторий. Для ветки использовались `git switch -c feature/notes`, `git branch` для просмотра, затем `git switch main` и `git merge --no-ff feature/notes`. Просмотреть результат можно через `git log --graph --oneline --all`. Операции push, clone и pull проверены на локальном удалённом репозитории.

## Развёртывание на Render

1. Для собственного экземпляра создайте копию репозитория на GitHub. Проверьте, что Dockerfile и render.yaml находятся в корне ветки main.
2. В [панели Render](https://dashboard.render.com/) создайте Blueprint из этого репозитория. [Конфигурация](render.yaml) задаёт Docker-сервис и PostgreSQL в одном регионе. Перед подтверждением проверьте доступность бесплатного тарифа для обоих ресурсов, ограничения и срок действия базы. Платные ресурсы для практики не требуются.
3. Render передаст внутреннюю строку подключения через DATABASE_URL. Gunicorn берёт порт из PORT. Не помещайте пароли в исходный код.
4. После успешной сборки откройте HTTPS-адрес веб-сервиса и путь /health. Для проверки передайте фактический адрес в `python scripts/smoke.py https://ВАШ-АДРЕС`. Проверить текущую демонстрацию можно командой `python scripts/smoke.py https://listok-notes-api-mb8g.onrender.com`. При ошибке сборки проверьте журналы, переменные и состояние базы.

Документация [Flask на Render](https://render.com/docs/deploy-flask), [Blueprint](https://render.com/docs/blueprint-spec), [ограничения бесплатного тарифа](https://render.com/docs/free).

### Учебный вариант на Linux VPS

Установите Python, screen и nginx. В клоне активируйте окружение и поставьте requirements.txt. Укажите строку подключения к своей PostgreSQL через защищённые переменные окружения сервера. Для пробного запуска можно оставить SQLite.

```bash
screen -S listok
gunicorn --bind 127.0.0.1:8000 --workers 1 --threads 4 wsgi:app
```

Нажмите Ctrl+A, затем D для отсоединения. Вернуться можно через `screen -r listok`. Для системы с каталогом /etc/nginx/conf.d скопируйте [конфигурацию](deploy/nginx.conf) под свободным именем, проверьте `sudo nginx -t`, затем выполните `sudo systemctl reload nginx`. Проверьте `curl http://127.0.0.1:8080/health`. Пример слушает только loopback. Для доступа извне потребуются домен, TLS и отдельный серверный блок HTTPS. Для постоянного процесса настройте автозапуск через systemd.
