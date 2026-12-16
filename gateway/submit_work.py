from dataclasses import dataclass, field
from datetime import UTC, datetime

from .build_reports import BuildReports, BuildRequest
from .file import File
from .file_storage import FileStorage


@dataclass(frozen=True)
class SubmitWorkRequest:
    assignment_id: int
    student_id: int
    file: File
    submitted_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True)
class SubmitWorkResponse:
    file_id: int
    success: bool


class SubmitWorkRequestHandler:
    def __init__(self, storage: FileStorage, reports: BuildReports):
        self._storage = storage
        self._reports = reports

    def handle(self, request: SubmitWorkRequest) -> SubmitWorkResponse:
        stored = self._storage.upload(request.file)
        build = BuildRequest(request.assignment_id, request.student_id, stored.file_id, request.submitted_at)
        result = self._reports.analyze(build)
        return SubmitWorkResponse(file_id=stored.file_id, success=result.success)
