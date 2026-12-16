from dataclasses import dataclass
from typing import BinaryIO as FileStream


@dataclass(frozen=True)
class File:
    name: str
    stream: FileStream
