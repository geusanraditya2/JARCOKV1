from pathlib import Path
from threading import Lock


class VoiceEngine:
    def __init__(self):
        self.model = None
        self.model_lock = Lock()
        self.model_path = Path(__file__).resolve().parent.parent / 'models' / 'faster-whisper-base'

    def local_available(self):
        return (self.model_path / 'model.bin').is_file() and (self.model_path / 'config.json').is_file()

    def prepare(self):
        try:
            with self.model_lock:
                if self.model is None:
                    from faster_whisper import WhisperModel
                    self.model = WhisperModel(str(self.model_path), device='cpu',
                                              compute_type='int8', cpu_threads=4,
                                              local_files_only=True)
            return None
        except Exception as exc:
            return f'Model suara lokal gagal dimuat: {exc}'

    def listen(self, language="id-ID", device_index=None, engine="local"):
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            recognizer.operation_timeout = 15
            with sr.Microphone(device_index=device_index) as source:
                recognizer.energy_threshold = 250
                recognizer.dynamic_energy_threshold = True
                recognizer.pause_threshold = 0.8
                audio = recognizer.listen(source, timeout=7, phrase_time_limit=8)
            if engine == 'local':
                return self.transcribe_local(audio, language)
            return recognizer.recognize_google(audio, language=language), None
        except ImportError as exc:
            return None, f'Paket suara belum tersedia: {exc}'
        except Exception as exc:
            import speech_recognition as sr
            if isinstance(exc, sr.WaitTimeoutError):
                return None, 'Tidak ada suara terdeteksi. Klik mikrofon lalu segera bicara.'
            if isinstance(exc, sr.UnknownValueError):
                return None, 'Ucapan belum terdengar jelas. Coba lagi lebih dekat ke mikrofon.'
            if isinstance(exc, sr.RequestError):
                return None, 'Layanan pengenalan suara tidak terhubung. Gunakan mode lokal di Settings.'
            return None, f'Pengenalan suara gagal: {exc}'

    def transcribe_local(self, audio, language):
        if not self.local_available():
            return None, 'Model suara lokal belum terpasang. Periksa Settings.'
        try:
            import numpy as np
            error = self.prepare()
            if error:
                return None, error
            pcm = audio.get_raw_data(convert_rate=16000, convert_width=2)
            samples = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
            segments, _ = self.model.transcribe(
                samples, language='id' if language == 'id-ID' else 'en',
                beam_size=3, condition_on_previous_text=False, vad_filter=True,
                initial_prompt='JARCOK. Buka YouTube, Google, Gmail, ChatGPT, Notepad, kalkulator.')
            text = ' '.join(segment.text.strip() for segment in segments).strip()
            if not text:
                return None, 'Ucapan belum terdengar jelas. Coba lagi lebih dekat ke mikrofon.'
            return text, None
        except Exception as exc:
            return None, f'Model suara lokal gagal dijalankan: {exc}'

    def devices(self):
        import pyaudio
        audio = pyaudio.PyAudio()
        try:
            devices = []
            for index in range(audio.get_device_count()):
                info = audio.get_device_info_by_index(index)
                if info['maxInputChannels'] > 0:
                    devices.append((index, info['name'].strip().replace('\r', ' ').replace('\n', ' ')))
            return devices
        finally:
            audio.terminate()

    def speak(self, text):
        com = None
        engine = None
        try:
            import pythoncom
            pythoncom.CoInitialize()
            com = pythoncom
            import pyttsx3
            engine = pyttsx3.init()
            for voice in engine.getProperty('voices'):
                if 'indonesia' in voice.name.lower() or 'id-id' in str(voice.languages).lower():
                    engine.setProperty('voice', voice.id)
                    break
            engine.setProperty('rate', 165)
            engine.say(text)
            engine.runAndWait()
            return None
        except Exception as exc:
            return f'Speech output unavailable: {exc}'
        finally:
            if engine is not None:
                try:
                    engine.stop()
                except Exception:
                    pass
            if com is not None:
                com.CoUninitialize()
