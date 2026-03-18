# ╔══════════════════════════════════════════════╗
# ║  voice.py — Text-to-Speech Coaching Engine   ║
# ╚══════════════════════════════════════════════╝

import threading
import time
from collections import deque

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("[Voice] pyttsx3 not found. Install: pip install pyttsx3")


class VoiceEngine:
    """
    Non-blocking TTS engine.
    Uses a background thread so speech never blocks the game loop.
    """

    def __init__(self, rate=165, volume=0.9):
        self.engine   = None
        self.speaking = False
        self.queue    = deque(maxlen=3)

        if TTS_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate',   rate)
                self.engine.setProperty('volume', volume)
                t = threading.Thread(target=self._worker, daemon=True)
                t.start()
                print("[Voice] TTS engine ready")
            except Exception as e:
                print(f"[Voice] TTS init failed: {e}")

    def say(self, text):
        """Queue a message to be spoken (non-blocking)."""
        if self.engine and not self.speaking:
            self.queue.append(text)

    def is_speaking(self):
        return self.speaking

    def _worker(self):
        while True:
            if self.queue:
                text = self.queue.popleft()
                self.speaking = True
                try:
                    self.engine.say(text)
                    self.engine.runAndWait()
                except Exception:
                    pass
                self.speaking = False
            time.sleep(0.1)
