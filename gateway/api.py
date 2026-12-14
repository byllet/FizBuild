from dataclasses import dataclass
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Path, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .build_reports import AssignmentReport, Submission
from .file import File
from .service import GatewayService
from .submit_work import SubmitWorkRequest, SubmitWorkResponse
from .upstream import UpstreamError


@dataclass(frozen=True)
class ErrorResponse:
    detail: str


async def upstream_error_response(_: Request, exc: UpstreamError) -> JSONResponse:
    return JSONResponse({"detail": str(exc)}, status_code=exc.status_code)


async def validation_error_response(_: Request, exc: RequestValidationError) -> JSONResponse:
    error = exc.errors()[0]
    field = error["loc"][-1]
    match error["type"]:
        case "missing":
            detail = f"{field} required"
        case "greater_than_equal":
            detail = f"{field} must be >= {error['ctx']['ge']}"
        case _:
            detail = f"invalid {field}"

    return JSONResponse({"detail": detail}, status_code=HTTPStatus.UNPROCESSABLE_ENTITY)


def create_router(service: GatewayService) -> APIRouter:
    router = APIRouter(responses={code: {"model": ErrorResponse} for code in (422, 502, 503)})

    @router.post("/submissions", status_code=HTTPStatus.CREATED)
    def submit(assignment_id: Annotated[int, Form(ge=0)],
               student_id: Annotated[int, Form(ge=0)], file: UploadFile) -> SubmitWorkResponse:
        if not file.filename:
            raise HTTPException(HTTPStatus.BAD_REQUEST, "invalid filename")

        uploaded_file = File(name=file.filename, stream=file.file)
        request = SubmitWorkRequest(assignment_id, student_id, uploaded_file)
        return service.submit(request)

    @router.get("/assignments/{assignment_id}/reports")
    def get_report(assignment_id: Annotated[int, Path(ge=0)]) -> AssignmentReport:
        return service.get_report(assignment_id)

    @router.get("/assignments/{assignment_id}/submissions")
    def get_submissions(assignment_id: Annotated[int, Path(ge=0)]) -> list[Submission]:
        return service.history(assignment_id)

    return router
