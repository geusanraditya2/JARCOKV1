from datetime import datetime
import time
from PySide6.QtCore import Qt, QTimer, QObject, Signal, Slot, QRunnable, QThreadPool
from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QFrame, QStackedWidget, QInputDialog, QMessageBox, QApplication)
from core.system_monitor import SystemMonitor
from core.command_handler import CommandHandler
from core.ai_engine import AIEngine
from core.voice_engine import VoiceEngine
from database.db_manager import Database
from ui.sidebar import Sidebar
from ui.monitor_panel import MonitorPanel, muted
from ui.orb import Orb
from ui.command_center import CommandCenter
from ui.history_panel import HistoryPanel
from ui.settings_panel import SettingsPanel
from ui.styles import STYLE


class Signals(QObject):
    done = Signal(int, object)
    failed = Signal(int, str)


class Task(QRunnable):
    def __init__(self, token, fn):
        super().__init__()
        self.token = token
        self.fn = fn
        self.signals = Signals()

    def run(self):
        try:
            self.signals.done.emit(self.token, self.fn())
        except Exception as exc:
            self.signals.failed.emit(self.token, str(exc))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('JARCOK | Control Workspace')
        self.resize(1200, 780)
        self.setMinimumSize(900, 620)
        self.setStyleSheet(STYLE)
        self.db = Database()
        self.monitor = SystemMonitor()
        self.handler = CommandHandler(self.db, self.monitor)
        self.ai = AIEngine()
        self.voice = VoiceEngine()
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(3)
        self.busy = False
        self.timers = {}
        self.timer_serial = 0
        self.stopwatch_started = None
        self.stopwatch_elapsed = 0.0
        self.alerts = []
        self.tasks = {}
        self.next_task = 0
        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(16)
        self.sidebar = Sidebar(self.navigate)
        layout.addWidget(self.sidebar)
        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)
        self.stack.addWidget(self.overview())
        self.commands = CommandCenter(self.submit, self.listen)
        self.stack.addWidget(self.commands)
        monitor_page = QWidget()
        ml = QVBoxLayout(monitor_page)
        title = QLabel('System Monitor')
        title.setObjectName('title')
        ml.addWidget(title)
        self.full_monitor = MonitorPanel()
        ml.addWidget(self.full_monitor)
        self.stack.addWidget(monitor_page)
        self.stack.addWidget(self.quick_page())
        self.history = HistoryPanel(self.db)
        self.stack.addWidget(self.history)
        self.settings = SettingsPanel(self.open_camera, self.voice.devices, self.voice.local_available())
        self.stack.addWidget(self.settings)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(1500)
        self.refresh()
        self.clock = QTimer(self)
        self.clock.timeout.connect(self.update_clock)
        self.clock.start(1000)
        self.update_clock()
        self.recent_refresh()
        if self.voice.local_available():
            self.mic.setEnabled(False)
            self.commands.mic.setEnabled(False)
            self.feedback.setText('Preparing offline voice model…')
            self.run_task(self.voice.prepare, self.voice_ready)

    def voice_ready(self, error):
        self.mic.setEnabled(True)
        self.commands.mic.setEnabled(True)
        if error:
            self.feedback.setText(error + ' Pilih Google di Settings jika diperlukan.')
        else:
            self.feedback.setText('Suara siap. Klik Activate microphone, lalu langsung bicara.')

    def overview(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        header = QHBoxLayout()
        heading = QVBoxLayout()
        import getpass
        welcome = QLabel(f'Welcome, {getpass.getuser()}')
        welcome.setObjectName('title')
        heading.addWidget(welcome)
        heading.addWidget(muted('PERSONAL CONTROL WORKSPACE'))
        header.addLayout(heading, 1)
        self.time_label = QLabel()
        self.time_label.setObjectName('title')
        self.date_label = muted('')
        clock = QVBoxLayout()
        clock.addWidget(self.time_label, alignment=Qt.AlignmentFlag.AlignRight)
        clock.addWidget(self.date_label, alignment=Qt.AlignmentFlag.AlignRight)
        header.addLayout(clock)
        layout.addLayout(header)
        layout.addSpacing(12)
        middle = QHBoxLayout()
        center = QFrame()
        center.setObjectName('panel')
        cl = QVBoxLayout(center)
        cl.addWidget(muted('●  SYSTEM ONLINE'))
        self.orb = Orb()
        cl.addWidget(self.orb, 1)
        self.feedback = muted('Press Activate microphone, then speak.')
        self.feedback.setWordWrap(True)
        cl.addWidget(self.feedback)
        self.timer_display = muted('')
        self.timer_display.hide()
        cl.addWidget(self.timer_display)
        self.mic = QPushButton('Activate microphone')
        self.mic.setObjectName('primary')
        self.mic.clicked.connect(self.listen)
        cl.addWidget(self.mic)
        middle.addWidget(center, 3)
        self.telemetry = MonitorPanel()
        middle.addWidget(self.telemetry, 2)
        layout.addLayout(middle, 3)
        row = QHBoxLayout()
        self.entry = QLineEdit()
        self.entry.setPlaceholderText('Enter a command or ask JARCOK…')
        self.entry.returnPressed.connect(self.send_entry)
        row.addWidget(self.entry, 1)
        button = QPushButton('Execute')
        button.setObjectName('primary')
        button.clicked.connect(self.send_entry)
        row.addWidget(button)
        layout.addLayout(row)
        recent = QLabel('Recent activity')
        recent.setObjectName('section')
        layout.addWidget(recent)
        self.recent = QLabel()
        self.recent.setWordWrap(True)
        self.recent.setObjectName('muted')
        layout.addWidget(self.recent)
        return page

    def quick_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        title = QLabel('Quick Actions')
        title.setObjectName('title')
        layout.addWidget(title)
        grid = QGridLayout()
        for i, (label, command) in enumerate([
            ('Daftar perintah', 'bantuan'), ('Cek sistem', 'cek sistem'),
            ('Timer 5 menit', 'timer 5 menit'), ('Jam sekarang', 'jam berapa sekarang'),
            ('Buat catatan', None), ('Lihat catatan', 'lihat catatan'),
            ('Cek jaringan', 'cek jaringan'), ('Cek baterai', 'cek baterai'),
            ('Buka Browser', 'open browser'), ('Buka YouTube', 'open youtube'),
            ('Buka Kalkulator', 'open calculator'), ('Buka Notepad', 'open notepad'),
            ('Buka File Explorer', 'open file explorer'), ('Buka Google', 'open google')]):
            button = QPushButton(label)
            button.setMinimumHeight(48)
            button.clicked.connect(lambda checked=False, c=command: self.quick(c))
            grid.addWidget(button, i // 2, i % 2)
        layout.addLayout(grid)
        layout.addStretch()
        return page

    def open_camera(self):
        from ui.gesture_dialog import GestureDialog
        GestureDialog(self).exec()

    def quick(self, command):
        if command:
            self.submit(command)
        else:
            note, ok = QInputDialog.getMultiLineText(self, 'Create note', 'Note')
            if ok and note.strip():
                self.submit('save note ' + note.strip())

    def navigate(self, index):
        self.stack.setCurrentIndex(index)
        self.sidebar.select(index)
        if index == 4:
            self.history.refresh()

    def update_clock(self):
        now = datetime.now()
        self.time_label.setText(now.strftime('%H:%M:%S'))
        self.date_label.setText(now.strftime('%A, %d %B %Y'))
        if self.timers or self.stopwatch_started is not None:
            parts = []
            for deadline, label, _ in self.timers.values():
                left = max(0, int(deadline - time.monotonic() + 0.999))
                parts.append(f'{label} {left // 60:02d}:{left % 60:02d}')
            if self.stopwatch_started is not None:
                elapsed = int(self.stopwatch_elapsed + time.monotonic() - self.stopwatch_started)
                parts.append(f'Stopwatch {elapsed // 60:02d}:{elapsed % 60:02d}')
            self.timer_display.setText('WAKTU  ·  ' + '   /   '.join(parts))
            self.timer_display.show()
        else:
            self.timer_display.hide()

    def refresh(self):
        try:
            sample = self.monitor.sample()
            self.telemetry.update_sample(sample)
            self.full_monitor.update_sample(sample)
        except (OSError, NotImplementedError):
            pass

    def recent_refresh(self):
        rows = self.db.history(limit=4)
        self.recent.setText('\n'.join(f"{r['created']}  ·  {r['kind']}  ·  {r['content'][:100]}" for r in rows) or 'No activity yet.')

    def send_entry(self):
        value = self.entry.text().strip()
        if value:
            self.entry.clear()
            self.submit(value)

    def run_task(self, fn, callback):
        self.next_task += 1
        token = self.next_task
        task = Task(token, fn)
        self.tasks[token] = (task, callback)
        task.signals.done.connect(self.task_done, Qt.ConnectionType.QueuedConnection)
        task.signals.failed.connect(self.task_failed, Qt.ConnectionType.QueuedConnection)
        self.pool.start(task)

    @Slot(int, object)
    def task_done(self, token, result):
        entry = self.tasks.pop(token, None)
        if entry:
            entry[1](result)

    @Slot(int, str)
    def task_failed(self, token, error):
        self.tasks.pop(token, None)
        self.mic.setEnabled(True)
        self.task_error(error)

    def set_state(self, state):
        self.orb.set_state(state)
        self.commands.status.setText("●  " + state)

    def task_error(self, error):
        self.busy = False
        self.set_state('ERROR')
        self.commands.append('JARCOK', 'Operation failed: ' + error)

    def submit(self, value):
        if self.busy:
            self.commands.append('JARCOK', 'Please wait for the current operation.')
            return
        if value.strip().lower().strip(' .?!') in ('create note', 'buat catatan', 'new note'):
            self.quick(None)
            return
        self.db.log('command', value)
        self.commands.append('You', value)
        self.busy = True
        self.set_state('PROCESSING')
        try:
            result, action = self.handler.handle(value)
        except Exception as exc:
            self.task_error(str(exc))
            return
        if result is None:
            self.run_task(lambda: self.ai.answer(value), lambda answer: self.respond(answer, 'conversation'))
        else:
            if action and action.startswith('timer|'):
                _, seconds, label = action.split('|', 2)
                self.start_timer(int(seconds), label)
                action = 'timer'
            elif action == 'timer_list':
                result = self.list_timers()
            elif action in ('timer_stop', 'timer_stop_all'):
                result = self.stop_timers(action == 'timer_stop_all')
            elif action and action.startswith('stopwatch_'):
                result = self.stopwatch_action(action)
            self.respond(result, action)

    def stopwatch_action(self, action):
        if action == 'stopwatch_start':
            if self.stopwatch_started is not None:
                return 'Stopwatch sudah berjalan.'
            self.stopwatch_started = time.monotonic()
            self.update_clock()
            return 'Stopwatch dimulai.'
        if action == 'stopwatch_reset':
            self.stopwatch_started = None
            self.stopwatch_elapsed = 0.0
            self.update_clock()
            return 'Stopwatch diatur ulang.'
        if action == 'stopwatch_stop' and self.stopwatch_started is not None:
            self.stopwatch_elapsed += time.monotonic() - self.stopwatch_started
            self.stopwatch_started = None
        elapsed = self.stopwatch_elapsed
        if self.stopwatch_started is not None:
            elapsed += time.monotonic() - self.stopwatch_started
        self.update_clock()
        return f'Stopwatch {int(elapsed) // 60} menit {int(elapsed) % 60} detik.'

    def start_timer(self, seconds, label):
        self.timer_serial += 1
        key = self.timer_serial
        timer = QTimer(self)
        timer.setSingleShot(True)
        timer.timeout.connect(lambda: self.timer_finished(key))
        self.timers[key] = (time.monotonic() + seconds, label, timer)
        timer.start(seconds * 1000)
        self.update_clock()

    def list_timers(self):
        if not self.timers:
            return 'Tidak ada timer aktif.'
        return '\n'.join(
            f'{label}: {max(0, int(deadline - time.monotonic() + 0.999))} detik lagi'
            for deadline, label, _ in self.timers.values())

    def stop_timers(self, all_timers=False):
        if not self.timers:
            return 'Tidak ada timer aktif.'
        keys = list(self.timers) if all_timers else [next(reversed(self.timers))]
        for key in keys:
            _, _, timer = self.timers.pop(key)
            timer.stop()
            timer.deleteLater()
        self.update_clock()
        return f'{len(keys)} timer dibatalkan.'

    def timer_finished(self, key):
        entry = self.timers.pop(key, None)
        if not entry:
            return
        _, label, timer = entry
        timer.deleteLater()
        self.update_clock()
        message = f'Pengingat: {label}.'
        self.db.log('reminder', message)
        self.commands.append('JARCOK', message)
        self.recent_refresh()
        QApplication.beep()
        alert = QMessageBox(self)
        alert.setWindowTitle('JARCOK | Pengingat')
        alert.setText(message)
        alert.setIcon(QMessageBox.Icon.Information)
        self.alerts.append(alert)
        def dismiss(*_):
            if alert in self.alerts:
                self.alerts.remove(alert)
            alert.deleteLater()
        alert.finished.connect(dismiss)
        alert.open()

    def respond(self, answer, action):
        self.db.log('action', action)
        self.db.log('response', answer)
        self.commands.append('JARCOK', answer)
        if action in ('conversation', 'notes', 'history', 'help'):
            self.navigate(1)
        self.recent_refresh()
        if self.settings.speech.isChecked() and action != 'help':
            self.set_state('SPEAKING')
            self.run_task(lambda: self.voice.speak(answer), self.speech_finished)
        else:
            self.finish()

    def speech_finished(self, error):
        if error:
            self.commands.append("JARCOK", error)
        self.finish()

    def finish(self):
        self.busy = False
        self.set_state('IDLE')

    def listen(self):
        if self.busy:
            return
        self.busy = True
        self.set_state('LISTENING')
        self.feedback.setText('Listening… speak now.')
        self.mic.setEnabled(False)
        language = self.settings.language.currentData()
        device = self.settings.device.currentData()
        engine = self.settings.engine.currentData()
        self.run_task(lambda: self.voice.listen(language, device, engine), self.heard)

    def heard(self, result):
        self.mic.setEnabled(True)
        self.finish()
        speech, error = result
        if error:
            self.feedback.setText(error)
            self.db.log('voice error', error)
            self.recent_refresh()
            self.commands.append('JARCOK', error)
            self.set_state('ERROR')
            self.commands.status.setText(error)
            QTimer.singleShot(2000, lambda: self.set_state('IDLE') if not self.busy else None)
        elif speech:
            self.feedback.setText('Terdengar: ' + speech)
            self.navigate(1)
            self.submit(speech)

    def closeEvent(self, event):
        if self.busy:
            QMessageBox.information(self, 'JARCOK', 'Please wait for the current operation to finish.')
            event.ignore()
        else:
            event.accept()







