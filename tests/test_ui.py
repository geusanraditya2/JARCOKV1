import os
import tempfile
import unittest
from unittest.mock import patch


class UiSmokeTests(unittest.TestCase):
    def setUp(self):
        model_check = patch('ui.dashboard.VoiceEngine.local_available', return_value=False)
        model_check.start()
        self.addCleanup(model_check.stop)

    def test_window_and_local_command(self):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from PySide6.QtWidgets import QApplication
        from database.db_manager import Database
        from ui.dashboard import MainWindow
        app = QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as folder:
            db = Database(os.path.join(folder, 'test.sqlite3'))
            with patch('ui.dashboard.Database', return_value=db):
                window = MainWindow()
            window.settings.speech.setChecked(False)
            window.show()
            app.processEvents()
            window.submit('jam berapa sekarang')
            app.processEvents()
            self.assertFalse(window.busy)
            self.assertIn('Sekarang pukul', window.commands.transcript.toPlainText())
            for index in range(6):
                window.navigate(index)
                app.processEvents()
                self.assertEqual(window.stack.currentIndex(), index)
            window.close()
            app.processEvents()

    def test_background_conversation_and_voice(self):
        import time
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from PySide6.QtWidgets import QApplication
        from ui.dashboard import MainWindow
        from database.db_manager import Database
        app = QApplication.instance() or QApplication([])

        def wait_until_idle(window):
            deadline = time.monotonic() + 5
            while window.busy and time.monotonic() < deadline:
                app.processEvents()
                time.sleep(0.01)
            self.assertFalse(window.busy)

        with tempfile.TemporaryDirectory() as folder:
            db = Database(os.path.join(folder, 'test.sqlite3'))
            with patch('ui.dashboard.Database', return_value=db):
                window = MainWindow()
            window.settings.speech.setChecked(False)
            with patch.object(window.ai, 'answer', return_value='Hello from AI'):
                window.submit('Tell me a story')
                wait_until_idle(window)
            self.assertIn('Hello from AI', window.commands.transcript.toPlainText())
            with patch.object(window.voice, 'listen', return_value=('jam berapa sekarang', None)):
                window.listen()
                wait_until_idle(window)
            self.assertIn('Sekarang pukul', window.commands.transcript.toPlainText())
            window.close()
            app.processEvents()

    def test_timer_and_stopwatch_controls(self):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from PySide6.QtWidgets import QApplication
        from ui.dashboard import MainWindow
        from database.db_manager import Database
        app = QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as folder:
            db = Database(os.path.join(folder, 'test.sqlite3'))
            with patch('ui.dashboard.Database', return_value=db):
                window = MainWindow()
            window.settings.speech.setChecked(False)
            window.submit('timer 5 menit')
            self.assertEqual(len(window.timers), 1)
            window.submit('cek timer')
            self.assertIn('Timer selesai', window.commands.transcript.toPlainText())
            window.submit('hentikan timer')
            self.assertFalse(window.timers)
            window.submit('mulai stopwatch')
            self.assertIsNotNone(window.stopwatch_started)
            window.submit('hentikan stopwatch')
            self.assertIsNone(window.stopwatch_started)
            window.submit('reset stopwatch')
            self.assertEqual(window.stopwatch_elapsed, 0)
            window.submit('bantuan')
            self.assertIn('DAFTAR PERINTAH', window.commands.transcript.toPlainText())
            window.close()
            app.processEvents()
