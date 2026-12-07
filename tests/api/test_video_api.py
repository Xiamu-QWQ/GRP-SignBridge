"""Service lifecycle uses explicit test fixtures; actual model evidence is recorded separately."""
import io
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from api.server import create_app
from api.video import MAX_UPLOAD, validate_range
from recognition.unisign_adapter import InferenceCancelled

HEADER = b'\x00\x00\x00\x18ftypmp42' + b'test fixture'


class FixtureEngine:
    example_only = True
    def __init__(self, hold=False):
        self.loaded = 0
        self.vocabulary_status = {"available": False, "labels": [], "revision": None}
        self.hold = hold
        self.entered = threading.Event()

    def warmup(self):
        self.loaded += 1

    def infer(self, clip, progress, cancelled, mode="auto"):
        self.entered.set()
        progress('extracting', 8, 16)
        while self.hold:
            if cancelled():
                raise InferenceCancelled()
            time.sleep(.005)
        return {'text': '' if mode == 'vocabulary' else 'TEST FIXTURE', 'example_only': True,
                'decision': 'unknown' if mode == 'vocabulary' else 'translated',
                'sign_language': 'ASL', 'text_language': 'en', 'model': 'test fixture',
                'device': 'fixture', 'frames': 16, 'selected_frames': 16, 'token_count': 2,
                'quality': {'missing_person_frames': 0, 'multiple_person_frames': 0, 'mean_hand_score': 0},
                'warnings': ['Explicit fixture; not recognition evidence.'],
                'timings': {'pose_seconds': 0, 'generation_seconds': 0}}


def prepare(source, target, start_ms, end_ms, **_):
    target.write_bytes(source.read_bytes())
    return {'frames': 16, 'fps': 16, 'duration_seconds': 1, 'start_ms': start_ms, 'end_ms': end_ms}


def eventually(fn, seconds=3):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        result = fn()
        if result:
            return result
        time.sleep(.01)
    raise AssertionError('Expected state was not reached')


class VideoAPITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.engine = FixtureEngine()
        self.app = create_app(self.engine, Path(self.temp.name), prepare)
        self.client = TestClient(self.app)
        self.client.__enter__()
        self.addCleanup(self.client.__exit__, None, None, None)
        eventually(lambda: self.client.get('/api/v2/status').json()['state'] == 'ready')

    def submit(self, content=HEADER, **fields):
        return self.client.post('/api/v2/translations',
            files={'video': ('private-person-name.mp4', io.BytesIO(content), 'video/mp4')},
            data={'start_ms': 0, 'end_ms': 1000, **fields})

    def terminal(self, identifier):
        def done():
            job = self.client.get('/api/v2/translations/' + identifier).json()
            return job if job['status'] in {'completed', 'failed', 'cancelled'} else None
        return eventually(done)

    def test_reuses_one_model_and_keeps_uploads_ephemeral(self):
        for _ in range(2):
            response = self.submit()
            self.assertEqual(response.status_code, 202)
            identifier = response.json()['id']
            job = self.terminal(identifier)
            self.assertEqual(job['result']['text'], 'TEST FIXTURE')
            self.assertTrue(job['example_only'])
            self.assertNotIn('private-person-name', str(job))
            self.assertNotIn('directory', job)
            eventually(lambda: not (self.app.state.manager.root / identifier).exists())
        self.assertEqual(self.engine.loaded, 1)

    def test_rejects_invalid_range_and_fake_container(self):
        self.assertEqual(self.submit(end_ms=31000).status_code, 422)
        self.assertEqual(self.submit(start_ms=2000).status_code, 422)
        self.assertEqual(self.submit(content=b'not video').status_code, 415)
        self.assertEqual(self.submit(source_type='unknown').status_code, 422)
        self.assertEqual(self.submit(mode='made-up').status_code, 422)
        self.assertEqual(self.submit(end_ms='NaN').status_code, 422)
        self.assertEqual(list(self.app.state.manager.root.glob('[0-9a-f]' * 32)), [])

    def test_optional_vocabulary_never_falls_back_to_a_sentence_or_an_invented_word(self):
        self.assertEqual(self.submit(mode='vocabulary').status_code, 503)
        self.assertEqual(self.submit().json()['mode'], 'auto')
        self.assertEqual(self.submit(mode='sentence').json()['mode'], 'sentence')
        self.engine.vocabulary_status['available'] = True
        job = self.terminal(self.submit(mode='vocabulary').json()['id'])
        self.assertEqual(job['mode'], 'vocabulary')
        self.assertEqual(job['status'], 'completed')
        self.assertEqual(job['result']['decision'], 'unknown')
        self.assertIsNone(job['result']['label_id'])
        self.assertEqual(job['result']['text'], '')

    def test_size_is_bounded_before_multipart_parsing(self):
        response = self.client.post('/api/v2/translations', content=b'x', headers={
            'content-length': str(MAX_UPLOAD + 2 * 1024 * 1024)})
        self.assertEqual(response.status_code, 413)

    def test_chunked_body_cannot_bypass_size_limit(self):
        boundary = 'signbridge-test'
        header = (f'--{boundary}\r\nContent-Disposition: form-data; name="video"; filename="test.mp4"\r\n'
                  'Content-Type: video/mp4\r\n\r\n').encode()
        with patch('api.server.MAX_UPLOAD', 128):
            response = self.client.post('/api/v2/translations',
                content=iter([header, HEADER, b'x' * (1024 * 1024 + 129), f'\r\n--{boundary}--\r\n'.encode()]),
                headers={'content-type': f'multipart/form-data; boundary={boundary}'})
        self.assertEqual(response.status_code, 413)

    def test_cancellation_discards_result_and_removes_files(self):
        self.engine.hold = True
        identifier = self.submit().json()['id']
        self.assertTrue(self.engine.entered.wait(2))
        self.assertEqual(self.client.delete('/api/v2/translations/' + identifier).status_code, 202)
        job = self.terminal(identifier)
        self.assertEqual(job['status'], 'cancelled')
        self.assertIsNone(job['result'])
        eventually(lambda: not (self.app.state.manager.root / identifier).exists())

    def test_queue_is_bounded_and_queued_cancellation_is_respected(self):
        self.engine.hold = True
        identifiers = [self.submit().json()['id'] for _ in range(3)]
        self.assertEqual(self.submit().status_code, 429)
        self.client.delete('/api/v2/translations/' + identifiers[-1])
        self.assertFalse((self.app.state.manager.root / identifiers[-1]).exists())
        self.engine.hold = False
        self.assertEqual(self.terminal(identifiers[-1])['status'], 'cancelled')

    def test_unknown_job_and_cross_origin_request(self):
        self.assertEqual(self.client.get('/api/v2/translations/../private').status_code, 404)
        self.assertEqual(self.client.delete('/api/v2/translations/no-such-job').status_code, 404)
        self.assertEqual(self.client.post('/api/v2/translations', headers={'origin': 'https://unrelated.example'}).status_code, 403)

    def test_model_unavailable_is_explicit(self):
        self.app.state.manager.state = 'failed'
        self.assertEqual(self.submit().status_code, 503)

    def test_second_server_cannot_delete_an_active_servers_files(self):
        self.engine.hold = True
        identifier = self.submit().json()['id']
        self.assertTrue(self.engine.entered.wait(2))
        second = create_app(FixtureEngine(), Path(self.temp.name), prepare)
        with self.assertRaisesRegex(RuntimeError, 'already has a translation server'):
            with TestClient(second):
                pass
        self.assertTrue((self.app.state.manager.root / identifier / 'input.video').exists())
        self.engine.hold = False

    def test_checked_in_openapi_matches_actual_typed_routes(self):
        path = Path(__file__).resolve().parents[2] / 'contracts' / 'openapi-v2.json'
        self.assertEqual(self.app.openapi(), json.loads(path.read_text()))

    def test_expiry_removes_results(self):
        identifier = self.submit().json()['id']
        self.terminal(identifier)
        self.app.state.manager.jobs[identifier]['updated_at'] = 0
        self.assertEqual(self.client.get('/api/v2/translations/' + identifier).status_code, 404)


if __name__ == '__main__':
    unittest.main()
