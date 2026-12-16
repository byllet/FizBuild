from dataclasses import dataclass
from typing import BinaryIO as FileStream


class InvalidFilenameError(ValueError):
    pass


@dataclass(frozen=True)
class File:
    name: str
    stream: FileStream
