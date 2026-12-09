import re

import allure
from playwright.sync_api import expect

from pages.base import BasePage


class SearchPage(BasePage):
    @allure.step("Выполнить поиск репозитория по запросу {query}")
    def search(self, query: str) -> None:
        trigger = self.page.get_by_role("button", name=re.compile(r"Search or jump to", re.I)).first
        self.ready(trigger)
        trigger.click()
        search_input = (
            self.page.get_by_role("combobox", name=re.compile(r"Search or jump to", re.I))
            .or_(self.page.locator('input[name="query-builder-test"], input#query-builder-test'))
            .first
        )
        self.ready(search_input)
        search_input.fill(query)
        expect(search_input).to_have_value(query)
        search_input.press("Enter")
        self.page.wait_for_url(re.compile(r"/search\?"))
        self.check_access()

    @allure.step("Проверить наличие репозитория {full_name} в выдаче")
    def assert_repository_found(self, full_name: str) -> None:
        repo_link = self.page.locator(f'a[href="/{full_name}"]').filter(visible=True).first
        self.ready(repo_link)
        expect(repo_link).to_contain_text(full_name)

    @allure.step("Перейти в найденный репозиторий {full_name}")
    def open_repository(self, full_name: str) -> None:
        repo_link = self.page.locator(f'a[href="/{full_name}"]').filter(visible=True).first
        self.ready(repo_link)
        repo_link.click()
        self.page.wait_for_url(re.compile(rf"/{re.escape(full_name)}/?$"))
        self.check_access()

    @allure.step("Отфильтровать выдачу по языку {language}")
    def filter_by_language(self, language: str) -> None:
        lang_link = (
            self.page.locator('a[href*="language"], a[href*="l="]')
            .filter(has_text=re.compile(rf"^\s*{re.escape(language)}\b"))
            .filter(visible=True)
            .first
        )
        self.ready(lang_link)
        lang_link.click()
        self.page.wait_for_url(
            re.compile(
                rf"(l={re.escape(language)}|language(%3A|:){re.escape(language)})",
                re.I,
            )
        )
        self.check_access()
        results = self.page.locator('[data-testid="results-list"] a').filter(visible=True).first
        self.ready(results)
