from dataclasses import dataclass
from io import BytesIO
from typing import Protocol
from zipfile import BadZipFile, ZipFile, is_zipfile

from .file import DownloadedFile

ZIP_LOCAL_HEADER = b"PK\x03\x04"


@dataclass(frozen=True)
class BuildAnalysisResult:
    success: bool


class BuildAnalyzer(Protocol):
    def analyze(self, file: DownloadedFile) -> BuildAnalysisResult: ...


class SimpleBuildAnalyzer(BuildAnalyzer):
    def analyze(self, file: DownloadedFile) -> BuildAnalysisResult:
        content = BytesIO(file.content)
        if not (file.content.startswith(ZIP_LOCAL_HEADER) or is_zipfile(content)):
            return BuildAnalysisResult(success=bool(file.content))

        try:
            with ZipFile(content) as archive:
                success = any(not entry.is_dir() and entry.file_size > 0 for entry in archive.infolist())
        except BadZipFile:
            success = False

        return BuildAnalysisResult(success=success)
