from datetime import datetime
import re
import subprocess
import webbrowser
from core.productivity import handle_productivity

WEBSITES = {'google': 'https://www.google.com', 'youtube': 'https://www.youtube.com',
            'gmail': 'https://mail.google.com', 'chatgpt': 'https://chatgpt.com'}
APPS = {'calculator': 'calc.exe', 'kalkulator': 'calc.exe', 'notepad': 'notepad.exe',
        'file explorer': 'explorer.exe', 'explorer': 'explorer.exe'}


class CommandHandler:
    def __init__(self, db, monitor):
        self.db, self.monitor = db, monitor

    def handle(self, raw):
        text = raw.strip()
        text = re.sub(r'^(?:jarcok|jarkok|jar kok)[, ]+', '', text, flags=re.I)
        cmd = text.lower().strip(' .?!')
        result = handle_productivity(text, self.db, self.monitor)
        if result is not None:
            return result
        for prefix in ('save note ', 'create note ', 'simpan catatan ', 'buat catatan '):
            if cmd.startswith(prefix):
                content = text[len(prefix):].strip()
                if content:
                    self.db.save_note(content)
                    return 'Catatan berhasil disimpan.', 'note'
        opening = re.search(r'\b(?:open|buka)\s+(.+)$', cmd)
        if opening:
            target = opening.group(1).strip(' .,!?:;')
            compact = re.sub(r'[\s.-]+', '', target)
            aliases = {'youtube': 'youtube', 'youtub': 'youtube',
                       'yutub': 'youtube', 'yutup': 'youtube',
                       'youtubee': 'youtube', 'youtubecom': 'youtube',
                       'googlecom': 'google'}
            target = aliases.get(compact, target)
            if target in WEBSITES:
                webbrowser.open(WEBSITES[target])
                return f'Baik, membuka {target.title()}.', 'website'
            if target == 'browser':
                webbrowser.open('https://www.google.com')
                return 'Baik, membuka browser.', 'browser'
            if target in APPS:
                try:
                    subprocess.Popen([APPS[target]])
                    return f'Baik, membuka {target.title()}.', 'application'
                except OSError:
                    return 'Aplikasi tidak dapat dibuka di komputer ini.', 'error'
        now = datetime.now()
        if cmd in ('time', 'current time', 'show time', 'show current time', 'what time is it', 'jam berapa sekarang', 'jam berapa'):
            return f'Sekarang pukul {now:%H:%M}.', 'time'
        if cmd in ('date', 'current date', 'show date', 'show current date', 'today', 'tanggal berapa', 'tanggal sekarang'):
            return f'Tanggal hari ini {now:%d-%m-%Y}.', 'date'
        metrics = {'cpu': 'cpu', 'ram': 'ram', 'memory': 'ram', 'disk': 'disk', 'battery': 'battery', 'baterai': 'battery'}
        for word, key in metrics.items():
            if word in cmd and any(x in cmd for x in ('usage', 'status', 'berapa', 'penggunaan', 'check', 'cek')):
                value = self.monitor.sample()[key]
                return (f'{word.upper()} saat ini {value:.0f} persen.' if value is not None else 'Informasi baterai tidak tersedia.'), 'monitor'
        if cmd in ('system status', 'check system status', 'status sistem', 'cek sistem'):
            s = self.monitor.sample()
            return f"CPU {s['cpu']:.0f}%, RAM {s['ram']:.0f}%, disk {s['disk']:.0f}%.", 'monitor'
        if cmd in ('view notes', 'show notes', 'lihat catatan'):
            notes = self.db.notes()
            return ('\n'.join(f"{n['created']}: {n['content']}" for n in notes) or 'Belum ada catatan.'), 'notes'
        if cmd in ('recent activities', 'show history', 'riwayat aktivitas'):
            rows = self.db.history(limit=10)
            return ('\n'.join(f"{r['created']} · {r['content']}" for r in rows) or 'Belum ada aktivitas.'), 'history'
        return None, None
