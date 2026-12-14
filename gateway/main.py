import uvicorn
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from config import settings

from .api import create_router, upstream_error_response, validation_error_response
from .build_reports import FASClient
from .file_storage import FSSClient
from .get_report import GetReportRequestHandler
from .service import GatewayService
from .submit_work import SubmitWorkRequestHandler
from .upstream import UpstreamError

storage = FSSClient(settings.fss.url)
reports = FASClient(settings.fas.url)
service = GatewayService(SubmitWorkRequestHandler(storage, reports), GetReportRequestHandler(reports))

app = FastAPI(title="ФизBuild API Gateway")
app.add_exception_handler(RequestValidationError, validation_error_response)
app.add_exception_handler(UpstreamError, upstream_error_response)
app.include_router(create_router(service))

if __name__ == "__main__":
    uvicorn.run(app, host=settings.gateway.host, port=settings.gateway.port)
