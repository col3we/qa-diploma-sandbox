import re

import allure
from playwright.sync_api import expect

from pages.base import BasePage


class IssuesPage(BasePage):
    @allure.step("Отфильтровать задачи по статусу {state}")
    def filter_by_state(self, state: str) -> None:
        state_list = self.page.get_by_role("list", name="Filter issues by state")
        if state_list.count():
            control = (
                state_list.get_by_role("link", name=re.compile(rf"^{re.escape(state)}\b", re.I))
                .filter(visible=True)
                .first
            )
        else:
            control = (
                self.page.locator("a, button")
                .filter(has_text=re.compile(rf"^\s*(\d+\s+)?{re.escape(state)}\b", re.I))
                .filter(visible=True)
                .first
            )
        self.ready(control)
        control.click()

        search_box = self.page.get_by_role("combobox", name="Search issues")
        if search_box.count():
            expect(search_box).to_have_value(re.compile(rf"state:{state.lower()}", re.I))
        else:
            self.page.wait_for_url(re.compile(rf"(is|state)(%3A|:){state.lower()}", re.I))
        self.check_access()

    @allure.step("Открыть задачу из списка в {owner}/{repo}")
    def open_first_issue(self, owner: str, repo: str) -> str:
        path_part = f"/{owner}/{repo}/issues/"
        issue_links = self.page.locator(
            f'a[href*="{path_part}"]:not([href$="/views"]):not([href*="/new"])'
        ).filter(visible=True)
        self.ready(issue_links.first)

        hrefs: list[str] = issue_links.evaluate_all(
            "elements => elements.map(el => el.getAttribute('href')).filter(Boolean)"
        )
        pattern = re.compile(rf"^(?:https://github\.com)?/{re.escape(owner)}/{re.escape(repo)}/issues/\d+$")
        target_href = next((href for href in hrefs if pattern.fullmatch(href)), None)
        assert target_href is not None, f"No numeric issue link found among: {hrefs[:5]}"

        self.page.locator(f'a[href="{target_href}"]').filter(visible=True).first.click()
        expected_path = target_href if target_href.startswith("/") else target_href.replace("https://github.com", "", 1)
        self.page.wait_for_url(re.compile(re.escape(expected_path)))
        self.check_access()
        return expected_path

    @allure.step("Проверить основные элементы карточки задачи")
    def assert_issue_details(self) -> None:
        heading = self.page.get_by_role("heading", level=1).filter(visible=True).first
        self.ready(heading)
        assert len(heading.inner_text().strip()) > 0, "Issue title must not be empty"

        status = (
            self.page.locator("span, div, p")
            .filter(has_text=re.compile(r"^\s*(Open|Closed|Done)\s*$", re.I))
            .filter(visible=True)
            .first
        )
        if status.count():
            expect(status).to_be_visible()
        else:
            expect(
                self.page.get_by_text(re.compile(r"\b(open|closed|done|completed)\b", re.I)).first
            ).to_be_visible()