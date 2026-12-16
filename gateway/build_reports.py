from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

import httpx
from pydantic import TypeAdapter

from .upstream import send_json


@dataclass(frozen=True)
class BuildRequest:
    assignment_id: int
    student_id: int
    file_id: int
    submitted_at: datetime


@dataclass(frozen=True)
class BuildResult:
    success: bool


@dataclass(frozen=True)
class StudentReport:
    student_id: int
    success: bool


type AssignmentReport = list[StudentReport]


@dataclass(frozen=True)
class Submission:
    student_id: int
    file_id: int
    submitted_at: datetime
    success: bool


class BuildReports(Protocol):
    def analyze(self, request: BuildRequest) -> BuildResult: ...

    def get_report(self, assignment_id: int) -> AssignmentReport: ...

    def history(self, assignment_id: int) -> list[Submission]: ...


build_request_type = TypeAdapter(BuildRequest)
build_result_type = TypeAdapter(BuildResult)
assignment_report_type = TypeAdapter(AssignmentReport)
history_type = TypeAdapter(list[Submission])


class FASClient(BuildReports):
    def __init__(self, base_url: str):
        self._base_url = base_url.rstrip("/")

    def analyze(self, request: BuildRequest) -> BuildResult:
        body = build_request_type.dump_python(request, mode="json")
        http_request = httpx.Request("POST", f"{self._base_url}/reports", json=body)
        return send_json("fas", http_request, build_result_type)

    def get_report(self, assignment_id: int) -> AssignmentReport:
        request = httpx.Request("GET", f"{self._base_url}/assignments/{assignment_id}/reports")
        return send_json("fas", request, assignment_report_type)

    def history(self, assignment_id: int) -> list[Submission]:
        request = httpx.Request("GET", f"{self._base_url}/assignments/{assignment_id}/submissions")
        return send_json("fas", request, history_type)
