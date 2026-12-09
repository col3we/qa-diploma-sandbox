# Дипломный проект QA: Автоматизация тестирования GitHub (UI + API)

6 UI-автотестов (Playwright, Page Object) и 6 API-автотестов (Requests) для веб-интерфейса и REST API GitHub.
API-тесты выполняются на изолированном тестовом репозитории `col3we/qa-diploma-sandbox` и автоматически закрывают созданные задачи.

## Установка

Python 3.11+. Команды выполняются из корня проекта:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

## Запуск

Рекомендуемый запуск с видимым браузером и сохранением отчёта прогона в `artifacts/run-.../`:

```powershell
.\.venv\Scripts\python.exe tools\run_suite.py --suite all --headed
```

Скрипт скрыто запросит `GITHUB_TOKEN` (ключ остаётся только в памяти процесса и не записывается в файлы).

Прямой запуск через pytest и проверка стиля (Ruff):

```powershell
.\.venv\Scripts\python.exe -m pytest -m "ui" --headed
.\.venv\Scripts\python.exe -m pytest -m "api"
.\.venv\Scripts\python.exe -m ruff check .
```

## Покрытие

| Кейс | Проверка | Реализация |
|---|---|---|
| UI-01 | Поиск `microsoft/playwright` и переход в карточку | `tests/test_ui.py::test_search_exact_repository` |
| UI-02 | Фильтрация выдачи поиска по языку `Python` | `tests/test_ui.py::test_search_filter_by_language` |
| UI-03 | Карточка репозитория `pytest-dev/pytest` и README | `tests/test_ui.py::test_repository_details_and_readme` |
| UI-04 | Файл `README.md` и вкладки `Issues` / `Pull requests` | `tests/test_ui.py::test_repository_tabs_and_file` |
| UI-05 | Фильтрация Issues по статусу `Closed` и `Open` | `tests/test_ui.py::test_issues_status_filter` (2 параметра) |
| UI-06 | Просмотр детальной карточки задачи (Issue) | `tests/test_ui.py::test_issue_detail_view` |
| API-01 | Поиск репозиториев `GET /search/repositories` | `tests/test_api.py::test_search_repositories` |
| API-02 | Создание задачи `POST /issues` (201) и автозакрытие | `tests/test_api.py::test_create_issue` |
| API-03 | Получение задачи `GET /issues/{number}` (200) | `tests/test_api.py::test_get_issue_by_number` |
| API-04 | Обновление и закрытие `PATCH /issues/{number}` (200) | `tests/test_api.py::test_update_and_close_issue` |
| API-05 | Негативный: невалидный токен (401) | `tests/test_api.py::test_create_issue_invalid_token` |
| API-06 | Негативный: пустой / отсутствующий `title` (422) | `tests/test_api.py::test_create_issue_missing_title` |

## Отчёт Allure

```powershell
allure serve artifacts\allure-results
```
