"""Download the multilingual Whisper base model for offline recognition."""
from pathlib import Path
from huggingface_hub import snapshot_download

root = Path(__file__).resolve().parent / 'models' / 'faster-whisper-base'
snapshot_download(
    repo_id='Systran/faster-whisper-base',
    local_dir=str(root),
    allow_patterns=['config.json', 'model.bin', 'tokenizer.json',
                    'vocabulary.*', 'preprocessor_config.json'],
)
print('Model ready:', root)
