"""Minimal Descript API client.

Auth (verified 2026-06-12): the bearer token is the colon-joined pair
    Authorization: Bearer <DX_BEARER>:<DX_SECRET>
Base URL: https://descriptapi.com/v1

All media operations (import, agent edits, publish) are async and return a
job_id you poll via GET /jobs/{job_id}.
"""

from __future__ import annotations

import os
import time
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()


class DescriptClient:
    def __init__(
        self,
        bearer: str | None = None,
        secret: str | None = None,
        base_url: str | None = None,
    ) -> None:
        bearer = bearer or os.environ["DX_BEARER"]
        secret = secret or os.environ["DX_SECRET"]
        self.base_url = (base_url or os.getenv("DX_BASE_URL", "https://descriptapi.com/v1")).rstrip("/")
        self._session = requests.Session()
        self._session.headers["Authorization"] = f"Bearer {bearer}:{secret}"

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        resp = self._session.request(method, f"{self.base_url}{path}", timeout=60, **kwargs)
        resp.raise_for_status()
        return resp.json() if resp.content else None

    # --- reads ---
    def list_projects(self) -> Any:
        return self._request("GET", "/projects")

    def get_project(self, project_id: str) -> Any:
        return self._request("GET", f"/projects/{project_id}")

    def get_job(self, job_id: str) -> Any:
        return self._request("GET", f"/jobs/{job_id}")

    # --- writes (async jobs) ---
    def import_media(self, payload: dict) -> Any:
        return self._request("POST", "/jobs/import/project_media", json=payload)

    def agent(self, payload: dict) -> Any:
        """Prompt Underlord to create/edit a project via natural language."""
        return self._request("POST", "/jobs/agent", json=payload)

    def publish(self, payload: dict) -> Any:
        return self._request("POST", "/jobs/publish", json=payload)

    # --- helpers ---
    def wait_for_job(self, job_id: str, poll_s: float = 3.0, timeout_s: float = 600.0) -> Any:
        deadline = time.monotonic() + timeout_s
        while True:
            job = self.get_job(job_id)
            status = (job or {}).get("status")
            if status in {"complete", "completed", "succeeded", "failed", "error", "cancelled"}:
                return job
            if time.monotonic() > deadline:
                raise TimeoutError(f"job {job_id} not done after {timeout_s}s (last status={status})")
            time.sleep(poll_s)


if __name__ == "__main__":
    client = DescriptClient()
    print(client.list_projects())
