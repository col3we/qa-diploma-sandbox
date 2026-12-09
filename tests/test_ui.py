import allure
import pytest
from playwright.sync_api import Page

from config import Settings
from pages.base import checked_ui
from pages.issues import IssuesPage
from pages.repository import RepositoryPage
from pages.search import SearchPage

pytestmark = [pytest.mark.ui, pytest.mark.all, allure.feature("GitHub Web UI")]


@allure.title("UI-01. Поиск репозитория по точному имени и переход в карточку")
@allure.story("Поиск репозиториев")
def test_search_exact_repository(
    page: Page, settings: Settings, ui_state: dict[str, str]
) -> None:
    with checked_ui(page, settings, ui_state):
        search = SearchPage(page, settings.ui_url)
        search.open("/")
        search.search("microsoft/playwright")
        search.assert_repository_found("microsoft/playwright")
        search.open_repository("microsoft/playwright")
        RepositoryPage(page, settings.ui_url).assert_details("microsoft", "playwright")


@allure.title("UI-02. Фильтрация результатов поиска по языку программирования")
@allure.story("Поиск репозиториев")
def test_search_filter_by_language(
    page: Page, settings: Settings, ui_state: dict[str, str]
) -> None:
    with checked_ui(page, settings, ui_state):
        search = SearchPage(page, settings.ui_url)
        search.open("/search?q=playwright&type=repositories")
        search.filter_by_language("Python")


@allure.title("UI-03. Просмотр карточки репозитория и содержимого README.md")
@allure.story("Навигация по репозиторию")
def test_repository_details_and_readme(
    page: Page, settings: Settings, ui_state: dict[str, str]
) -> None:
    with checked_ui(page, settings, ui_state):
        repo = RepositoryPage(page, settings.ui_url)
        repo.open("/pytest-dev/pytest")
        repo.assert_details("pytest-dev", "pytest")


@allure.title("UI-04. Переключение вкладок репозитория и просмотр файла в дереве")
@allure.story("Навигация по репозиторию")
def test_repository_tabs_and_file(
    page: Page, settings: Settings, ui_state: dict[str, str]
) -> None:
    with checked_ui(page, settings, ui_state):
        repo = RepositoryPage(page, settings.ui_url)
        repo.open(f"/{settings.owner}/{settings.repo}")
        repo.open_file("README.md")
        repo.open_tab("issues-tab", "Issues", f"/{settings.owner}/{settings.repo}/issues")
        repo.open_tab(
            "pull-requests-tab", "Pull requests", f"/{settings.owner}/{settings.repo}/pulls"
        )


@pytest.mark.parametrize("state", ["Closed", "Open"], ids=["closed-filter", "open-filter"])
@allure.title("UI-05. Фильтрация списка задач (Issues) по статусу {state}")
@allure.story("Работа с задачами (Issues)")
def test_issues_status_filter(
    page: Page, settings: Settings, ui_state: dict[str, str], state: str
) -> None:
    with checked_ui(page, settings, ui_state):
        issues = IssuesPage(page, settings.ui_url)
        start_query = "?q=is%3Aissue+state%3Aclosed" if state == "Open" else ""
        issues.open(f"/{settings.owner}/{settings.repo}/issues{start_query}")
        issues.filter_by_state(state)


@allure.title("UI-06. Просмотр детальной карточки задачи (Issue)")
@allure.story("Работа с задачами (Issues)")
def test_issue_detail_view(
    page: Page, settings: Settings, ui_state: dict[str, str]
) -> None:
    with checked_ui(page, settings, ui_state):
        issues = IssuesPage(page, settings.ui_url)
        issues.open(f"/{settings.owner}/{settings.repo}/issues")
        issues.filter_by_state("Closed")
        issues.open_first_issue(settings.owner, settings.repo)
        issues.assert_issue_details()
