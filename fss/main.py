from pathlib import Path

import uvicorn
from fastapi import FastAPI

from config import settings

from .api import create_router
from .get_file import GetFileRequestHandler
from .repository import LocalFileRepository
from .save_file import SaveFileRequestHandler
from .service import FileService

repository = LocalFileRepository(Path("uploads"))
file_service = FileService(SaveFileRequestHandler(repository), GetFileRequestHandler(repository))

app = FastAPI(title="ФизBuild File Storing Service")
app.include_router(create_router(file_service))

if __name__ == "__main__":
    uvicorn.run(app, host=settings.fss.host, port=settings.fss.port)
