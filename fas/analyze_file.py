from dataclasses import dataclass
from datetime import datetime

from .build_analyzer import BuildAnalyzer
from .file_downloader import FileDownloader
from .report_repository import ReportRepository, Submission


@dataclass(frozen=True)
class AnalyzeFileRequest:
    assignment_id: int
    student_id: int
    file_id: int
    submitted_at: datetime


@dataclass(frozen=True)
class AnalyzeFileResponse:
    success: bool


class AnalyzeFileRequestHandler:
    def __init__(self, downloader: FileDownloader, repository: ReportRepository, analyzer: BuildAnalyzer):
        self._downloader = downloader
        self._repository = repository
        self._analyzer = analyzer

    def handle(self, request: AnalyzeFileRequest) -> AnalyzeFileResponse:
        file = self._downloader.download(request.file_id)
        analysis = self._analyzer.analyze(file)
        submission = Submission(request.student_id, request.file_id, request.submitted_at, analysis.success)
        self._repository.record(request.assignment_id, submission)
        return AnalyzeFileResponse(success=analysis.success)
