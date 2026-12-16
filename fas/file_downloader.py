from http import HTTPStatus
from typing import Protocol

import httpx

from .file import DownloadedFile


class FileDownloader(Protocol):
    def download(self, file_id: int) -> DownloadedFile: ...


class RemoteFileNotFoundError(FileNotFoundError):
    pass


class FileDownloadError(ConnectionError):
    pass


class FSSClient(FileDownloader):
    def __init__(self, base_url: str):
        self._base_url = base_url.rstrip("/")

    def download(self, file_id: int) -> DownloadedFile:
        try:
            response = httpx.get(f"{self._base_url}/files/{file_id}", timeout=5.0)
            if response.status_code == HTTPStatus.NOT_FOUND:
                raise RemoteFileNotFoundError(file_id)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise FileDownloadError from exc

        return DownloadedFile(content=response.content)
