from typing import Any

import allure
import pytest
import requests

from api.client import GitHubClient
from config import Settings

pytestmark = [pytest.mark.api, pytest.mark.all, allure.feature("GitHub REST API")]


def json_response(response: requests.Response, expected_status: int) -> dict[str, Any]:
    with allure.step(f"Проверить HTTP {expected_status} и JSON"):
        assert (
            response.status_code == expected_status
        ), f"Expected {expected_status}, got {response.status_code}: {response.text}"
        assert "application/json" in response.headers.get("Content-Type", "").lower()
        data = response.json()
        assert isinstance(data, dict)
        return data


@allure.title("API-01. Поиск репозиториев по ключевому слову")
@allure.story("Поиск репозиториев")
def test_search_repositories(api: GitHubClient) -> None:
    response = api.request(
        "GET",
        "/search/repositories",
        params={"q": "playwright", "per_page": "5"},
    )
    data = json_response(response, 200)
    with allure.step("Проверить массив items и ограничение выдачи"):
        items = data["items"]
        assert isinstance(items, list)
        assert 0 < len(items) <= 5
        assert all("id" in repo and "full_name" in repo for repo in items)


@allure.title("API-02. Создание задачи (Issue) и сохранение её номера")
@allure.story("Работа с задачами (Issues)")
def test_create_issue(api: GitHubClient) -> None:
    title = "API test issue from pytest"
    response = api.create_issue(title=title, body="Created by automated pytest API test")
    data = json_response(response, 201)
    issue_number = data["number"]
    try:
        with allure.step("Проверить поля созданной задачи"):
            assert isinstance(issue_number, int) and issue_number > 0
            assert isinstance(data["id"], int)
            assert data["title"] == title
            assert data["state"] == "open"
    finally:
        if isinstance(issue_number, int):
            api.update_issue(issue_number, state="closed")


@allure.title("API-03. Получение созданной задачи по номеру")
@allure.story("Работа с задачами (Issues)")
def test_get_issue_by_number(api: GitHubClient, temp_issue: dict[str, object]) -> None:
    issue_number = int(str(temp_issue["number"]))
    data = json_response(api.get_issue(issue_number), 200)
    with allure.step("Проверить совпадение номера и заголовка"):
        assert data["number"] == issue_number
        assert data["title"] == temp_issue["title"]


@allure.title("API-04. Обновление названия и закрытие задачи")
@allure.story("Работа с задачами (Issues)")
def test_update_and_close_issue(api: GitHubClient, temp_issue: dict[str, object]) -> None:
    issue_number = int(str(temp_issue["number"]))
    updated_title = "API test issue from pytest (updated)"
    response = api.update_issue(issue_number, title=updated_title, state="closed")
    data = json_response(response, 200)
    with allure.step("Проверить обновление заголовка и статус closed"):
        assert data["number"] == issue_number
        assert data["title"] == updated_title
        assert data["state"] == "closed"


@allure.title("API-05. Негативный: создание задачи с невалидным токеном")
@allure.story("Негативные проверки")
def test_create_issue_invalid_token(api: GitHubClient, settings: Settings) -> None:
    response = api.request(
        "POST",
        f"/repos/{settings.owner}/{settings.repo}/issues",
        json_body={"title": "Unauthorized issue test"},
        token_override="invalid_token_test",
    )
    data = json_response(response, 401)
    with allure.step("Проверить ошибку авторизации и отсутствие созданной задачи"):
        assert "Bad credentials" in str(data.get("message", ""))
        assert "number" not in data


@allure.title("API-06. Негативный: создание задачи без обязательного поля title")
@allure.story("Негативные проверки")
def test_create_issue_missing_title(api: GitHubClient, settings: Settings) -> None:
    response = api.request(
        "POST",
        f"/repos/{settings.owner}/{settings.repo}/issues",
        json_body={"body": "Issue without required title"},
    )
    data = json_response(response, 422)
    with allure.step("Проверить ошибку валидации и отсутствие созданной задачи"):
        assert data.get("message")
        assert "number" not in data
