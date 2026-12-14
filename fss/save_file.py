from dataclasses import dataclass

from .file import File
from .repository import FileRepository


@dataclass(frozen=True)
class SaveFileRequest:
    file: File


@dataclass(frozen=True)
class SaveFileResponse:
    file_id: int


class SaveFileRequestHandler:
    def __init__(self, repository: FileRepository) -> None:
        self._repository = repository

    def handle(self, request: SaveFileRequest) -> SaveFileResponse:
        file_id = self._repository.save(request.file)
        return SaveFileResponse(file_id=file_id)
