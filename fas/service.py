from .analyze_file import AnalyzeFileRequest, AnalyzeFileRequestHandler, AnalyzeFileResponse
from .get_report import GetReportRequestHandler
from .report_repository import AssignmentReport, Submission


class AnalysisService:
    def __init__(self, analyze_handler: AnalyzeFileRequestHandler, report_handler: GetReportRequestHandler):
        self._analyze_handler = analyze_handler
        self._report_handler = report_handler

    def analyze_file(self, request: AnalyzeFileRequest) -> AnalyzeFileResponse:
        return self._analyze_handler.handle(request)

    def get_report(self, assignment_id: int) -> AssignmentReport:
        return self._report_handler.handle(assignment_id)

    def history(self, assignment_id: int) -> list[Submission]:
        return self._report_handler.history(assignment_id)
