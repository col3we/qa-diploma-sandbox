"""GitHub REST API client using requests.Session without hardcoded secrets."""

import json
from types import TracebackType
from typing import Any, Self

import allure
import pytest
import requests

from config import Settings


class GitHubClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            }
        )
        self.blocked_reason: str | None = None

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.session.close()

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, str] | None = None,
        json_body: dict[str, Any] | None = None,
        authorized: bool = True,
        token_override: str | None = None,
    ) -> requests.Response:
        if self.blocked_reason:
            pytest.skip(self.blocked_reason)
        if authorized and token_override is None and not self.settings.token:
            pytest.skip("BLOCKED: GITHUB_TOKEN is missing; authorized request was not sent")
        if not path.startswith("/") or "://" in path:
            raise ValueError("API path must start with '/' and omit scheme/host")

        headers: dict[str, str] = {}
        active_token = token_override if token_override is not None else self.settings.token
        if authorized and active_token:
            headers["Authorization"] = f"Bearer {active_token}"

        with allure.step(f"{method.upper()} {path}"):
            allure.attach(
                json.dumps(
                    {
                        "method": method.upper(),
                        "path": path,
                        "params": params,
                        "body": json_body,
                        "authorized": authorized,
                    },
                    ensure_ascii=False,
                ),
                "Request (without credentials)",
                allure.attachment_type.JSON,
            )
            try:
                response = self.session.request(
                    method=method.upper(),
                    url=f"{self.settings.api_url}{path}",
                    params=params,
                    json=json_body,
                    headers=headers,
                    timeout=(10, 30),
                    allow_redirects=False,
                )
            except (requests.ConnectionError, requests.Timeout) as error:
                self.blocked_reason = (
                    f"BLOCKED: API network connection unavailable ({type(error).__name__})."
                )
                allure.attach(
                    self.blocked_reason, "Network restriction", allure.attachment_type.TEXT
                )
                pytest.skip(self.blocked_reason)

            safe_body = (
                response.text.replace(self.settings.token, "[REDACTED]")
                if self.settings.token
                else response.text
            )
            allure.attach(
                json.dumps(
                    {
                        "status": response.status_code,
                        "elapsed_ms": round(response.elapsed.total_seconds() * 1000, 1),
                        "body": safe_body[:100_000],
                    },
                    ensure_ascii=False,
                ),
                "Response",
                allure.attachment_type.JSON,
            )
            if response.status_code in {403, 429} and token_override is None:
                self.blocked_reason = (
                    f"BLOCKED: API returned HTTP {response.status_code}; rate/access restriction."
                )
                pytest.skip(self.blocked_reason)
            return response

    def create_issue(self, title: str, body: str = "") -> requests.Response:
        path = f"/repos/{self.settings.owner}/{self.settings.repo}/issues"
        return self.request("POST", path, json_body={"title": title, "body": body})

    def get_issue(self, issue_number: int) -> requests.Response:
        path = f"/repos/{self.settings.owner}/{self.settings.repo}/issues/{issue_number}"
        return self.request("GET", path)

    def update_issue(
        self, issue_number: int, *, title: str | None = None, state: str | None = None
    ) -> requests.Response:
        payload: dict[str, str] = {}
        if title is not None:
            payload["title"] = title
        if state is not None:
            payload["state"] = state
        path = f"/repos/{self.settings.owner}/{self.settings.repo}/issues/{issue_number}"
        return self.request("PATCH", path, json_body=payload)
