from .build_reports import AssignmentReport, Submission
from .get_report import GetReportRequestHandler
from .submit_work import SubmitWorkRequest, SubmitWorkRequestHandler, SubmitWorkResponse


class GatewayService:
    def __init__(self, submit_handler: SubmitWorkRequestHandler, report_handler: GetReportRequestHandler):
        self._submit_handler = submit_handler
        self._report_handler = report_handler

    def submit(self, request: SubmitWorkRequest) -> SubmitWorkResponse:
        return self._submit_handler.handle(request)

    def get_report(self, assignment_id: int) -> AssignmentReport:
        return self._report_handler.handle(assignment_id)

    def history(self, assignment_id: int) -> list[Submission]:
        return self._report_handler.history(assignment_id)
