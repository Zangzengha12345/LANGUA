import ctypes
import io
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
import wave
import winsound
from ctypes import wintypes
from pathlib import Path

if __name__ == "__main__" and sys.version_info >= (3, 14):
    raise SystemExit(
        subprocess.call(["py", "-3.13", str(Path(__file__).resolve())])
    )

from piper import PiperVoice
from piper.config import SynthesisConfig

#kell zsidó nyelv, német nyelv, görög nyelv

MODE_LATIN = "Latin"
MODE_LATIN_TO_RUSSIAN = "Latin → Orosz"
MODE_RUSSIAN_TO_LATIN = "Orosz → Latin"
MODE_HUNGARIAN = "Magyar"
MODE_HUNGARIAN_TO_RUSSIAN = "Magyar → Orosz"
MODE_RUSSIAN_TO_HUNGARIAN = "Orosz → Magyar"
MODE_HUNGARIAN_TO_ENGLISH = "Magyar → Angol"
MODE_ENGLISH_TO_HUNGARIAN = "Angol → Magyar"
MODE_HUNGARIAN_TO_KATAKANA = "Magyar → Katakana"
MODE_KATAKANA_TO_HUNGARIAN = "Katakana → Magyar"
MODE_ENGLISH_TO_KATAKANA = "Angol → Katakana"
MODE_KATAKANA_TO_ENGLISH = "Katakana → Angol"

MODES = (
    MODE_HUNGARIAN,
    MODE_HUNGARIAN_TO_RUSSIAN,
    MODE_RUSSIAN_TO_HUNGARIAN,
    MODE_HUNGARIAN_TO_ENGLISH,
    MODE_ENGLISH_TO_HUNGARIAN,
    MODE_HUNGARIAN_TO_KATAKANA,
    MODE_KATAKANA_TO_HUNGARIAN,
    MODE_ENGLISH_TO_KATAKANA,
    MODE_KATAKANA_TO_ENGLISH,
    MODE_LATIN,
    MODE_LATIN_TO_RUSSIAN,
    MODE_RUSSIAN_TO_LATIN,
)

LATIN_KEYS = [
    ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L"],
    ["Z", "X", "C", "V", "B", "N", "M"],
    ["SPACE", "BACKSPACE"],
]

RUSSIAN_KEYS = [
    ["Й", "Ц", "У", "К", "Е", "Н", "Г", "Ш", "Щ", "З", "Х", "Ъ"],
    ["Ф", "Ы", "В", "А", "П", "Р", "О", "Л", "Д", "Ж", "Э"],
    ["Я", "Ч", "С", "М", "И", "Т", "Ь", "Б", "Ю", "Ё"],
    ["SPACE", "BACKSPACE"],
]

