# Контрольная работа №5 — серверное приложение (FastAPI)

## Автор

- **ФИО:** Гришутина Ангелина Валерьевна  
- **Группа:** ЭФБО-17-24  
- **Направление:** Фуллстек-разработка  
- **Вуз:** РТУ МИРЭА  

## Запуск приложения (локально)

Из корня репозитория:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

После запуска: API `http://127.0.0.1:8000`, Swagger `http://127.0.0.1:8000/docs`.

Для `/tasks`, `/users`, `/admin` передавайте заголовки `X-User-Id` и при необходимости `X-User-Role` (`user` или `admin`).

По формулировке задания те же шаги без явной активации venv: `python -m venv .venv`, затем `pip install -r requirements.txt` и `uvicorn app.main:app --reload` — выполняйте `pip`/`uvicorn` из интерпретатора этого venv (например после `source .venv/bin/activate` на macOS/Linux).

## Запуск тестов

Из корня репозитория, с установленными зависимостями (активированный `.venv` или свой интерпретатор):

```bash
pytest
```

При необходимости явно: `python -m pytest` из того же окружения, где установлен `requirements.txt`.

## Docker

```bash
docker compose up --build
```

Проверка:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
curl http://localhost:8000/health
```

Ожидаемый ответ для пустого списка задач: `[]`.  
Маршрут `/health` в контейнере возвращает `"env": "docker"` (переменная `APP_ENV` задаётся в `docker-compose.yml`).
