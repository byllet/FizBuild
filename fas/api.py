from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path
from pydantic import AwareDatetime, BaseModel, NonNegativeInt

from .analyze_file import AnalyzeFileRequest, AnalyzeFileResponse
from .file_downloader import FileDownloadError, RemoteFileNotFoundError
from .report_repository import AssignmentReport, Submission
from .service import AnalysisService


class AnalyzeFileBody(BaseModel):
    assignment_id: NonNegativeInt
    student_id: NonNegativeInt
    file_id: NonNegativeInt
    submitted_at: AwareDatetime


def create_router(service: AnalysisService) -> APIRouter:
    router = APIRouter()

    @router.post("/reports")
    def analyze_file(body: AnalyzeFileBody) -> AnalyzeFileResponse:
        request = AnalyzeFileRequest(body.assignment_id, body.student_id, body.file_id, body.submitted_at)
        try:
            return service.analyze_file(request)
        except RemoteFileNotFoundError as exc:
            raise HTTPException(HTTPStatus.NOT_FOUND, "file not found") from exc
        except FileDownloadError as exc:
            raise HTTPException(HTTPStatus.BAD_GATEWAY, "file service unavailable") from exc
        except Exception as exc:
            raise HTTPException(HTTPStatus.INTERNAL_SERVER_ERROR, "analysis failed") from exc

    @router.get("/assignments/{assignment_id}/reports")
    def get_report(assignment_id: Annotated[int, Path(ge=0)]) -> AssignmentReport:
        try:
            return service.get_report(assignment_id)
        except Exception as exc:
            raise HTTPException(HTTPStatus.INTERNAL_SERVER_ERROR, "read failed") from exc

    @router.get("/assignments/{assignment_id}/submissions")
    def get_submissions(assignment_id: Annotated[int, Path(ge=0)]) -> list[Submission]:
        try:
            return service.history(assignment_id)
        except Exception as exc:
            raise HTTPException(HTTPStatus.INTERNAL_SERVER_ERROR, "read failed") from exc

    return router
