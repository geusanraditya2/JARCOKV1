import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.db_manager import Database
from core.command_handler import CommandHandler
from core.ai_engine import AIEngine
from core.system_monitor import size_text


class FakeMonitor:
    def sample(self):
        return dict(cpu=12, ram=65, disk=40, battery=None)


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.temp.name) / 'test.sqlite3')
        self.handler = CommandHandler(self.db, FakeMonitor())

    def tearDown(self):
        self.temp.cleanup()

    def test_metrics(self):
        self.assertIn('65', self.handler.handle('penggunaan RAM')[0])
        self.assertIn('tidak tersedia', self.handler.handle('cek baterai')[0])

    def test_notes(self):
        self.handler.handle('buat catatan Meeting at 10')
        self.assertIn('Meeting at 10', self.handler.handle('lihat catatan')[0])

    def test_history(self):
        self.db.log('command', 'hello')
        self.assertEqual(len(self.db.history('HELLO')), 1)
        self.db.delete_history(self.db.history()[0]['id'])
        self.assertEqual(self.db.history(), [])

    @patch('core.command_handler.webbrowser.open')
    def test_website(self, browser):
        self.handler.handle('JARCOK, buka YouTube.')
        browser.assert_called_once_with('https://www.youtube.com')
        self.assertEqual(self.handler.handle('open unknown')[0], None)

    @patch('core.command_handler.webbrowser.open')
    def test_spoken_youtube_variants(self, browser):
        for phrase in ('Jarkok buka you tube', 'buka yutub', 'buka yutup'):
            self.assertEqual(self.handler.handle(phrase)[1], 'website')
        self.assertEqual(browser.call_count, 3)

    @patch('core.command_handler.subprocess.Popen')
    def test_app(self, launch):
        self.handler.handle('open calculator')
        launch.assert_called_once_with(['calc.exe'])

    def test_no_api_key(self):
        with patch.dict('os.environ', {'OPENAI_API_KEY': ''}):
            self.assertIn('API key', AIEngine().answer('hello'))

    def test_units(self):
        self.assertEqual(size_text(1024), '1.0 KB')


    def test_vision_gestures(self):
        from types import SimpleNamespace
        from core.vision_engine import classify
        points = [SimpleNamespace(y=0.5) for _ in range(21)]
        for tip in (8, 12, 16, 20):
            points[tip - 2].y = 0.6
            points[tip].y = 0.2
        self.assertEqual(classify(points), 'open palm')
        for tip in (8, 12, 16, 20):
            points[tip].y = 0.8
        points[2].y, points[3].y, points[4].y = 0.6, 0.4, 0.2
        self.assertEqual(classify(points), 'thumbs up')
        points[4].y = 0.7
        self.assertEqual(classify(points), 'closed fist')


if __name__ == '__main__':
    unittest.main()
