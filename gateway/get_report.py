from .build_reports import AssignmentReport, BuildReports, Submission


class GetReportRequestHandler:
    def __init__(self, reports: BuildReports):
        self._reports = reports

    def handle(self, assignment_id: int) -> AssignmentReport:
        return self._reports.get_report(assignment_id)

    def history(self, assignment_id: int) -> list[Submission]:
        return self._reports.history(assignment_id)
