import tempfile
import unittest
from pathlib import Path

from core.command_handler import CommandHandler
from core.productivity import calculate, duration_seconds
from database.db_manager import Database


class ProductivityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.temp.name) / 'test.sqlite3')
        self.handler = CommandHandler(self.db, None)

    def tearDown(self):
        self.temp.cleanup()

    def test_calculation(self):
        self.assertEqual(calculate('dua puluh lima kali empat'), '100')
        self.assertEqual(calculate('20 persen dari 150'), '30')
        self.assertEqual(calculate('12 dibagi 4'), '3')
        self.assertIn('gagal', self.handler.handle('hitung 1 dibagi 0')[0])
        self.assertIn('gagal', self.handler.handle('hitung print(1)')[0])

    def test_timer(self):
        self.assertEqual(duration_seconds('lima', 'menit'), 300)
        self.assertEqual(self.handler.handle('JARCOK, timer 5 menit')[1], 'timer|300|Timer selesai')
        self.assertEqual(self.handler.handle('ingatkan minum air dalam 10 detik')[1],
                         'timer|10|minum air')
        self.assertEqual(self.handler.handle('hentikan timer')[1], 'timer_stop')
        self.assertIn('tidak valid', self.handler.handle('timer 0 detik')[0])

    def test_conversion(self):
        self.assertEqual(self.handler.handle('konversi lima km ke meter')[0], '5 km = 5000 meter')
        self.assertEqual(self.handler.handle('konversi 30 celsius ke fahrenheit')[0], '30 celsius = 86 fahrenheit')
        self.assertIn('gagal', self.handler.handle('konversi 5 kg ke meter')[0])

    def test_stopwatch(self):
        self.assertEqual(self.handler.handle('mulai stopwatch')[1], 'stopwatch_start')
        self.assertEqual(self.handler.handle('hentikan stopwatch')[1], 'stopwatch_stop')
        self.assertEqual(self.handler.handle('reset stopwatch')[1], 'stopwatch_reset')
        self.assertEqual(self.handler.handle('mulai fokus')[1], 'timer|1500|Fokus selesai')

    def test_notes_and_text(self):
        self.handler.handle('buat catatan Buka YouTube untuk demo')
        self.assertIn('Buka YouTube', self.handler.handle('cari catatan demo')[0])
        self.assertIn('3', self.handler.handle('hitung kata satu dua tiga')[0])
        self.assertEqual(self.handler.handle('huruf besar Selamat datang')[0], 'SELAMAT DATANG')
        self.assertEqual(self.handler.handle('huruf kecil HALO')[0], 'halo')
        self.assertIn('DAFTAR PERINTAH', self.handler.handle('bantuan')[0])


if __name__ == '__main__':
    unittest.main()
