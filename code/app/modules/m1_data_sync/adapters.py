"""Source adapters. Replace HttpSource with real HRMS and applicant-database adapters."""
from typing import Protocol

import httpx

from app import config


class SourceError(Exception):
    pass


class Source(Protocol):
    name: str
    def fetch(self) -> list[dict]: ...


class HttpSource:
    def __init__(self, name: str, path: str):
        self.name, self.path = name, path

    def fetch(self):
        try:
            response = httpx.get(config.SOURCES_URL + self.path, timeout=10)
            response.raise_for_status()
            rows = response.json()
        except (httpx.HTTPError, ValueError) as error:
            raise SourceError(f"{self.name} unavailable: {error}") from error
        if not isinstance(rows, list):
            raise SourceError(f"{self.name} returned an unexpected format")
        return rows


def default_sources():
    return HttpSource("hrms", "/hrms/employees"), HttpSource("applicants", "/applicants/candidates")
