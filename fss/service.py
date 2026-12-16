from pathlib import Path

from .file import File
from .get_file import GetFileRequest, GetFileRequestHandler
from .save_file import SaveFileRequest, SaveFileRequestHandler


class FileService:
    def __init__(self, save_file_handler: SaveFileRequestHandler, get_file_handler: GetFileRequestHandler):
        self._save_file_handler = save_file_handler
        self._get_file_handler = get_file_handler

    def upload_file(self, file: File) -> int:
        result = self._save_file_handler.handle(SaveFileRequest(file=file))
        return result.file_id

    def get_file(self, file_id: int) -> Path:
        result = self._get_file_handler.handle(GetFileRequest(file_id=file_id))
        return result.path
