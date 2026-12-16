from http import HTTPStatus
from io import BytesIO
from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import Mock, patch

import httpx
from pydantic import TypeAdapter

from gateway.build_reports import BuildReports, BuildRequest, BuildResult, StudentReport
from gateway.file import File
from gateway.file_storage import FileStorage, StoredFile
from gateway.get_report import GetReportRequestHandler
from gateway.main import app
from gateway.submit_work import SubmitWorkRequest, SubmitWorkRequestHandler, SubmitWorkResponse
from gateway.upstream import UpstreamError, send_json


class GatewayApiTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        transport = httpx.ASGITransport(app=app)
        self.client = await self.enterAsyncContext(httpx.AsyncClient(transport=transport, base_url="http://test"))

    async def test_missing_file_returns_a_short_error(self):
        response = await self.client.post("/submissions", files={
            "assignment_id": (None, "2"),
            "student_id": (None, "7"),
        })

        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json(), {"detail": "file required"})

    async def test_passes_an_invalid_filename_error_from_fss_to_the_client(self):
        fss_response = httpx.Response(400, json={"detail": "invalid filename"})
        with patch.object(httpx.Client, "send", return_value=fss_response) as send:
            response = await self.client.post("/submissions", files={
                "assignment_id": (None, "2"),
                "student_id": (None, "7"),
                "file": (".", b"sample"),
            })

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "invalid filename"})
        send.assert_called_once()

    async def test_returns_all_attempts_for_the_assignment(self):
        attempts = [
            {"student_id": 7, "file_id": 4, "submitted_at": "2026-12-14T11:00:00Z", "success": True},
            {"student_id": 7, "file_id": 5, "submitted_at": "2026-12-14T11:05:00Z", "success": False},
        ]
        with patch.object(httpx.Client, "send", return_value=httpx.Response(200, json=attempts)) as send:
            response = await self.client.get("/assignments/21/submissions")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(send.call_args.args[0].url.path, "/assignments/21/submissions")
        self.assertEqual(response.json(), attempts)

    async def test_negative_assignment_id_returns_the_required_minimum(self):
        response = await self.client.get("/assignments/-3/reports")

        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json(), {"detail": "assignment_id must be >= 0"})


class SubmitWorkRequestHandlerTests(TestCase):
    def setUp(self):
        self.storage = Mock(spec_set=FileStorage)
        self.reports = Mock(spec_set=BuildReports)
        self.handler = SubmitWorkRequestHandler(self.storage, self.reports)
        self.file = File("sample.txt", BytesIO(b"sample"))

    def test_sends_the_stored_file_id_and_submission_metadata_to_fas(self):
        self.storage.upload.return_value = StoredFile(42)
        self.reports.analyze.return_value = BuildResult(False)

        request = SubmitWorkRequest(21, 7, self.file)
        response = self.handler.handle(request)

        self.storage.upload.assert_called_once_with(self.file)
        self.reports.analyze.assert_called_once_with(BuildRequest(21, 7, 42, request.submitted_at))
        self.assertEqual(response, SubmitWorkResponse(file_id=42, success=False))

    def test_does_not_analyze_when_upload_fails(self):
        self.storage.upload.side_effect = UpstreamError(HTTPStatus.SERVICE_UNAVAILABLE, "fss unavailable")

        with self.assertRaises(UpstreamError):
            self.handler.handle(SubmitWorkRequest(21, 7, self.file))

        self.reports.analyze.assert_not_called()


class GetReportRequestHandlerTests(TestCase):
    def test_gets_the_report_for_the_requested_assignment(self):
        reports = Mock(spec_set=BuildReports)
        reports.get_report.return_value = [StudentReport(7, True)]

        response = GetReportRequestHandler(reports).handle(21)

        reports.get_report.assert_called_once_with(21)
        self.assertEqual(response, [StudentReport(7, True)])


class UpstreamTests(TestCase):
    def setUp(self):
        self.request = httpx.Request("POST", "http://fss/files/upload")
        self.response_type = TypeAdapter(StoredFile)

    def test_parses_a_successful_response(self):
        response = httpx.Response(201, json={"file_id": 42})
        with patch.object(httpx.Client, "send", return_value=response):
            result = send_json("fss", self.request, self.response_type)

        self.assertEqual(result, StoredFile(42))

    def test_maps_upstream_timeout_to_service_unavailable(self):
        with patch.object(httpx.Client, "send", side_effect=httpx.ConnectTimeout("timeout")):
            with self.assertRaises(UpstreamError) as error:
                send_json("fss", self.request, self.response_type)

        self.assertEqual(error.exception.status_code, HTTPStatus.SERVICE_UNAVAILABLE)
        self.assertEqual(str(error.exception), "fss unavailable")

    def test_maps_an_invalid_response_to_bad_gateway(self):
        response = httpx.Response(201, json={"file_id": "invalid"})
        with patch.object(httpx.Client, "send", return_value=response):
            with self.assertRaises(UpstreamError) as error:
                send_json("fss", self.request, self.response_type)

        self.assertEqual(error.exception.status_code, HTTPStatus.BAD_GATEWAY)
        self.assertEqual(str(error.exception), "invalid fss response")
