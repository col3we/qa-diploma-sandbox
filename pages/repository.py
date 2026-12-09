import re

import allure
from playwright.sync_api import expect

from pages.base import BasePage


class RepositoryPage(BasePage):
    @allure.step("Проверить заголовок, счётчики и README репозитория {owner}/{repo}")
    def assert_details(self, owner: str, repo: str) -> None:
        repo_link = self.page.locator(f'a[href="/{owner}/{repo}"]').filter(visible=True).first
        self.ready(repo_link)
        expect(repo_link).to_have_text(repo)

        stars = (
            self.page.locator(f'a[href="/{owner}/{repo}/stargazers"]')
            .or_(self.page.get_by_role("link", name=re.compile(r"^Star\s*\(")))
            .or_(self.page.get_by_role("heading", name="Stars", exact=True))
            .filter(visible=True)
            .first
        )
        forks = self.page.locator(f'a[href="/{owner}/{repo}/forks"]').filter(visible=True).first
        expect(stars).to_be_visible()
        expect(forks).to_be_visible()

        readme = self.page.locator("article.markdown-body").filter(visible=True).first
        expect(readme).to_be_visible()
        assert len(readme.inner_text().strip()) > 20, "README content must not be empty"

    @allure.step("Открыть файл {filename} из дерева файлов")
    def open_file(self, filename: str) -> None:
        file_link = (
            self.page.locator(f'table a[href$="/{filename}"]').filter(visible=True).first
        )
        self.ready(file_link)
        file_link.click()
        self.page.wait_for_url(re.compile(rf"/blob/.*/{re.escape(filename)}$"))
        self.check_access()
        content = (
            self.page.locator("article.markdown-body, textarea, pre").filter(visible=True).first
        )
        expect(content).to_be_visible()

    @allure.step("Переключиться на вкладку {tab_name}")
    def open_tab(self, tab_id: str, tab_name: str, expected_path: str) -> None:
        tab = self.page.locator(f"#{tab_id}").filter(visible=True).first
        if not tab.count():
            tab = (
                self.page.locator('nav[aria-label="Repository"]')
                .get_by_role("link", name=re.compile(rf"^{re.escape(tab_name)}"))
                .filter(visible=True)
                .first
            )
        self.ready(tab)
        tab.click()
        self.page.wait_for_url(re.compile(re.escape(expected_path)))
        self.check_access()
