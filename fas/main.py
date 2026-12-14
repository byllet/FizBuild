from pathlib import Path

import uvicorn
from fastapi import FastAPI

from config import settings

from .analyze_file import AnalyzeFileRequestHandler
from .api import create_router
from .build_analyzer import SimpleBuildAnalyzer
from .file_downloader import FSSClient
from .get_report import GetReportRequestHandler
from .report_repository import LocalReportRepository
from .service import AnalysisService

repository = LocalReportRepository(Path("reports"))
downloader = FSSClient(settings.fss.url)
analyzer = SimpleBuildAnalyzer()
analyze_handler = AnalyzeFileRequestHandler(downloader, repository, analyzer)
report_handler = GetReportRequestHandler(repository)
service = AnalysisService(analyze_handler, report_handler)

app = FastAPI(title="ФизBuild File Analysis Service")
app.include_router(create_router(service))

if __name__ == "__main__":
    uvicorn.run(app, host=settings.fas.host, port=settings.fas.port)
