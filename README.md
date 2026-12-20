# JARCOK
<<<<<<< HEAD

Just Another Responsive Computer Operating Kit is a Windows desktop control workspace built with PySide6. It provides local commands, live system telemetry, notes, activity history, optional speech input and output, and optional OpenAI conversation.

## Install

Install Python 3.11 or newer for Windows. Python 3.11 or 3.12 is recommended for broad package compatibility.

From PowerShell in this directory run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe main.py
```

If Python 3.12 is unavailable, substitute an installed Python 3.11+ version. PyAudio needs a compatible wheel and microphone access in Windows privacy settings. The app can run without a working microphone.

## Configure

Set OPENAI_API_KEY in .env to enable general conversation. OPENAI_MODEL can be changed to a model available to your account. Without a key, local commands, notes and monitoring remain available. AI requests send the submitted question to OpenAI. Voice input uses the local Whisper model when installed. You may select Google online recognition in Settings, which sends recorded audio to Google after you press Microphone. Speech output uses installed Windows voices and falls back to the system default if no Indonesian voice is installed. Spoken responses are enabled by default and can be disabled in Settings. Choose Indonesian or English recognition there.

## Offline voice setup

After installing requirements, download the multilingual model once:

```powershell
.\.venv\Scripts\python.exe install_voice_model.py
```

Restart JARCOK. In Settings, select Local Whisper, Bahasa Indonesia, and the desired microphone under List microphones. Click Activate microphone before speaking. The first local transcription can take longer while the model loads. The model is stored under models/faster-whisper-base. If the model is unavailable, the app offers Google online recognition.

## Additional productivity commands

Type or say `bantuan` to see the full guide in Command Center.

- `hitung 25 kali 4` or `hitung dua puluh lima kali empat`
- `hitung 20 persen dari 150`
- `konversi 5 km ke meter` or `konversi 30 celsius ke fahrenheit`
- `mulai stopwatch`, `hentikan stopwatch`, `reset stopwatch`
- `mulai fokus` starts a 25-minute focus timer
- `timer 5 menit` and `cek timer`
- `ingatkan minum air dalam 10 menit`
- `hentikan timer` cancels the most recent timer
- `hentikan semua timer` cancels all timers
- `cari catatan pameran`
- `hitung kata Halo semua pengunjung`
- `huruf besar Selamat datang` and `huruf kecil HALO`
- `cek jaringan`, `ram tersedia`, and `berapa lama komputer menyala`

Timers run while JARCOK is open. Use Quick Actions for common tasks and Command Center for the command guide.

## Commands

Examples include

- `buka YouTube`, `open Google`, `open Gmail`, `open ChatGPT`
- `open calculator`, `open notepad`, `open file explorer`, `open browser`
- `jam berapa sekarang`, `tanggal sekarang`
- `penggunaan RAM`, `cek CPU`, `cek baterai`, `cek disk`, `system status`
- `buat catatan Buy groceries`, `lihat catatan`, `show history`

The command dispatcher accepts only predefined application and website targets. Notes and activity are stored in the user's LocalAppData/JARCOK directory. Use Activity History to search or delete entries. Clearing history requires confirmation. Notes are stored separately.

## Project layout

- `ui/` contains the dashboard, navigation, panels and animated visualization.
- `core/` contains command handling, telemetry, speech and AI integration.
- `database/` contains local SQLite storage.
- `tests/` contains offline unit tests.

Run the tests with `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`.

## Optional gesture camera

On Python 3.11 or 3.12, install optional dependencies with `.\.venv\Scripts\python.exe -m pip install -r requirements-vision.txt`. In Settings, press Enable gesture camera to open the visible preview. An open palm activates gesture mode, a closed fist stops it, and a thumbs up confirms a requested gesture. Disable camera closes the preview and releases the camera. Network rates reflect traffic across the machine. Battery information is shown as N/A when Windows does not expose a battery.




=======
PAMERAN
>>>>>>> ada12a3cbe49869deef31a42fa2c8c5fc30cae48