HUNGARIAN_KEYS = [
    ["Q", "W", "E", "R", "T", "Z", "U", "I", "O", "P"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L"],
    ["Y", "X", "C", "V", "B", "N", "M"],
    ["Á", "É", "Í", "Ó", "Ö", "Ő", "Ú", "Ü", "Ű"],
    ["CS", "DZ", "DZS", "GY", "LY", "NY", "SZ", "TY", "ZS"],
    ["SPACE", "BACKSPACE"],
]

KATAKANA_KEYS = [
    ["ン", "ワ", "ラ", "ヤ", "マ", "ハ", "ナ", "タ", "サ", "カ", "ア"],
    ["リ", "ミ", "ヒ", "ニ", "チ", "シ", "キ", "イ"],
    ["ル", "ユ", "ム", "フ", "ヌ", "ツ", "ス", "ク", "ウ"],
    ["レ", "メ", "ヘ", "ネ", "テ", "セ", "ケ", "エ"],
    ["ロ", "ヨ", "モ", "ホ", "ノ", "ト", "ソ", "コ", "オ"],
    ["SPACE", "BACKSPACE"],
]

HUNGARIAN_ALPHABET = tuple(
    letter.lower()
    for row in HUNGARIAN_KEYS
    for letter in row
    if letter not in ("SPACE", "BACKSPACE")
)

LATIN_TO_RUSSIAN = {
    "A": "а",
    "B": "б",
    "C": "ц",
    "D": "д",
    "E": "е",
    "F": "ф",
    "G": "г",
    "H": "х",
    "I": "и",
    "J": "ж",
    "K": "к",
    "L": "л",
    "M": "м",
    "N": "н",
    "O": "о",
    "P": "п",
    "Q": "к",
    "R": "р",
    "S": "с",
    "T": "т",
    "U": "у",
    "V": "в",
    "W": "в",
    "X": "х",
    "Y": "й",
    "Z": "з",
}

LATIN_VARIANTS = {
    "E": ("е", "ё"),
    "Y": ("й", "ы"),
}

RUSSIAN_TO_LATIN = {
    "а": "a",
    "б": "b",
    "в": "v",
    "г": "g",
    "д": "d",
    "е": "e",
    "ё": "yo",
    "ж": "zh", #zs
    "з": "z",
    "и": "i",
    "й": "y",
    "к": "k",
    "л": "l",
    "м": "m",
    "н": "n",
    "о": "o",
    "п": "p",
    "р": "r",
    "с": "s",
    "т": "t",
    "у": "u",
    "ф": "f",
    "х": "kh",
    "ц": "ts",
    "ч": "ch",
    "ш": "sh",
    "щ": "shch",
    "ъ": "'",
    "ы": "y",
    "ь": "ʹ", #A szerepe az, hogy lágyítja (palatalizálja) az előtte álló mássalhangzót.
    "э": "e",
    "ю": "yu",
    "я": "ya",
}

HUNGARIAN_TO_RUSSIAN = {
    "a": "а",
    "á": "а",
    "b": "б",
    "c": "ц",
    "cs": "ч",
    "d": "д",
    "dz": "дз",
    "dzs": "дж",
    "e": "э",
    "é": "е",
    "f": "ф",
    "g": "г",
    "gy": "дь",
    "h": "х",
    "i": "и",
    "í": "и",
    "j": "й",
    "k": "к",
    "l": "л",
    "ly": "й",
    "m": "м",
    "n": "н",
    "ny": "еня",
    "o": "о",
    "ó": "о",
    "ö": "ё",
    "ő": "ё",
    "p": "п",
    "q": "к",
    "r": "р",
    "s": "ш",
    "sz": "с",
    "t": "т",
    "ty": "тя",
    "u": "у",
    "ú": "у",
    "ü": "ё",
    "ű": "ё",
    "v": "в",
    "w": "в",
    "x": "икс",
    "y": "й",
    "z": "з",
    "zs": "ж",
}

HUNGARIAN_TO_ENGLISH = {
    "a": "a",
    "á": "a",
    "b": "b",
    "c": "ts",
    "cs": "ch",
    "d": "d",
    "dz": "dz",
    "dzs": "j",
    "e": "e",
    "é": "e",
    "f": "f",
    "g": "g",
    "gy": "dy",
    "h": "h",
    "i": "i",
    "í": "i",
    "j": "y",
    "k": "k",
    "l": "l",
    "ly": "y",
    "m": "m",
    "n": "n",
    "ny": "ny",
    "o": "o",
    "ó": "o",
    "ö": "oe",
    "ő": "oe",
    "p": "p",
    "q": "q",
    "r": "r",
    "s": "sh",
    "sz": "s",
    "t": "t",
    "ty": "ty",
    "u": "u",
    "ú": "u",
    "ü": "ue",
    "ű": "ue",
    "v": "v",
    "w": "w",
    "x": "x",
    "y": "y",
    "z": "z",
    "zs": "zh",
}

RUSSIAN_TO_HUNGARIAN = {
    "а": "a",
    "б": "b",
    "в": "v",
    "г": "g",
    "д": "d",
    "е": "e",
    "ё": "jo",
    "ж": "zs",
    "з": "z",
    "и": "i",
    "й": "j",
    "к": "k",
    "л": "l",
    "м": "m",
    "н": "n",
    "о": "o",
    "п": "p",
    "р": "r",
    "с": "sz",
    "т": "t",
    "у": "u",
    "ф": "f",
    "х": "h",
    "ц": "c",
    "ч": "cs",
    "ш": "s",
    "щ": "s",
    "ъ": "'",
    "ы": "y",
    "ь": "ʹ",
    "э": "e",
    "ю": "ju",
    "я": "ja",
}

ENGLISH_TO_HUNGARIAN = {
    "a": "a",
    "b": "b",
    "c": "c",
    "d": "d",
    "e": "e",
    "f": "f",
    "g": "g",
    "h": "h",
    "i": "i",
    "j": "dzs",
    "k": "k",
    "l": "l",
    "m": "m",
    "n": "n",
    "o": "o",
    "p": "p",
    "q": "q",
    "r": "r",
    "s": "sz",
    "t": "t",
    "u": "u",
    "v": "v",
    "w": "w",
    "x": "x",
    "y": "y",
    "z": "z",
}

HUNGARIAN_SPOKEN_NAMES = {
    "a": "aaaa",
    "á": "aá", #A magyarban hallom az á- nál a hangcsomag problémát e-nek hallom
    "b": "bé",
    "c": "cé",
    "cs": "csé",
    "d": "dé",
    "dz": "dzé",
    "dzs": "dzsé",
    "e": "eeee",
    "é": "éééé",
    "f": "ef",
    "g": "gé",
    "gy": "gyé",
    "h": "há",
    "i": "iiii",
    "í": "íííí",
    "j": "jé",
    "k": "ká",
    "l": "el",
    "ly": "jé",
    "m": "em",
    "n": "en",
    "ny": "eny",
    "o": "oooo",
    "ó": "óóóó",
    "ö": "öööö",
    "ő": "őőőő",
    "p": "pé",
    "q": "kú",
    "r": "er",
    "s": "es",
    "sz": "esz",
    "t": "té",
    "ty": "tyé",
    "u": "uuuu",
    "ú": "úúúú",
    "ü": "üüüü",
    "ű": "űűűű",
    "v": "vé",
    "w": "dupla vé",
    "x": "iksz",
    "y": "ipszilon",
    "z": "zé",
    "zs": "zsé",
}

RUSSIAN_SEQUENCE_SPOKEN_NAMES = {
    "дз": "дэ зэ",
    "дж": "дэ жэ",
    "дь": "дэ мягкий знак",
    "нь": "эн мягкий знак",
    "ть": "тэ мягкий знак",
    "кс": "ка эс",
}
RUSSIAN_TEXT_SPEECH = {
    "й": (("и краткое", "ru"), ("rövid i", "hu"), ("short i", "en")),
    "дь": (("дэ мягкий знак", "ru"), ("dé lágy jel", "hu"), ("de soft sign", "en")),
    "еня": (("еня", "ru"), ("enya", "hu"), ("en-ya", "en")),
    "тя": (("тя", "ru"), ("tya", "hu"), ("tya", "en")),
    "икс": (("икс", "ru"), ("iksz", "hu"), ("ex", "en")),
}
LATIN_SPOKEN_NAMES = {
    "a": "ay",
    "b": "bee",
    "c": "cee",
    "d": "dee",
    "e": "ee",
    "f": "ef",
    "g": "jee",
    "h": "aitch",
    "i": "eye",
    "j": "jay",
    "k": "kay",
    "l": "el",
    "m": "em",
    "n": "en",
    "o": "oh",
    "p": "pee",
    "q": "cue",
    "r": "ar",
    "s": "ess",
    "t": "tee",
    "u": "you",
    "v": "vee",
    "w": "double you",
    "x": "ex",
    "y": "why",
    "z": "zee",
}

RUSSIAN_SPOKEN_NAMES = {
    "а": "а",
    "б": "бэ",
    "в": "вэ",
    "г": "гэ",
    "д": "дэ",
    "е": "е",
    "ё": "ё",
    "ж": "жэ",
    "з": "зэ",
    "и": "и",
    "й": "и краткое",
    "к": "ка",
    "л": "эль",
    "м": "эм",
    "н": "эн",
    "о": "о",
    "п": "пэ",
    "р": "эр",
    "с": "эс",
    "т": "т",
    "у": "у",
    "ф": "эф",
    "х": "ха",
    "ц": "цэ",
    "ч": "че",
    "ш": "ша",
    "щ": "ща",
    "ъ": "твердый знак",
    "ы": "ы",
    "ь": "мягкий знак",
    "э": "э",
    "ю": "ю",
    "я": "я",
}

RUSSIAN_ADDITIONAL_SPEECH = {
    "й": (("i kratkoye", "en"), ("rövid i", "hu"), ("short i", "en")),
    "ъ": (("tvyordyy znak", "en"), ("kemény jel", "hu"), ("hard sign", "en")),
    "ь": (("myagkiy znak", "en"), ("lágy jel", "hu"), ("soft sign", "en")),
}

KATAKANA_TO_ENGLISH = {
    "ン": "n/m",
    "ワ": "wa",
    "ラ": "ra",
    "ヤ": "ya",
    "マ": "ma",
    "ハ": "ha",
    "ナ": "na",
    "タ": "ta",
    "サ": "sa",
    "カ": "ka",
    "ア": "a",
    "リ": "ri",
    "ミ": "mi",
    "ヒ": "hi",
    "ニ": "ni",
    "チ": "chi",
    "シ": "shi",
    "キ": "ki",
    "イ": "i",
    "ル": "ru",
    "ユ": "yu",
    "ム": "mu",
    "フ": "fu",
    "ヌ": "nu",
    "ツ": "tsu",
    "ス": "su",
    "ク": "ku",
    "ウ": "u",
    "レ": "re",
    "メ": "me",
    "ヘ": "he",
    "ネ": "ne",
    "テ": "te",
    "セ": "se",
    "ケ": "ke",
    "エ": "e",
    "ロ": "ro",
    "ヨ": "yo",
    "モ": "mo",
    "ホ": "ho",
    "ノ": "no",
    "ト": "to",
    "ソ": "so",
    "コ": "ko",
    "オ": "o",
}

KATAKANA_TO_HUNGARIAN = {
    "ン": "n/m",
    "ワ": "va",
    "ラ": "ra",
    "ヤ": "ja",
    "マ": "ma",
    "ハ": "ha",
    "ナ": "na",
    "タ": "ta",
    "サ": "sa",
    "カ": "ka",
    "ア": "a",
    "リ": "ri",
    "ミ": "mi",
    "ヒ": "hi",
    "ニ": "ni",
    "チ": "csi",
    "シ": "si",
    "キ": "ki",
    "イ": "i",
    "ル": "ru",
    "ユ": "ju",
    "ム": "mu",
    "フ": "fu",
    "ヌ": "nu",
    "ツ": "cu",
    "ス": "szu",
    "ク": "ku",
    "ウ": "u",
    "レ": "re",
    "メ": "me",
    "ヘ": "he",
    "ネ": "ne",
    "テ": "te",
    "セ": "sze",
    "ケ": "ke",
    "エ": "e",
    "ロ": "ro",
    "ヨ": "jo",
    "モ": "mo",
    "ホ": "ho",
    "ノ": "no",
    "ト": "to",
    "ソ": "szo",
    "コ": "ko",
    "オ": "o",
}

HUNGARIAN_TO_KATAKANA = {
    "a": "ア",
    "á": "アア",
    "b": "ヘエ",
    "c": "ツエ",
    "cs": "チエ",
    "d": "テエ",
    "dz": "ツエ",
    "dzs": "チエ",
    "e": "エ",
    "é": "エエ",
    "f": "エフ",
    "g": "ケエ",
    "gy": "チエ",
    "h": "ハア",
    "i": "イ",
    "í": "イイ",
    "j": "イエ",
    "k": "カア",
    "l": "エル",
    "ly": "イエ",
    "m": "エム",
    "n": "エン",
    "ny": "エニ",
    "o": "オ",
    "ó": "オオ",
    "ö": "エ",
    "ő": "エエ",
    "p": "ヘエ",
    "q": "クウ",
    "r": "エル",
    "s": "エス",
    "sz": "エス",
    "t": "テエ",
    "ty": "チエ",
    "u": "ウ",
    "ú": "ウウ",
    "ü": "ユ",
    "ű": "ユウ",
    "v": "ウエ",
    "w": "ワ",
    "x": "イクス",
    "y": "イシロン",
    "z": "セエ",
    "zs": "シエ",
}

ENGLISH_TO_KATAKANA = {
    "a": "エイ",
    "b": "ヒイ",
    "c": "シイ",
    "d": "テイ",
    "e": "イイ",
    "f": "エフ",
    "g": "シエイ",
    "h": "エイチ",
    "i": "アイ",
    "j": "シエイ",
    "k": "ケイ",
    "l": "エル",
    "m": "エム",
    "n": "エン",
    "o": "オウ",
    "p": "ヘイ",
    "q": "キユウ",
    "r": "アル",
    "s": "エス",
    "t": "テイ",
    "u": "ユウ",
    "v": "ウイ",
    "w": "タフルユウ",
    "x": "エクス",
    "y": "ワイ",
    "z": "セイ",
}

HUNGARIAN_OUTPUT_SPOKEN_NAMES = {
    "'": "kemény jel",
    "ʹ": "lágy jel",
}

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004

VOICE_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "LANGUA" / "voices"
KOKORO_MODEL_PATH = VOICE_DIR / "kokoro-v1.0.onnx"
KOKORO_VOICE_PATH = VOICE_DIR / "voices-v1.0.bin"
KOKORO_JAPANESE_VOICE = "jf_alpha"
VOICE_MODELS = {
    "hu": VOICE_DIR / "hu_HU-anna-medium.onnx",
    "ru": VOICE_DIR / "ru_RU-irina-medium.onnx",
    "en": VOICE_DIR / "en_US-lessac-medium.onnx",
}


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class INPUTUNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]


