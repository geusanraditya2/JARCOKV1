import os


class AIEngine:
    def __init__(self):
        self.messages = []

    def answer(self, prompt):
        key = os.getenv('OPENAI_API_KEY', '').strip()
        if not key:
            return 'API key belum tersedia. Perintah lokal tetap dapat digunakan.'
        try:
            from openai import OpenAI
            with OpenAI(api_key=key, timeout=30, max_retries=1) as client:
                result = client.responses.create(
                    model=os.getenv('OPENAI_MODEL', 'gpt-4.1-mini'),
                    instructions='You are JARCOK, a concise helpful desktop assistant. Reply in the language of the user.',
                    input=self.messages + [{'role': 'user', 'content': prompt}])
            answer = result.output_text or 'Tidak ada jawaban tersedia.'
            self.messages.extend([{'role': 'user', 'content': prompt},
                                  {'role': 'assistant', 'content': answer}])
            self.messages = self.messages[-16:]
            return answer
        except Exception:
            return 'Tidak dapat menghubungi layanan AI. Periksa koneksi dan konfigurasi API.'
