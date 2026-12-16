from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from typing import Protocol

from pydantic import TypeAdapter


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


history_type = TypeAdapter(list[Submission])


class ReportRepository(Protocol):
    def get(self, assignment_id: int) -> AssignmentReport: ...

    def history(self, assignment_id: int) -> list[Submission]: ...

    def record(self, assignment_id: int, submission: Submission) -> None: ...


class LocalReportRepository(ReportRepository):
    def __init__(self, reports: Path):
        self._reports = reports
        self._lock = Lock()

    def get(self, assignment_id: int) -> AssignmentReport:
        results: dict[int, bool] = {}
        for attempt in self._read(assignment_id):
            student = attempt.student_id
            results[student] = results.get(student, False) or attempt.success
        return [StudentReport(student, success) for student, success in results.items()]

    def history(self, assignment_id: int) -> list[Submission]:
        return sorted(self._read(assignment_id), key=lambda attempt: attempt.submitted_at)

    def _read(self, assignment_id: int) -> list[Submission]:
        path = self._reports / str(assignment_id) / "report.json"
        try:
            return history_type.validate_json(path.read_bytes(), strict=True)
        except FileNotFoundError:
            return []

    def record(self, assignment_id: int, submission: Submission) -> None:
        directory = self._reports / str(assignment_id)
        with self._lock:
            entries = self._read(assignment_id)
            entries.append(submission)
            directory.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=directory) as temporary_dir:
                path = Path(temporary_dir) / "report.json"
                path.write_bytes(history_type.dump_json(entries, indent=2))
                path.replace(directory / "report.json")