class INPUT(ctypes.Structure):
    _anonymous_ = ("union",)
    _fields_ = [("type", wintypes.DWORD), ("union", INPUTUNION)]


class OfflineSpeech:
    def __init__(self):
        self.jobs = queue.Queue()
        self.errors = queue.Queue()
        self.worker = threading.Thread(target=self._run, daemon=True)
        self.worker.start()

    def speak(self, text, voice):
        if text:
            self.jobs.put((text, voice))

    def close(self):
        self.jobs.put(None)

    def _run(self):
        voices = {}
        kokoro = None
        failed_voices = set()
        synthesis_config = SynthesisConfig(length_scale=1.2)

        while True:
            job = self.jobs.get()
            if job is None:
                self.jobs.task_done()
                return

            text, voice_name = job
            try:
                if voice_name in failed_voices:
                    continue

                if voice_name == "ja":
                    if kokoro is None:
                        for model_path in (KOKORO_MODEL_PATH, KOKORO_VOICE_PATH):
                            if not model_path.is_file():
                                raise FileNotFoundError(
                                    f"Hiányzó Kokoro japán hangfájl: {model_path}"
                                )
                        from kokoro_onnx import Kokoro

                        kokoro = Kokoro(
                            str(KOKORO_MODEL_PATH),
                            str(KOKORO_VOICE_PATH),
                        )

                    samples, sample_rate = kokoro.create(
                        text,
                        voice=KOKORO_JAPANESE_VOICE,
                        speed=0.85,
                        lang="ja",
                    )
                    audio_frames = (
                        (samples * 32767)
                        .clip(-32768, 32767)
                        .astype("<i2")
                        .tobytes()
                    )
                    channels = 1
                    sample_width = 2
                else:
                    if voice_name not in voices:
                        model_path = VOICE_MODELS[voice_name]
                        if not model_path.is_file():
                            raise FileNotFoundError(
                                f"Hiányzó Piper hangmodell: {model_path}"
                            )
                        voices[voice_name] = PiperVoice.load(str(model_path))

                    chunks = list(
                        voices[voice_name].synthesize(
                            text,
                            syn_config=synthesis_config,
                        )
                    )
                    if not chunks:
                        self.errors.put(f"Nem készült hang ehhez: {text}")
                        continue

                    audio_frames = b"".join(
                        chunk.audio_int16_bytes for chunk in chunks
                    )
                    channels = chunks[0].sample_channels
                    sample_width = chunks[0].sample_width
                    sample_rate = chunks[0].sample_rate

                audio = io.BytesIO()
                with wave.open(audio, "wb") as output:
                    output.setnchannels(channels)
                    output.setsampwidth(sample_width)
                    output.setframerate(sample_rate)
                    output.writeframes(audio_frames)

                winsound.PlaySound(audio.getvalue(), winsound.SND_MEMORY)
            except Exception as error:
                failed_voices.add(voice_name)
                self.errors.put(str(error))
            finally:
                self.jobs.task_done()


class VirtualKeyboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Virtuális billentyűzet")
        self.root.attributes("-topmost", True)
        self.root.resizable(False, False)

        self.mode = tk.StringVar(value=MODE_HUNGARIAN)
        self.pressed_key = None
        self.press_job = None
        self.variant_popup = None
        self.user32 = None
        self.target_hwnd = None

        if sys.platform == "win32":
            self.user32 = ctypes.WinDLL("user32", use_last_error=True)
            self.user32.SendInput.argtypes = [
                wintypes.UINT,
                ctypes.POINTER(INPUT),
                ctypes.c_int,
            ]
            self.user32.SendInput.restype = wintypes.UINT
            self.user32.GetForegroundWindow.restype = wintypes.HWND
            self.user32.GetWindowThreadProcessId.argtypes = [
                wintypes.HWND,
                ctypes.POINTER(wintypes.DWORD),
            ]
            self.user32.GetWindowThreadProcessId.restype = wintypes.DWORD
            self.user32.IsWindow.argtypes = [wintypes.HWND]
            self.user32.IsWindow.restype = wintypes.BOOL
            self.user32.SetForegroundWindow.argtypes = [wintypes.HWND]
            self.user32.SetForegroundWindow.restype = wintypes.BOOL

        self.control_frame = tk.Frame(root, bg="#34495e", padx=6, pady=6)
        self.control_frame.pack(fill=tk.X, side=tk.BOTTOM)

        tk.Label(
            self.control_frame,
            text="Mód:",
            font=("Arial", 10, "bold"),
            bg="#34495e",
            fg="white",
        ).pack(side=tk.LEFT, padx=(0, 4))
        mode_menu = tk.OptionMenu(
            self.control_frame,
            self.mode,
            *MODES,
            command=self.change_mode,
        )
        mode_menu.config(font=("Arial", 10, "bold"), padx=5)
        mode_menu.pack(side=tk.LEFT, padx=3)

        self.status_label = tk.Label(
            self.control_frame,
            text="Először kattints a szövegmezőbe",
            font=("Arial", 9),
            bg="#34495e",
            fg="white",
        )
        self.status_label.pack(side=tk.RIGHT, padx=8)
        self.speech = OfflineSpeech()
        self.root.after(200, self.check_speech_errors)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self.keyboard_frame = tk.Frame(root, bg="#2c3e50", padx=10, pady=10)
        self.keyboard_frame.pack()
        self.root.bind_all("<ButtonRelease-1>", self.on_global_release, add="+")

        self.create_keys()
        self.set_no_activate(self.root)
        if self.user32 is not None:
            self.root.after(25, self.remember_target_window)

    def set_no_activate(self, window):
        if self.user32 is None:
            return

        self.user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
        self.user32.GetAncestor.restype = wintypes.HWND
        hwnd = self.user32.GetAncestor(window.winfo_id(), 2)

        get_long = getattr(self.user32, "GetWindowLongPtrW", self.user32.GetWindowLongW)
        set_long = getattr(self.user32, "SetWindowLongPtrW", self.user32.SetWindowLongW)
        get_long.argtypes = [wintypes.HWND, ctypes.c_int]
        get_long.restype = ctypes.c_ssize_t
        set_long.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
        set_long.restype = ctypes.c_ssize_t

        ex_style = get_long(hwnd, -20)
        set_long(hwnd, -20, ex_style | 0x08000000)

        self.user32.SetWindowPos.argtypes = [
            wintypes.HWND,
            wintypes.HWND,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            wintypes.UINT,
        ]
        self.user32.SetWindowPos.restype = wintypes.BOOL
        if not self.user32.SetWindowPos(
            hwnd, None, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0004 | 0x0010 | 0x0020
        ):
            raise ctypes.WinError(ctypes.get_last_error())

    def remember_target_window(self):
        hwnd = self.user32.GetForegroundWindow()
        if hwnd:
            process_id = wintypes.DWORD()
            self.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(process_id))
            if process_id.value != os.getpid() and hwnd != self.target_hwnd:
                self.target_hwnd = hwnd
                self.status_label.config(text="Célablak készen áll")

        self.root.after(25, self.remember_target_window)

    def check_speech_errors(self):
        while True:
            try:
                error = self.speech.errors.get_nowait()
            except queue.Empty:
                break
            self.status_label.config(text=f"Felolvasási hiba: {error[:40]}")

        self.root.after(200, self.check_speech_errors)

    def close(self):
        self.speech.close()
        self.root.destroy()

    def restore_target_focus(self):
        if self.user32 is None:
            raise RuntimeError("Ez a virtuális billentyűzet Windows rendszeren használható.")
        if self.target_hwnd is None:
            self.status_label.config(text="Először kattints a szövegmezőbe")
            return False
        if not self.user32.IsWindow(self.target_hwnd):
            self.target_hwnd = None
            self.status_label.config(text="Kattints újra a szövegmezőbe")
            return False

        if self.user32.GetForegroundWindow() != self.target_hwnd:
            if not self.user32.SetForegroundWindow(self.target_hwnd):
                self.status_label.config(text="Nem sikerült visszaadni a fókuszt")
                return False
        return True

    @staticmethod
    def key_input(virtual_key=0, scan_code=0, flags=0):
        event = INPUT()
        event.type = INPUT_KEYBOARD
        event.ki = KEYBDINPUT(virtual_key, scan_code, flags, 0, 0)
        return event

    def send_input_events(self, events):
        event_array = (INPUT * len(events))(*events)
        sent = self.user32.SendInput(
            len(event_array), event_array, ctypes.sizeof(INPUT)
        )
        if sent != len(event_array):
            raise ctypes.WinError(ctypes.get_last_error())

    def send_unicode_text(self, text):
        encoded = text.encode("utf-16-le")
        code_units = [
            encoded[index] | (encoded[index + 1] << 8)
            for index in range(0, len(encoded), 2)
        ]
        events = []
        for code_unit in code_units:
            events.append(self.key_input(scan_code=code_unit, flags=KEYEVENTF_UNICODE))
            events.append(
                self.key_input(
                    scan_code=code_unit,
                    flags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP,
                )
            )
        self.send_input_events(events)

    def send_virtual_key(self, virtual_key):
        self.send_input_events(
            [
                self.key_input(virtual_key=virtual_key),
                self.key_input(virtual_key=virtual_key, flags=KEYEVENTF_KEYUP),
            ]
        )

    def create_keys(self):
        for widget in self.keyboard_frame.winfo_children():
            widget.destroy()

        mode = self.mode.get()
        if mode in (MODE_RUSSIAN_TO_LATIN, MODE_RUSSIAN_TO_HUNGARIAN):
            layout = RUSSIAN_KEYS
        elif mode in (MODE_KATAKANA_TO_HUNGARIAN, MODE_KATAKANA_TO_ENGLISH):
            layout = KATAKANA_KEYS
        elif mode in (
            MODE_HUNGARIAN,
            MODE_HUNGARIAN_TO_RUSSIAN,
            MODE_HUNGARIAN_TO_ENGLISH,
            MODE_HUNGARIAN_TO_KATAKANA,
        ):
            layout = HUNGARIAN_KEYS
        else:
            layout = LATIN_KEYS

        for row in layout:
            row_frame = tk.Frame(self.keyboard_frame, bg="#2c3e50")
            row_frame.pack(side=tk.TOP, pady=4)
            for key in row:
                if key == "SPACE":
                    label, width, color = "SZÓKÖZ", 25, "#bdc3c7"
                elif key == "BACKSPACE":
                    label, width, color = "TÖRLÉS ⌫", 12, "#e67e22"
                else:
                    label, width, color = key, max(5, len(key) + 2), "#ecf0f1"

                button = tk.Button(
                    row_frame,
                    text=label,
                    width=width,
                    height=2,
                    font=("Arial", 12, "bold"),
                    bg=color,
                    fg="white" if key == "BACKSPACE" else "black",
                    command=lambda value=key: self.on_key_click(value),
                )
                button.bind(
                    "<ButtonPress-1>",
                    lambda event, value=key: self.on_key_press(event, value),
                )
                button.pack(side=tk.LEFT, padx=3)

    def change_mode(self, *_args):
        self.close_variant_popup()
        self.cancel_press()
        self.create_keys()

    def on_key_press(self, event, key):
        if self.mode.get() != MODE_LATIN or key not in LATIN_TO_RUSSIAN:
            return

        self.close_variant_popup()
        self.cancel_press()
        self.pressed_key = key
        self.press_job = self.root.after(10, self.show_variants, event.widget, key)

    def on_global_release(self, _event):
        self.cancel_press()

    def cancel_press(self):
        if self.press_job is not None:
            self.root.after_cancel(self.press_job)
            self.press_job = None
        self.pressed_key = None

    def show_variants(self, button, key):
        self.press_job = None
        if self.pressed_key != key:
            return

        choices = LATIN_VARIANTS.get(key, (LATIN_TO_RUSSIAN[key],))
        popup = tk.Toplevel(self.root)
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)
        popup.configure(bg="#2c3e50")
        options_frame = tk.Frame(popup, bg="#2c3e50", padx=4, pady=4)
        options_frame.pack()

        for char in choices:
            tk.Button(
                options_frame,
                text=char,
                width=4,
                height=2,
                font=("Arial", 16, "bold"),
                bg="#2ecc71",
                command=lambda value=char: self.choose_variant(value),
            ).pack(side=tk.LEFT, padx=2)

        popup.update_idletasks()
        x = button.winfo_rootx() + (button.winfo_width() - popup.winfo_width()) // 2
        y = button.winfo_rooty() - popup.winfo_height() - 4
        if y < 0:
            y = button.winfo_rooty() + button.winfo_height() + 4
        popup.geometry(f"+{x}+{y}")
        self.variant_popup = popup
        self.set_no_activate(popup)

    def choose_variant(self, char):
        self.type_text(char)
        self.close_variant_popup()
        self.cancel_press()

    def close_variant_popup(self):
        if self.variant_popup is not None:
            self.variant_popup.destroy()
            self.variant_popup = None

    def on_key_click(self, key):
        if self.pressed_key == key:
            if self.press_job is not None:
                self.root.after_cancel(self.press_job)
                self.press_job = None
            if self.variant_popup is not None:
                self.pressed_key = None
                return

        self.cancel_press()
        if key == "SPACE":
            self.type_text(" ", spoken_text="szóköz", voice="hu")
        elif key == "BACKSPACE":
            if self.restore_target_focus():
                self.send_virtual_key(0x08)
            self.speech.speak("törlés", "hu")
        elif self.mode.get() == MODE_HUNGARIAN:
            letter = key.lower()
            self.type_text(
                letter,
                spoken_text=HUNGARIAN_SPOKEN_NAMES[letter],
                voice="hu",
            )
        elif self.mode.get() == MODE_HUNGARIAN_TO_RUSSIAN:
            letter = key.lower()
            russian_text = HUNGARIAN_TO_RUSSIAN[letter]
            self.type_text(
                russian_text,
                spoken_text=HUNGARIAN_SPOKEN_NAMES[letter],
                voice="hu",
            )
            self.speak_russian_text(russian_text, source_letter=letter)
        elif self.mode.get() == MODE_RUSSIAN_TO_HUNGARIAN:
            letter = key.lower()
            hungarian_text = RUSSIAN_TO_HUNGARIAN[letter]
            self.type_text(
                hungarian_text,
                spoken_text=RUSSIAN_SPOKEN_NAMES[letter],
                voice="ru",
            )
            self.speak_hungarian_text(hungarian_text)
        elif self.mode.get() == MODE_HUNGARIAN_TO_ENGLISH:
            letter = key.lower()
            english_text = HUNGARIAN_TO_ENGLISH[letter]
            self.type_text(
                english_text,
                spoken_text=HUNGARIAN_SPOKEN_NAMES[letter],
                voice="hu",
            )
            self.speak_english_text(english_text)
        elif self.mode.get() == MODE_ENGLISH_TO_HUNGARIAN:
            letter = key.lower()
            hungarian_text = ENGLISH_TO_HUNGARIAN[letter]
            self.type_text(
                hungarian_text,
                spoken_text=LATIN_SPOKEN_NAMES[letter],
                voice="en",
            )
            self.speak_hungarian_text(hungarian_text)
        elif self.mode.get() == MODE_HUNGARIAN_TO_KATAKANA:
            letter = key.lower()
            katakana_text = HUNGARIAN_TO_KATAKANA[letter]
            self.type_text(
                katakana_text,
                spoken_text=HUNGARIAN_SPOKEN_NAMES[letter],
                voice="hu",
            )
            self.speech.speak(katakana_text, "ja")
        elif self.mode.get() == MODE_KATAKANA_TO_HUNGARIAN:
            hungarian_text = KATAKANA_TO_HUNGARIAN[key]
            self.type_text(
                hungarian_text,
                spoken_text=key,
                voice="ja",
            )
            spoken_hungarian = "en vagy em" if key == "ン" else hungarian_text
            self.speech.speak(spoken_hungarian, "hu")
        elif self.mode.get() == MODE_ENGLISH_TO_KATAKANA:
            letter = key.lower()
            katakana_text = ENGLISH_TO_KATAKANA[letter]
            self.type_text(
                katakana_text,
                spoken_text=LATIN_SPOKEN_NAMES[letter],
                voice="en",
            )
            self.speech.speak(katakana_text, "ja")
        elif self.mode.get() == MODE_KATAKANA_TO_ENGLISH:
            english_text = KATAKANA_TO_ENGLISH[key]
            self.type_text(
                english_text,
                spoken_text=key,
                voice="ja",
            )
            spoken_english = "en or em" if key == "ン" else english_text
            self.speech.speak(spoken_english, "en")
        elif self.mode.get() == MODE_LATIN:
            self.type_text(
                key.lower(),
                spoken_text=LATIN_SPOKEN_NAMES[key.lower()],
                voice="en",
            )
        elif self.mode.get() == MODE_LATIN_TO_RUSSIAN:
            russian_char = LATIN_TO_RUSSIAN[key]
            self.type_text(
                russian_char,
                spoken_text=LATIN_SPOKEN_NAMES[key.lower()],
                voice="en",
            )
            self.speech.speak(RUSSIAN_SPOKEN_NAMES[russian_char], "ru")
            self.speak_russian_details(russian_char)
        else:
            russian_key = key.lower()
            latin_text = RUSSIAN_TO_LATIN[russian_key]
            self.type_text(
                latin_text,
                spoken_text=RUSSIAN_SPOKEN_NAMES[russian_key],
                voice="ru",
            )
            if latin_text.isascii() and latin_text.isalpha():
                self.speech.speak(latin_text, "en")
            self.speak_russian_details(russian_key)

    def speak_russian_text(self, text, source_letter=None):
        if source_letter == "q":
            self.speech.speak("ку", "ru")
            return

        localized_speech = RUSSIAN_TEXT_SPEECH.get(text)
        if localized_speech is not None:
            for phrase, voice in localized_speech:
                self.speech.speak(phrase, voice)
            return

        phrase = RUSSIAN_SEQUENCE_SPOKEN_NAMES.get(text)
        if phrase is not None:
            self.speech.speak(phrase, "ru")
            return

        for letter in text:
            self.speech.speak(
                RUSSIAN_SPOKEN_NAMES.get(letter, letter),
                "ru",
            )

    def speak_hungarian_text(self, text):
        phrase = HUNGARIAN_OUTPUT_SPOKEN_NAMES.get(text)
        if phrase is not None:
            self.speech.speak(phrase, "hu")
            return

        remaining = text.lower()
        letters = sorted(HUNGARIAN_SPOKEN_NAMES, key=len, reverse=True)
        while remaining:
            letter = next(
                (candidate for candidate in letters if remaining.startswith(candidate)),
                remaining[0],
            )
            self.speech.speak(
                HUNGARIAN_SPOKEN_NAMES.get(letter, letter),
                "hu",
            )
            remaining = remaining[len(letter):]

    def speak_english_text(self, text):
        for letter in text.lower():
            if letter in LATIN_SPOKEN_NAMES:
                self.speech.speak(LATIN_SPOKEN_NAMES[letter], "en")
            else:
                self.speech.speak(letter, "en")

    def speak_russian_details(self, russian_char):
        for phrase, voice in RUSSIAN_ADDITIONAL_SPEECH.get(russian_char, ()):
            self.speech.speak(phrase, voice)

    def type_text(self, text, spoken_text=None, voice=None):
        if not text:
            return

        if self.restore_target_focus():
            self.send_unicode_text(text)

        if spoken_text is None:
            spoken_text = text
        if voice is None:
            if text == " ":
                spoken_text = "szóköz"
                voice = "hu"
            elif any("\u0400" <= char <= "\u04ff" for char in text):
                voice = "ru"
                if len(text) == 1:
                    spoken_text = RUSSIAN_SPOKEN_NAMES.get(text.lower(), spoken_text)
            else:
                voice = "en"
                if len(text) == 1:
                    spoken_text = LATIN_SPOKEN_NAMES.get(text.lower(), spoken_text)
        self.speech.speak(spoken_text, voice)


if __name__ == "__main__":
    root = tk.Tk()
    app = VirtualKeyboard(root)
    root.mainloop()
