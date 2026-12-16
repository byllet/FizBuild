from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import patch

import httpx
from fastapi import FastAPI

from fss.api import create_router
from fss.file import File
from fss.get_file import GetFileRequestHandler
from fss.repository import LocalFileRepository
from fss.save_file import SaveFileRequestHandler
from fss.service import FileService


class LocalFileRepositoryTests(TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.uploads = Path(directory) / "uploads"
        self.repository = LocalFileRepository(self.uploads)

    def test_saves_original_name_and_content(self):
        file = File(name="Мой отчёт.txt", stream=BytesIO(b"sample"))

        file_id = self.repository.save(file)

        self.assertEqual(file_id, 0)
        path = self.repository.get_path(file_id)
        self.assertEqual(path, self.uploads / "0" / file.name)
        self.assertEqual(path.read_bytes(), b"sample")

    def test_continues_numbering_after_restart(self):
        self.repository.save(File("first.txt", BytesIO(b"first")))
        (self.uploads / "4").mkdir()

        reopened = LocalFileRepository(self.uploads)
        file_id = reopened.save(File("second.txt", BytesIO(b"second")))

        self.assertEqual(file_id, 5)
        self.assertEqual(reopened.get_path(0).read_bytes(), b"first")

    def test_concurrent_uploads_preserve_file_contents(self):
        contents = [str(i).encode() for i in range(24)]
        files = [File("work.txt", BytesIO(data)) for data in contents]
        with ThreadPoolExecutor(max_workers=8) as pool:
            ids = list(pool.map(self.repository.save, files))

        self.assertCountEqual(ids, range(len(files)))
        for file_id, data in zip(ids, contents):
            self.assertEqual(self.repository.get_path(file_id).read_bytes(), data)

    def test_rejects_names_that_are_paths(self):
        for name in ("", "..", "../outside.txt", "nested/file.txt", "/outside.txt"):
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, "invalid filename"):
                    self.repository.save(File(name, BytesIO(b"sample")))

        self.assertEqual(list(self.uploads.iterdir()), [])

    def test_missing_file_raises_not_found(self):
        with self.assertRaises(FileNotFoundError):
            self.repository.get_path(42)

    def test_failed_copy_leaves_storage_clean_and_id_available(self):
        file = File(name="sample.txt", stream=BytesIO(b"sample"))
        with patch("fss.repository.copyfileobj", side_effect=OSError("write failed")):
            with self.assertRaises(OSError):
                self.repository.save(file)

        self.assertEqual(list(self.uploads.iterdir()), [])
        self.assertEqual(self.repository.save(file), 0)


class UploadFileTests(IsolatedAsyncioTestCase):
    async def test_rejects_an_invalid_filename_with_bad_request(self):
        directory = self.enterContext(TemporaryDirectory())
        repository = LocalFileRepository(Path(directory))
        service = FileService(SaveFileRequestHandler(repository), GetFileRequestHandler(repository))
        app = FastAPI()
        app.include_router(create_router(service))

        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post("/files/upload", files={"file": (".", b"sample")})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "invalid filename"})
