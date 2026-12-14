from dataclasses import dataclass
from typing import Protocol

import httpx
from pydantic import TypeAdapter

from .file import File
from .upstream import send_json


@dataclass(frozen=True)
class StoredFile:
    file_id: int


class FileStorage(Protocol):
    def upload(self, file: File) -> StoredFile: ...


stored_file_type = TypeAdapter(StoredFile)


class FSSClient(FileStorage):
    def __init__(self, base_url: str):
        self._upload_url = f"{base_url.rstrip('/')}/files/upload"

    def upload(self, file: File) -> StoredFile:
        request = httpx.Request("POST", self._upload_url, files={"file": (file.name, file.stream)})
        return send_json("fss", request, stored_file_type, bad_request_detail="invalid filename")
