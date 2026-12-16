from dataclasses import dataclass
from pathlib import Path

from .repository import FileRepository


@dataclass(frozen=True)
class GetFileRequest:
    file_id: int


@dataclass(frozen=True)
class GetFileResponse:
    path: Path


class GetFileRequestHandler:
    def __init__(self, repository: FileRepository) -> None:
        self._repository = repository

    def handle(self, request: GetFileRequest) -> GetFileResponse:
        path = self._repository.get_path(request.file_id)
        return GetFileResponse(path=path)
