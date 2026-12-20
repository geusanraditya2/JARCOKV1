"""Local productivity commands and their parsers."""
import ast
import math
import operator
import re

DIGITS = {'nol': 0, 'kosong': 0, 'satu': 1, 'dua': 2, 'tiga': 3,
          'empat': 4, 'lima': 5, 'enam': 6, 'tujuh': 7, 'delapan': 8,
          'sembilan': 9, 'sepuluh': 10, 'sebelas': 11}
SCALES = ('belas', 'puluh', 'ratus', 'ribu')
NUMBER_WORD = '|'.join((*DIGITS, *SCALES))
WORDS = re.compile(r'\b(?:' + NUMBER_WORD + r')(?:\s+(?:' + NUMBER_WORD + r'))*\b')


def number_words(match):
    total = current = 0
    for word in match.group().split():
        if word in DIGITS:
            current += DIGITS[word]
        elif word == 'belas':
            current += 10
        elif word == 'puluh':
            current *= 10
        elif word == 'ratus':
            current *= 100
        elif word == 'ribu':
            total += current * 1000
            current = 0
    return str(total + current)


OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
       ast.Mod: operator.mod, ast.Pow: operator.pow}


def calculate(expression):
    expression = WORDS.sub(number_words, expression.lower())
    phrases = {'persen dari': '* 0.01 *', 'dibagi': '/', 'dikali': '*',
               'ditambah': '+', 'dikurangi': '-', 'tambah': '+',
               'kurang': '-', 'kali': '*', 'bagi': '/', 'modulo': '%'}
    for word, symbol in phrases.items():
        expression = re.sub(r'\b' + word + r'\b', symbol, expression)
    expression = re.sub(r'(?<=\d),(?=\d)', '.', expression)
    if len(expression) > 100:
        raise ValueError('Ekspresi terlalu panjang.')
    tree = ast.parse(expression.strip(), mode='eval')
    if sum(1 for _ in ast.walk(tree)) > 50:
        raise ValueError('Ekspresi terlalu panjang.')

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = node.value
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = evaluate(node.operand) * (-1 if isinstance(node.op, ast.USub) else 1)
        elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
            left, right = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError('Pangkat terlalu besar.')
            value = OPS[type(node.op)](left, right)
        else:
            raise ValueError('Gunakan angka dan operasi hitung.')
        if not isinstance(value, (int, float)) or not math.isfinite(value) or abs(value) > 1e12:
            raise ValueError('Hasil terlalu besar.')
        return value

    result = evaluate(tree.body)
    return f'{result:.12g}' if isinstance(result, float) else str(result)


def duration_seconds(amount, unit):
    amount = int(WORDS.sub(number_words, amount.strip().lower()))
    factor = {'detik': 1, 'second': 1, 'seconds': 1, 'menit': 60,
              'minute': 60, 'minutes': 60, 'jam': 3600,
              'hour': 3600, 'hours': 3600}[unit.lower()]
    seconds = amount * factor
    if not 1 <= seconds <= 86400:
        raise ValueError('Durasi harus antara 1 detik dan 24 jam.')
    return seconds


UNITS = {
    'mm': ('length', .001), 'milimeter': ('length', .001),
    'cm': ('length', .01), 'sentimeter': ('length', .01),
    'm': ('length', 1), 'meter': ('length', 1),
    'km': ('length', 1000), 'kilometer': ('length', 1000),
    'g': ('mass', 1), 'gram': ('mass', 1),
    'kg': ('mass', 1000), 'kilogram': ('mass', 1000),
    'ml': ('volume', 1), 'mililiter': ('volume', 1),
    'l': ('volume', 1000), 'liter': ('volume', 1000),
    'detik': ('time', 1), 'menit': ('time', 60), 'jam': ('time', 3600),
    'celsius': ('temperature', 1), 'fahrenheit': ('temperature', 1),
    'kelvin': ('temperature', 1),
}


def convert(amount, source, target):
    value = float(WORDS.sub(number_words, amount).replace(',', '.'))
    if not math.isfinite(value) or abs(value) > 1e12:
        raise ValueError('Nilai terlalu besar.')
    kind, factor = UNITS[source]
    target_kind, target_factor = UNITS[target]
    if kind != target_kind:
        raise ValueError('Jenis satuan berbeda.')
    if kind == 'temperature':
        celsius = (value - 32) * 5 / 9 if source == 'fahrenheit' else value - 273.15 if source == 'kelvin' else value
        result = celsius * 9 / 5 + 32 if target == 'fahrenheit' else celsius + 273.15 if target == 'kelvin' else celsius
    else:
        result = value * factor / target_factor
    return f'{value:.10g} {source} = {result:.10g} {target}'


HELP = """DAFTAR PERINTAH JARCOK

Waktu dan sistem
• Hari apa sekarang
• Jam berapa sekarang
• Tanggal sekarang
• Cek sistem
• Berapa penggunaan RAM
• Cek baterai / CPU / disk / jaringan
• Berapa lama komputer menyala

Produktivitas
• Hitung 25 kali 4
• Hitung 20 persen dari 150
• Konversi 5 km ke meter
• Konversi 30 celsius ke fahrenheit
• Mulai stopwatch / hentikan stopwatch / reset stopwatch
• Mulai fokus
• Timer 5 menit
• Ingatkan minum air dalam 10 menit
• Cek timer / hentikan timer
• Buat catatan Persiapan pameran
• Lihat catatan
• Cari catatan pameran
• Hitung kata Halo semua pengunjung
• Huruf besar Selamat datang
• Huruf kecil SELAMAT DATANG
• Riwayat aktivitas

Aplikasi dan situs
• Buka kalkulator / notepad / file explorer
• Buka YouTube / Google / Gmail / ChatGPT

Ketik perintah atau tekan mikrofon untuk mengucapkannya."""

