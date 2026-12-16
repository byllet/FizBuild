from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock

from fas.analyze_file import AnalyzeFileRequest, AnalyzeFileRequestHandler, AnalyzeFileResponse
from fas.build_analyzer import BuildAnalysisResult, BuildAnalyzer, SimpleBuildAnalyzer
from fas.file import DownloadedFile
from fas.file_downloader import FileDownloader, RemoteFileNotFoundError
from fas.report_repository import LocalReportRepository, ReportRepository, StudentReport, Submission

TEST_FILES = Path(__file__).resolve().parents[1] / "test_files"
SUBMITTED_AT = datetime(2026, 12, 14, 11, tzinfo=UTC)


class BuildAnalyzerTests(TestCase):
    def test_checks_plain_files_and_zip_archives(self):
        cases = {
            "empty.txt": False,
            "nonempty": True,
            "empty.zip": False,
            "one-empty.zip": False,
            "two-empty.zip": False,
            "mixed.zip": True,
            "two-nonempty.zip": True,
        }
        analyzer = SimpleBuildAnalyzer()

        for filename, success in cases.items():
            with self.subTest(filename=filename):
                file = DownloadedFile((TEST_FILES / filename).read_bytes())
                self.assertEqual(analyzer.analyze(file), BuildAnalysisResult(success))

    def test_rejects_a_truncated_zip(self):
        file = DownloadedFile(b"PK\x03\x04truncated")

        self.assertEqual(SimpleBuildAnalyzer().analyze(file), BuildAnalysisResult(False))


class LocalReportRepositoryTests(TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.reports = Path(directory) / "reports"
        self.repository = LocalReportRepository(self.reports)

    def test_keeps_all_attempts_and_reports_any_success_after_restart(self):
        attempts = [
            Submission(7, 1, SUBMITTED_AT, False),
            Submission(7, 2, SUBMITTED_AT, True),
            Submission(7, 3, SUBMITTED_AT, False),
            Submission(8, 4, SUBMITTED_AT, False),
        ]
        for attempt in attempts:
            self.repository.record(21, attempt)

        reopened = LocalReportRepository(self.reports)
        self.assertEqual(reopened.history(21), attempts)
        self.assertCountEqual(reopened.get(21), [StudentReport(7, True), StudentReport(8, False)])

    def test_orders_attempts_by_submission_time(self):
        first = Submission(7, 2, SUBMITTED_AT, False)
        second = Submission(7, 1, SUBMITTED_AT.replace(minute=5), True)
        self.repository.record(21, second)
        self.repository.record(21, first)

        self.assertEqual(self.repository.history(21), [first, second])

    def test_keeps_assignments_separate(self):
        self.repository.record(21, Submission(7, 1, SUBMITTED_AT, True))
        self.repository.record(22, Submission(7, 2, SUBMITTED_AT, False))

        self.assertEqual(self.repository.get(21), [StudentReport(7, True)])
        self.assertEqual(self.repository.get(22), [StudentReport(7, False)])
        self.assertEqual(self.repository.get(23), [])
        self.assertEqual(self.repository.history(23), [])


class AnalyzeFileRequestHandlerTests(TestCase):
    def setUp(self):
        self.downloader = Mock(spec_set=FileDownloader)
        self.repository = Mock(spec_set=ReportRepository)
        self.analyzer = Mock(spec_set=BuildAnalyzer)
        self.handler = AnalyzeFileRequestHandler(self.downloader, self.repository, self.analyzer)

    def test_analyzes_download_and_records_the_result(self):
        file = DownloadedFile(b"sample")
        self.downloader.download.return_value = file
        self.analyzer.analyze.return_value = BuildAnalysisResult(True)

        response = self.handler.handle(AnalyzeFileRequest(21, 7, 42, SUBMITTED_AT))

        self.assertEqual(response, AnalyzeFileResponse(True))
        self.downloader.download.assert_called_once_with(42)
        self.analyzer.analyze.assert_called_once_with(file)
        self.repository.record.assert_called_once_with(21, Submission(7, 42, SUBMITTED_AT, True))

    def test_does_not_record_an_analysis_if_download_fails(self):
        self.downloader.download.side_effect = RemoteFileNotFoundError(42)

        with self.assertRaises(RemoteFileNotFoundError):
            self.handler.handle(AnalyzeFileRequest(21, 7, 42, SUBMITTED_AT))

        self.analyzer.analyze.assert_not_called()
        self.repository.record.assert_not_called()
