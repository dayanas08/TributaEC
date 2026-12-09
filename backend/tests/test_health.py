import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

ENV = {'APP_ENV': 'test', 'DATABASE_URL': 'postgresql://fixture:fixture@localhost/tributaec_test', 'SESSION_SECRET': 'synthetic-only-' * 4}

class HealthTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / '.env'
        self.addCleanup(patch.stopall)
        patch('app.main.ENV_FILE', self.path).start()
        patch.dict(os.environ, ENV, clear=True).start()

    def test_health(self):
        with TestClient(app) as client:
            response = client.get('/health')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), {'status': 'ok'})

    def test_openapi(self):
        with TestClient(app) as client:
            self.assertEqual(client.get('/docs').status_code, 200)
            schema = client.get('/openapi.json').json()
            self.assertIn('get', schema['paths']['/health'])
            self.assertNotIn(ENV['SESSION_SECRET'], str(schema))

    def test_invalid_startup(self):
        with patch.dict(os.environ, {'SESSION_SECRET': 'private-marker'}, clear=False):
            with self.assertRaises(RuntimeError) as exc:
                with TestClient(app):
                    pass
            self.assertNotIn('private-marker', str(exc.exception))

    def test_dotenv_and_precedence(self):
        self.path.write_text('APP_ENV=development\nDATABASE_URL='+ENV['DATABASE_URL']+'\nSESSION_SECRET='+ENV['SESSION_SECRET']+'\n', encoding='utf-8')
        with patch.dict(os.environ, {'APP_ENV': 'test'}, clear=True):
            with TestClient(app):
                self.assertEqual(app.state.settings.app_env, 'test')
                self.assertEqual(app.state.settings.database_url, ENV['DATABASE_URL'])