def handle_productivity(text, db, monitor):
    cmd = text.lower().strip(' .?!')
    if cmd in ('bantuan', 'help', 'daftar perintah', 'command guide', 'commands'):
        return HELP, 'help'
    if cmd in ('mulai stopwatch', 'start stopwatch'):
        return '', 'stopwatch_start'
    if cmd in ('hentikan stopwatch', 'stop stopwatch'):
        return '', 'stopwatch_stop'
    if cmd in ('reset stopwatch', 'ulangi stopwatch'):
        return '', 'stopwatch_reset'
    if cmd in ('cek stopwatch', 'stopwatch status', 'waktu stopwatch'):
        return '', 'stopwatch_status'
    if cmd in ('mulai fokus', 'fokus 25 menit'):
        return 'Timer fokus 25 menit dimulai.', 'timer|1500|Fokus selesai'
    if cmd in ('hari apa sekarang', 'hari ini hari apa', 'hari apa'):
        from datetime import datetime
        days = ('Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu')
        return f'Hari ini {days[datetime.now().weekday()]}.', 'date'

    conversion = re.fullmatch(r'(?:konversi|convert)\s+(.+?)\s+([a-z]+)\s+(?:ke|to)\s+([a-z]+)', cmd)
    if conversion:
        try:
            return convert(*conversion.groups()), 'conversion'
        except (ValueError, KeyError, OverflowError):
            return 'Konversi gagal. Contoh: konversi 5 km ke meter.', 'conversion_error'

    if cmd in ('cek timer', 'daftar timer', 'list timers', 'timer status'):
        return '', 'timer_list'
    if cmd in ('hentikan timer', 'stop timer', 'batalkan timer', 'hentikan semua timer', 'stop all timers'):
        return '', 'timer_stop_all' if cmd in ('hentikan semua timer', 'stop all timers') else 'timer_stop'

    unit = r'(detik|menit|jam|seconds?|minutes?|hours?)'
    timer = re.fullmatch(r'(?:(?:pasang|set|mulai|start)\s+)?timer(?:\s+(?:for|selama))?\s+(.+?)\s+' + unit, cmd)
    reminder = re.fullmatch(r'(?:ingatkan(?: saya)?|remind me(?: to)?)\s+(.+?)\s+(?:dalam|in)\s+(.+?)\s+' + unit, cmd)
    if timer or reminder:
        try:
            if timer:
                amount, units = timer.groups()
                label = 'Timer selesai'
            else:
                label, amount, units = reminder.groups()
                label = label[:200]
            seconds = duration_seconds(amount, units)
            return f'Timer dipasang selama {seconds} detik. Pengingat: {label}.', f'timer|{seconds}|{label}'
        except (ValueError, KeyError):
            return 'Durasi tidak valid. Contoh: timer 5 menit (maksimal 24 jam).', 'timer_error'

    for prefix, operation in [('hitung kata ', 'count'), ('word count ', 'count'),
                              ('huruf besar ', 'upper'), ('uppercase ', 'upper'),
                              ('huruf kecil ', 'lower'), ('lowercase ', 'lower')]:
        if cmd.startswith(prefix):
            value = text[len(prefix):].strip()
            if operation == 'count':
                return f'Jumlah kata: {len(value.split())}.', 'text'
            return (value.upper() if operation == 'upper' else value.lower()), 'text'

    for prefix in ('hitung ', 'calculate ', 'kalkulasi ', 'berapa hasil '):
        if cmd.startswith(prefix):
            try:
                return f'Hasilnya {calculate(cmd[len(prefix):])}.', 'calculation'
            except (ValueError, SyntaxError, ZeroDivisionError, OverflowError):
                return 'Perhitungan gagal. Contoh: hitung 25 kali 4.', 'calculation_error'

    for prefix in ('cari catatan ', 'search notes '):
        if cmd.startswith(prefix):
            query = cmd[len(prefix):].strip()
            rows = [n for n in db.notes() if query.casefold() in n['content'].casefold()]
            return ('\n'.join(f"{n['created']}: {n['content']}" for n in rows[:20])
                    or 'Catatan tidak ditemukan.'), 'notes'

    if cmd in ('berapa lama komputer menyala', 'uptime', 'system uptime'):
        import psutil
        import time
        minutes = max(0, int((time.time() - psutil.boot_time()) / 60))
        hours, minutes = divmod(minutes, 60)
        days, hours = divmod(hours, 24)
        return f'Komputer menyala selama {days} hari, {hours} jam, {minutes} menit.', 'monitor'
    if cmd in ('cek jaringan', 'status jaringan', 'network status', 'check network'):
        from core.system_monitor import size_text
        s = monitor.sample()
        state = 'terhubung' if s.get('network_up') else 'tidak terhubung'
        return f'Jaringan {state}. Upload {size_text(s["upload"])}/s, download {size_text(s["download"])}/s.', 'monitor'
    if cmd in ('ram tersedia', 'berapa ram tersedia', 'available ram'):
        from core.system_monitor import size_text
        return f'RAM tersedia {size_text(monitor.sample()["available"])}.', 'monitor'
    if cmd in ('halo', 'hai', 'hello', 'hi'):
        return 'Halo, saya JARCOK. Ketik bantuan untuk melihat daftar perintah.', 'greeting'
    if cmd in ('terima kasih', 'thanks', 'thank you'):
        return 'Sama-sama.', 'greeting'
    return None
