from http import HTTPStatus

from fastapi import APIRouter, HTTPException, UploadFile
from fastapi.responses import FileResponse

from .file import File, InvalidFilenameError
from .service import FileService


def create_router(file_service: FileService) -> APIRouter:
    router = APIRouter(prefix="/files")

    @router.post("/upload", status_code=HTTPStatus.CREATED)
    def upload_file(file: UploadFile) -> dict[str, int]:
        try:
            uploaded_file = File(name=file.filename or "", stream=file.file)
            file_id = file_service.upload_file(uploaded_file)
        except InvalidFilenameError as exc:
            raise HTTPException(HTTPStatus.BAD_REQUEST, str(exc)) from exc
        except Exception as exc:
            raise HTTPException(HTTPStatus.INTERNAL_SERVER_ERROR, "save failed") from exc

        return {"file_id": file_id}

    @router.get("/{file_id}", response_class=FileResponse)
    def get_file(file_id: int) -> FileResponse:
        try:
            path = file_service.get_file(file_id)
        except FileNotFoundError as exc:
            raise HTTPException(HTTPStatus.NOT_FOUND, "file not found") from exc
        except Exception as exc:
            raise HTTPException(HTTPStatus.INTERNAL_SERVER_ERROR, "read failed") from exc

        return FileResponse(path, filename=path.name)

    return router
