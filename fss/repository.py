from pathlib import Path
from shutil import copyfileobj
from stat import S_ISREG
from tempfile import TemporaryDirectory
from threading import Lock
from typing import Protocol

from .file import File, InvalidFilenameError


class FileRepository(Protocol):
    def save(self, file: File) -> int:
        """Save the file and return its ID."""
        ...

    def get_path(self, file_id: int) -> Path:
        """Return the file path or raise FileNotFoundError if the file is missing."""
        ...


class LocalFileRepository(FileRepository):
    def __init__(self, uploads: Path):
        self._uploads = uploads
        self._uploads.mkdir(parents=True, exist_ok=True)
        existing_ids = (int(entry.name) for entry in self._uploads.iterdir()
                        if entry.name.isdecimal() and entry.is_dir())
        self._lock = Lock()
        self._next_file_id = max(existing_ids, default=-1) + 1

    def save(self, file: File) -> int:
        if not file.name or file.name == ".." or Path(file.name).name != file.name:
            raise InvalidFilenameError("invalid filename")

        with TemporaryDirectory(dir=self._uploads) as temporary_dir:
            staging = Path(temporary_dir)
            with (staging / file.name).open("wb") as destination:
                copyfileobj(file.stream, destination)
            with self._lock:
                file_id = self._next_file_id
                staging.rename(self._uploads / str(file_id))
                self._next_file_id += 1
        return file_id

    def get_path(self, file_id: int) -> Path:
        directory = self._uploads / str(file_id)
        for path in directory.iterdir():
            if S_ISREG(path.stat().st_mode):
                return path
        raise FileNotFoundError(directory)
