import json
import os
import platform
import re
from collections.abc import Iterator
from pathlib import Path

import allure
import pytest
from playwright.sync_api import Browser, Page, sync_playwright
from playwright.sync_api import Error as PlaywrightError

from api.client import GitHubClient
from config import Settings


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--headed", action="store_true", help="Show the test browser")
    parser.addoption("--channel", default=None, help="Installed Chrome/Edge: chrome or msedge")


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings()


@pytest.fixture(scope="session")
def api(settings: Settings) -> Iterator[GitHubClient]:
    with GitHubClient(settings) as client:
        yield client


@pytest.fixture
def temp_issue(api: GitHubClient) -> Iterator[dict[str, object]]:
    """Create an isolated issue for a single test and always close it in teardown."""
    title = "Pytest temporary issue"
    response = api.create_issue(title=title, body="Created by pytest fixture")
    assert response.status_code == 201, f"Fixture setup failed: {response.status_code}"
    data: dict[str, object] = response.json()
    issue_number = int(str(data["number"]))
    try:
        yield data
    finally:
        api.update_issue(issue_number, state="closed")


@pytest.fixture(scope="session")
def browser(request: pytest.FixtureRequest) -> Iterator[Browser]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=not request.config.getoption("--headed"),
            channel=request.config.getoption("--channel"),
        )
        yield browser
        browser.close()


@pytest.fixture(scope="session")
def ui_state() -> dict[str, str]:
    return {}


@pytest.fixture
def page(browser: Browser, request: pytest.FixtureRequest) -> Iterator[Page]:
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, locale="en-US")
    context.set_default_timeout(15_000)
    context.set_default_navigation_timeout(35_000)
    page = context.new_page()

    allure.attach(
        json.dumps(
            {
                "os": platform.platform(),
                "browser": browser.version,
                "viewport": "1440x1000",
                "locale": "en-US",
            }
        ),
        "Environment",
        allure.attachment_type.JSON,
    )
    yield page

    name = re.sub(r"[^a-zA-Z0-9_-]", "_", request.node.name)
    destination = (
        Path(os.getenv("DIPLOMA_ARTIFACTS_DIR", "artifacts")) / "screenshots" / f"{name}.png"
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not page.is_closed():
        try:
            image = page.screenshot(path=str(destination), full_page=False, timeout=5000)
            allure.attach(image, "UI at end of test", allure.attachment_type.PNG)
            allure.attach(page.url, "Final URL", allure.attachment_type.TEXT)
        except PlaywrightError as error:
            allure.attach(str(error), "Screenshot unavailable", allure.attachment_type.TEXT)
        finally:
            try:
                context.close()
            except PlaywrightError as error:
                allure.attach(
                    str(error), "Context cleanup unavailable", allure.attachment_type.TEXT
                )
