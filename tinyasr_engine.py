
import ctypes
import json
from pathlib import Path

import numpy as np


BASE_DIR = Path(__file__).resolve().parent
TINYASR_DIR = BASE_DIR / "tinyasr"
MODEL_DIR = TINYASR_DIR / "models"
DLL_PATH = TINYASR_DIR / "bin" / "tinyasr.dll"

VAD_PATH = MODEL_DIR / "silero_vad.onnx"

MODEL_PATHS = {
    "English": MODEL_DIR / "en-es-it-pt.tzf",
    "Tamil": MODEL_DIR / "ta-te-kn-ml.tzf",
}


class TinyASREngine:

    def __init__(self):
        self.dll = ctypes.WinDLL(str(DLL_PATH))

        self._configure_functions()

        self.models = {}

        for language, model_path in MODEL_PATHS.items():
            self.models[language] = self._load_model(model_path)

    def _configure_functions(self):

        dll = self.dll

        dll.tinyasr_load_file.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_size_t,
        ]
        dll.tinyasr_load_file.restype = ctypes.c_void_p

        dll.tinyasr_free.argtypes = [ctypes.c_void_p]
        dll.tinyasr_free.restype = None

        dll.tinyasr_lang_count.argtypes = [ctypes.c_void_p]
        dll.tinyasr_lang_count.restype = ctypes.c_uint32

        dll.tinyasr_lang.argtypes = [
            ctypes.c_void_p,
            ctypes.c_uint32,
        ]
        dll.tinyasr_lang.restype = ctypes.c_char_p

        dll.tinyasr_file_new.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_uint32,
            ctypes.c_char_p,
            ctypes.c_size_t,
        ]
        dll.tinyasr_file_new.restype = ctypes.c_void_p

        dll.tinyasr_file_push.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t,
        ]
        dll.tinyasr_file_push.restype = None

        dll.tinyasr_file_finish.argtypes = [ctypes.c_void_p]
        dll.tinyasr_file_finish.restype = None

        dll.tinyasr_file_next.argtypes = [ctypes.c_void_p]
        dll.tinyasr_file_next.restype = ctypes.c_char_p

        dll.tinyasr_file_free.argtypes = [ctypes.c_void_p]
        dll.tinyasr_file_free.restype = None

    def _load_model(self, model_path):

        error = ctypes.create_string_buffer(512)

        model = self.dll.tinyasr_load_file(
            str(model_path).encode("utf-8"),
            str(VAD_PATH).encode("utf-8"),
            error,
            len(error),
        )

        if not model:
            raise RuntimeError(
                error.value.decode("utf-8", errors="replace")
            )

        return model

    def get_languages(self, language):

        model = self.models[language]
        count = self.dll.tinyasr_lang_count(model)

        return [
            self.dll.tinyasr_lang(model, i).decode("utf-8")
            for i in range(count)
        ]

    def transcribe(self, audio, language="English"):

        model = self.models[language]

        audio = np.asarray(audio, dtype=np.float32)
        audio = np.ascontiguousarray(audio)

        if audio.ndim != 1:
            raise ValueError("Audio must be mono.")

        error = ctypes.create_string_buffer(512)

        lang_code = "en" if language == "English" else "ta"

        session = self.dll.tinyasr_file_new(
            model,
            lang_code.encode("utf-8"),
            0,
            error,
            len(error),
        )

        if not session:
            raise RuntimeError(
                error.value.decode("utf-8", errors="replace")
            )

        try:
            chunk_size = 16000

            for start in range(0, len(audio), chunk_size):
                chunk = audio[start:start + chunk_size]

                self.dll.tinyasr_file_push(
                    session,
                    chunk.ctypes.data_as(
                        ctypes.POINTER(ctypes.c_float)
                    ),
                    len(chunk),
                )

            self.dll.tinyasr_file_finish(session)

            words = []

            while True:
                result = self.dll.tinyasr_file_next(session)

                if not result:
                    break

                events = json.loads(result.decode("utf-8"))

                for event in events:
                    if "text" in event:
                        words.append(event["text"])

            return " ".join(words).strip()

        finally:
            self.dll.tinyasr_file_free(session)

    def close(self):

        for model in self.models.values():
            self.dll.tinyasr_free(model)

        self.models.clear()
