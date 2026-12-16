from .report_repository import AssignmentReport, ReportRepository, Submission


class GetReportRequestHandler:
    def __init__(self, repository: ReportRepository):
        self._repository = repository

    def handle(self, assignment_id: int) -> AssignmentReport:
        return self._repository.get(assignment_id)

    def history(self, assignment_id: int) -> list[Submission]:
        return self._repository.history(assignment_id)
