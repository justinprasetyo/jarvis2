import subprocess
import tempfile
import wave

import mlx.core as mx
import numpy as np
from mlx_audio.tts.utils import load_model

model = load_model("mlx-community/Kokoro-82M-bf16")

def speak(text):
    chunks = [
        np.array(result.audio.astype(mx.float32))
        for result in model.generate(text=text, voice="bm_daniel", speed=1.0, lang_code="b")
    ]
    if not chunks:
        return
    audio = (np.clip(np.concatenate(chunks), -1, 1) * 32767).astype(np.int16)

    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        with wave.open(f.name, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)        # 16-bit
            wav.setframerate(24000)
            wav.writeframes(audio.tobytes())
        subprocess.run(["afplay", f.name])