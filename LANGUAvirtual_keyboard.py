import ctypes
import io
import json
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
import urllib.error
import urllib.parse
import urllib.request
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
MODE_HUNGARIAN_TO_CHINESE = "Magyar → Kínai (Zhuyin)"
MODE_CHINESE_TO_HUNGARIAN = "Kínai → Magyar"
MODE_ENGLISH_TO_CHINESE = "Angol → Kínai"
MODE_CHINESE_TO_ENGLISH = "Kínai → Angol"
MODE_RUSSIAN_TO_CHINESE = "Orosz → Kínai"
MODE_CHINESE_TO_RUSSIAN = "Kínai → Orosz"
MODE_UKRAINIAN_TO_RUSSIAN = "Ukrán → Orosz"
MODE_RUSSIAN_TO_UKRAINIAN = "Orosz → Ukrán"
MODE_UKRAINIAN_TO_ENGLISH = "Ukrán → Angol"
MODE_ENGLISH_TO_UKRAINIAN = "Angol → Ukrán"
MODE_UKRAINIAN_TO_KATAKANA = "Ukrán → Katakana"
MODE_KATAKANA_TO_UKRAINIAN = "Katakana → Ukrán"
MODE_UKRAINIAN_TO_CHINESE = "Ukrán → Kínai (Zhuyin)"
MODE_CHINESE_TO_UKRAINIAN = "Kínai → Ukrán"
MODE_HUNGARIAN_TO_UKRAINIAN = "Magyar → Ukrán"
MODE_UKRAINIAN_TO_HUNGARIAN = "Ukrán → Magyar"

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
    MODE_HUNGARIAN_TO_CHINESE,
    MODE_CHINESE_TO_HUNGARIAN,
    MODE_ENGLISH_TO_CHINESE,
    MODE_CHINESE_TO_ENGLISH,
    MODE_RUSSIAN_TO_CHINESE,
    MODE_CHINESE_TO_RUSSIAN,
    MODE_UKRAINIAN_TO_RUSSIAN,
    MODE_RUSSIAN_TO_UKRAINIAN,
    MODE_UKRAINIAN_TO_ENGLISH,
    MODE_ENGLISH_TO_UKRAINIAN,
    MODE_UKRAINIAN_TO_KATAKANA,
    MODE_KATAKANA_TO_UKRAINIAN,
    MODE_UKRAINIAN_TO_CHINESE,
    MODE_CHINESE_TO_UKRAINIAN,
    MODE_HUNGARIAN_TO_UKRAINIAN,
    MODE_UKRAINIAN_TO_HUNGARIAN,
    MODE_LATIN,
    MODE_LATIN_TO_RUSSIAN,
    MODE_RUSSIAN_TO_LATIN,
)

JAPANESE_SPEECH_MODES = (
    MODE_HUNGARIAN_TO_KATAKANA,
    MODE_KATAKANA_TO_HUNGARIAN,
    MODE_ENGLISH_TO_KATAKANA,
    MODE_KATAKANA_TO_ENGLISH,
    MODE_UKRAINIAN_TO_KATAKANA,
    MODE_KATAKANA_TO_UKRAINIAN,
)

CHINESE_SPEECH_MODES = (
    MODE_HUNGARIAN_TO_CHINESE,
    MODE_CHINESE_TO_HUNGARIAN,
    MODE_ENGLISH_TO_CHINESE,
    MODE_CHINESE_TO_ENGLISH,
    MODE_RUSSIAN_TO_CHINESE,
    MODE_CHINESE_TO_RUSSIAN,
    MODE_UKRAINIAN_TO_CHINESE,
    MODE_CHINESE_TO_UKRAINIAN,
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
    ["ン", "ワ", "ヲ", "ラ", "ヤ", "マ", "ハ", "ナ", "タ", "サ", "カ", "ア"],
    ["リ", "ミ", "ヒ", "ニ", "チ", "シ", "キ", "イ"],
    ["ル", "ユ", "ム", "フ", "ヌ", "ツ", "ス", "ク", "ウ"],
    ["レ", "メ", "ヘ", "ネ", "テ", "セ", "ケ", "エ"],
    ["ロ", "ヨ", "モ", "ホ", "ノ", "ト", "ソ", "コ", "オ"],
    ["SPACE", "BACKSPACE"],
]

ZHUYIN_KEYS = [
    ["ㄅ", "ㄆ", "ㄇ", "ㄈ", "ㄉ", "ㄊ", "ㄋ", "ㄌ"],
    ["ㄍ", "ㄎ", "ㄏ", "ㄐ", "ㄑ", "ㄒ"],
    ["ㄓ", "ㄔ", "ㄕ", "ㄖ", "ㄗ", "ㄘ", "ㄙ"],
    ["ㄚ", "ㄛ", "ㄜ", "ㄝ", "ㄞ", "ㄟ", "ㄠ", "ㄡ"],
    ["ㄢ", "ㄣ", "ㄤ", "ㄥ", "ㄦ", "ㄧ", "ㄨ", "ㄩ"],
    ["SPACE", "BACKSPACE"],
]

UKRAINIAN_KEYS = [
    ["Й", "Ц", "У", "К", "Е", "Н", "Г", "Ш", "Щ", "З", "Х", "Ї"],
    ["Ф", "І", "В", "А", "П", "Р", "О", "Л", "Д", "Ж", "Є"],
    ["Я", "Ч", "С", "М", "И", "Т", "Ь", "Б", "Ю", "Ґ"],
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

# Hepburn-style readings from katakana japan karakterek.txt.
KATAKANA_TO_ENGLISH = {
    "ア": "a",
    "イ": "i",
    "ウ": "u",
    "エ": "e",
    "オ": "o",
    "カ": "ka",
    "キ": "ki",
    "ク": "ku",
    "ケ": "ke",
    "コ": "ko",
    "サ": "sa",
    "シ": "shi",
    "ス": "su",
    "セ": "se",
    "ソ": "so",
    "タ": "ta",
    "チ": "chi",
    "ツ": "tsu",
    "テ": "te",
    "ト": "to",
    "ナ": "na",
    "ニ": "ni",
    "ヌ": "nu",
    "ネ": "ne",
    "ノ": "no",
    "ハ": "ha",
    "ヒ": "hi",
    "フ": "fu",
    "ヘ": "he",
    "ホ": "ho",
    "マ": "ma",
    "ミ": "mi",
    "ム": "mu",
    "メ": "me",
    "モ": "mo",
    "ヤ": "ya",
    "ユ": "yu",
    "ヨ": "yo",
    "ラ": "ra",
    "リ": "ri",
    "ル": "ru",
    "レ": "re",
    "ロ": "ro",
    "ワ": "wa",
    "ヲ": "o",
    "ン": "n",
}

KATAKANA_TO_HUNGARIAN = {
    "ア": "a",
    "イ": "i",
    "ウ": "u",
    "エ": "e",
    "オ": "o",
    "カ": "ka",
    "キ": "ki",
    "ク": "ku",
    "ケ": "ke",
    "コ": "ko",
    "サ": "sza",
    "シ": "si",
    "ス": "szu",
    "セ": "sze",
    "ソ": "szo",
    "タ": "ta",
    "チ": "csi",
    "ツ": "cu",
    "テ": "te",
    "ト": "to",
    "ナ": "na",
    "ニ": "ni",
    "ヌ": "nu",
    "ネ": "ne",
    "ノ": "no",
    "ハ": "ha",
    "ヒ": "hi",
    "フ": "fu",
    "ヘ": "he",
    "ホ": "ho",
    "マ": "ma",
    "ミ": "mi",
    "ム": "mu",
    "メ": "me",
    "モ": "mo",
    "ヤ": "ja",
    "ユ": "ju",
    "ヨ": "jo",
    "ラ": "ra",
    "リ": "ri",
    "ル": "ru",
    "レ": "re",
    "ロ": "ro",
    "ワ": "va",
    "ヲ": "o",
    "ン": "n",
}

# Katakana approximations of the Hungarian letter names spoken by the UI.
HUNGARIAN_TO_KATAKANA = {
    "a": "ア",
    "á": "アー",
    "b": "ベー",
    "c": "ツェー",
    "cs": "チェー",
    "d": "デー",
    "dz": "ヅェー",
    "dzs": "ジェー",
    "e": "エ",
    "é": "エー",
    "f": "エフ",
    "g": "ゲー",
    "gy": "ギェー",
    "h": "ハー",
    "i": "イ",
    "í": "イー",
    "j": "イェー",
    "k": "カー",
    "l": "エル",
    "ly": "イェー",
    "m": "エム",
    "n": "エヌ",
    "ny": "エニ",
    "o": "オ",
    "ó": "オー",
    "ö": "エ",
    "ő": "エー",
    "p": "ペー",
    "q": "クー",
    "r": "エル",
    "s": "エシ",
    "sz": "エス",
    "t": "テー",
    "ty": "ティェー",
    "u": "ウ",
    "ú": "ウー", # PROBLEM WITH JAPANASE SPEECH 
    "ü": "ユ",
    "ű": "ユー",
    "v": "ヴェー",
    "w": "ドゥプラヴェー",
    "x": "イクス",
    "y": "イプシロン",
    "z": "ゼー",
    "zs": "ジェー",
}

# Japanese katakana spellings of English letter names (not letter sounds in words).
ENGLISH_TO_KATAKANA = {
    "a": "エイ",
    "b": "ビー",
    "c": "シー",
    "d": "ディー",
    "e": "イー",
    "f": "エフ",
    "g": "ジー",
    "h": "エイチ",
    "i": "アイ",
    "j": "ジェイ",
    "k": "ケイ",
    "l": "エル",
    "m": "エム",
    "n": "エヌ",
    "o": "オー",
    "p": "ピー",
    "q": "キュー",
    "r": "アール",
    "s": "エス",
    "t": "ティー",
    "u": "ユー",
    "v": "ヴィー",
    "w": "ダブリュー",
    "x": "エックス",
    "y": "ワイ",
    "z": "ズィー",
}

# Approximate Zhuyin sounds using each target language's spelling conventions.
ZHUYIN_TO_HUNGARIAN = {
    "ㄅ": "p", "ㄆ": "pʰ", "ㄇ": "m", "ㄈ": "f",
    "ㄉ": "t", "ㄊ": "tʰ", "ㄋ": "n", "ㄌ": "l",
    "ㄍ": "k", "ㄎ": "kʰ", "ㄏ": "h",
    "ㄐ": "cs", "ㄑ": "csʰ", "ㄒ": "hsz",
    "ㄓ": "zs", "ㄔ": "cs", "ㄕ": "s", "ㄖ": "zs",
    "ㄗ": "c", "ㄘ": "cʰ", "ㄙ": "sz",
    "ㄚ": "a", "ㄛ": "o", "ㄜ": "ö", "ㄝ": "e",
    "ㄞ": "áj", "ㄟ": "ej", "ㄠ": "au", "ㄡ": "ou",
    "ㄢ": "an", "ㄣ": "ön", "ㄤ": "ang", "ㄥ": "öng",
    "ㄦ": "ar", "ㄧ": "i", "ㄨ": "u", "ㄩ": "ü",
}

ZHUYIN_TO_ENGLISH = {
    "ㄅ": "b", "ㄆ": "p", "ㄇ": "m", "ㄈ": "f",
    "ㄉ": "d", "ㄊ": "t", "ㄋ": "n", "ㄌ": "l",
    "ㄍ": "g", "ㄎ": "k", "ㄏ": "h",
    "ㄐ": "j", "ㄑ": "ch", "ㄒ": "sh",
    "ㄓ": "zh", "ㄔ": "ch", "ㄕ": "sh", "ㄖ": "r",
    "ㄗ": "ts", "ㄘ": "ts", "ㄙ": "s",
    "ㄚ": "ah", "ㄛ": "aw", "ㄜ": "uh", "ㄝ": "eh",
    "ㄞ": "eye", "ㄟ": "ay", "ㄠ": "ow", "ㄡ": "oh",
    "ㄢ": "ahn", "ㄣ": "un", "ㄤ": "ahng", "ㄥ": "ung",
    "ㄦ": "er", "ㄧ": "ee", "ㄨ": "oo", "ㄩ": "ew",
}

ZHUYIN_TO_RUSSIAN = {
    "ㄅ": "п", "ㄆ": "пх", "ㄇ": "м", "ㄈ": "ф",
    "ㄉ": "т", "ㄊ": "тх", "ㄋ": "н", "ㄌ": "л",
    "ㄍ": "к", "ㄎ": "кх", "ㄏ": "х",
    "ㄐ": "цз", "ㄑ": "цх", "ㄒ": "сь",
    "ㄓ": "чж", "ㄔ": "чх", "ㄕ": "ш", "ㄖ": "ж",
    "ㄗ": "ц", "ㄘ": "цх", "ㄙ": "с",
    "ㄚ": "а", "ㄛ": "о", "ㄜ": "э", "ㄝ": "е",
    "ㄞ": "ай", "ㄟ": "эй", "ㄠ": "ао", "ㄡ": "оу",
    "ㄢ": "ань", "ㄣ": "энь", "ㄤ": "ан", "ㄥ": "эн",
    "ㄦ": "эр", "ㄧ": "и", "ㄨ": "у", "ㄩ": "юй",
}

# Zhuyin approximations of spoken alphabet names, not isolated letter sounds.
HUNGARIAN_TO_ZHUYIN = {
    "a": "ㄚ", "á": "ㄚ",
    "b": "ㄅㄝ", "c": "ㄘㄝ", "cs": "ㄔㄝ",
    "d": "ㄉㄝ", "dz": "ㄗㄝ", "dzs": "ㄓㄝ",
    "e": "ㄝ", "é": "ㄝ", "f": "ㄝㄈ",
    "g": "ㄍㄝ", "gy": "ㄐㄧㄝ", "h": "ㄏㄚ",
    "i": "ㄧ", "í": "ㄧ", "j": "ㄧㄝ", "k": "ㄎㄚ",
    "l": "ㄝㄌ", "ly": "ㄧㄝ", "m": "ㄝㄇ", "n": "ㄝㄋ",
    "ny": "ㄝㄋㄧ", "o": "ㄛ", "ó": "ㄛ", "ö": "ㄩ", "ő": "ㄩ",
    "p": "ㄆㄝ", "q": "ㄎㄨ", "r": "ㄝㄖ", "s": "ㄝㄕ",
    "sz": "ㄝㄙ", "t": "ㄊㄝ", "ty": "ㄐㄧㄝ",
    "u": "ㄨ", "ú": "ㄨ", "ü": "ㄩ", "ű": "ㄩ",
    "v": "ㄈㄝ", "w": "ㄉㄨㄅㄌㄚㄈㄝ",
    "x": "ㄧㄎㄙ", "y": "ㄧㄆㄙㄧㄌㄛㄋ",
    "z": "ㄗㄝ", "zs": "ㄕㄝ",
}

ENGLISH_TO_ZHUYIN = {
    "a": "ㄟ", "b": "ㄅㄧ", "c": "ㄙㄧ", "d": "ㄉㄧ",
    "e": "ㄧ", "f": "ㄝㄈ", "g": "ㄐㄧ", "h": "ㄟㄔ",
    "i": "ㄞ", "j": "ㄐㄟ", "k": "ㄎㄟ", "l": "ㄝㄌ",
    "m": "ㄝㄇ", "n": "ㄝㄋ", "o": "ㄡ", "p": "ㄆㄧ",
    "q": "ㄎㄧㄩ", "r": "ㄚㄦ", "s": "ㄝㄙ", "t": "ㄊㄧ",
    "u": "ㄧㄩ", "v": "ㄈㄧ", "w": "ㄉㄚㄅㄌㄧㄩ",
    "x": "ㄝㄎㄙ", "y": "ㄨㄞ", "z": "ㄗㄧ",
}

RUSSIAN_TO_ZHUYIN = {
    "а": "ㄚ", "б": "ㄅ", "в": "ㄈ", "г": "ㄍ", "д": "ㄉ",
    "е": "ㄝ", "ё": "ㄧㄛ", "ж": "ㄖ", "з": "ㄗ", "и": "ㄧ",
    "й": "ㄧ", "к": "ㄎ", "л": "ㄌ", "м": "ㄇ", "н": "ㄋ",
    "о": "ㄛ", "п": "ㄆ", "р": "ㄖ", "с": "ㄙ", "т": "ㄊ",
    "у": "ㄨ", "ф": "ㄈ", "х": "ㄏ", "ц": "ㄗ", "ч": "ㄔ",
    "ш": "ㄕ", "щ": "ㄕ", "ъ": "ㄦ", "ы": "ㄧ", "ь": "ㄦ",
    "э": "ㄜ", "ю": "ㄩ", "я": "ㄧㄚ",
}

# Ukrainian alphabet names and their phonetic spellings in each target script.
UKRAINIAN_SPOKEN_NAMES = {
    "а": "а", "б": "бе", "в": "ве", "г": "ге", "ґ": "ґе",
    "д": "де", "е": "е", "є": "є", "ж": "же", "з": "зе",
    "и": "и", "і": "і", "ї": "ї", "й": "йот", "к": "ка",
    "л": "ел", "м": "ем", "н": "ен", "о": "о", "п": "пе",
    "р": "ер", "с": "ес", "т": "те", "у": "у", "ф": "еф",
    "х": "ха", "ц": "це", "ч": "че", "ш": "ша", "щ": "ща",
    "ь": "м'який знак", "ю": "ю", "я": "я",
}

UKRAINIAN_TO_RUSSIAN = {
    "а": "а", "б": "бэ", "в": "вэ", "г": "гэ", "ґ": "гэ",
    "д": "дэ", "е": "э", "є": "йэ", "ж": "жэ", "з": "зэ",
    "и": "ы", "і": "и", "ї": "йи", "й": "йот", "к": "ка",
    "л": "эль", "м": "эм", "н": "эн", "о": "о", "п": "пэ",
    "р": "эр", "с": "эс", "т": "тэ", "у": "у", "ф": "эф",
    "х": "ха", "ц": "цэ", "ч": "че", "ш": "ша", "щ": "ща",
    "ь": "мягкий знак", "ю": "ю", "я": "я",
}

RUSSIAN_TO_UKRAINIAN = {
    "а": "а", "б": "бе", "в": "ве", "г": "ге", "д": "де",
    "е": "е", "ё": "йо", "ж": "же", "з": "зе", "и": "и",
    "й": "і коротке", "к": "ка", "л": "ель", "м": "ем",
    "н": "ен", "о": "о", "п": "пе", "р": "ер", "с": "ес",
    "т": "те", "у": "у", "ф": "еф", "х": "ха", "ц": "це",
    "ч": "че", "ш": "ша", "щ": "ща",
    "ъ": "твердий знак", "ы": "и", "ь": "м'який знак",
    "э": "е", "ю": "ю", "я": "я",
}

UKRAINIAN_TO_ENGLISH = {
    "а": "ah", "б": "beh", "в": "veh", "г": "heh", "ґ": "geh",
    "д": "deh", "е": "eh", "є": "yeh", "ж": "zheh", "з": "zeh",
    "и": "y", "і": "ee", "ї": "yee", "й": "yot", "к": "kah",
    "л": "el", "м": "em", "н": "en", "о": "oh", "п": "peh",
    "р": "er", "с": "es", "т": "teh", "у": "oo", "ф": "ef",
    "х": "khah", "ц": "tseh", "ч": "cheh", "ш": "shah",
    "щ": "shchah", "ь": "soft sign", "ю": "yoo", "я": "yah",
}

ENGLISH_TO_UKRAINIAN = {
    "a": "ей", "b": "бі", "c": "сі", "d": "ді", "e": "і",
    "f": "еф", "g": "джі", "h": "ейч", "i": "ай", "j": "джей",
    "k": "кей", "l": "ел", "m": "ем", "n": "ен", "o": "оу",
    "p": "пі", "q": "к'ю", "r": "ар", "s": "ес", "t": "ті",
    "u": "ю", "v": "ві", "w": "дабл-ю", "x": "екс", "y": "вай",
    "z": "зі",
}

UKRAINIAN_TO_KATAKANA = {
    "а": "アー", "б": "ベー", "в": "ヴェー", "г": "ヘー",
    "ґ": "ゲー", "д": "デー", "е": "エー", "є": "イェー",
    "ж": "ジェー", "з": "ゼー", "и": "イー", "і": "イー",
    "ї": "イー", "й": "ヨート", "к": "カー", "л": "エル",
    "м": "エム", "н": "エヌ", "о": "オー", "п": "ペー",
    "р": "エル", "с": "エス", "т": "テー", "у": "ウー",
    "ф": "エフ", "х": "ハー", "ц": "ツェー", "ч": "チェー",
    "ш": "シャー", "щ": "シュチャー", "ь": "ミャーキイ ズナーク",
    "ю": "ユー", "я": "ヤー",
}

KATAKANA_TO_UKRAINIAN = {
    "ン": "н", "ワ": "ва", "ヲ": "во", "ラ": "ра", "ヤ": "я",
    "マ": "ма", "ハ": "ха", "ナ": "на", "タ": "та", "サ": "са",
    "カ": "ка", "ア": "а", "リ": "рі", "ミ": "мі", "ヒ": "хі",
    "ニ": "ні", "チ": "чі", "シ": "сі", "キ": "кі", "イ": "і",
    "ル": "ру", "ユ": "ю", "ム": "му", "フ": "фу", "ヌ": "ну",
    "ツ": "цу", "ス": "су", "ク": "ку", "ウ": "у", "レ": "ре",
    "メ": "ме", "ヘ": "хе", "ネ": "не", "テ": "те", "セ": "се",
    "ケ": "ке", "エ": "е", "ロ": "ро", "ヨ": "йо", "モ": "мо",
    "ホ": "хо", "ノ": "но", "ト": "то", "ソ": "со", "コ": "ко",
    "オ": "о",
}

UKRAINIAN_TO_ZHUYIN = {
    "а": "ㄚ", "б": "ㄅㄟ", "в": "ㄨㄟ", "г": "ㄏㄜ", "ґ": "ㄍㄜ",
    "д": "ㄉㄜ", "е": "ㄝ", "є": "ㄧㄝ", "ж": "ㄓㄜ",
    "з": "ㄗㄜ", "и": "ㄧ", "і": "ㄧ", "ї": "ㄧ",
    "й": "ㄧㄡㄊ", "к": "ㄎㄚ", "л": "ㄝㄦ", "м": "ㄝㄇ",
    "н": "ㄝㄋ", "о": "ㄛ", "п": "ㄆㄟ", "р": "ㄝㄦ",
    "с": "ㄝㄙ", "т": "ㄊㄜ", "у": "ㄨ", "ф": "ㄝㄈ",
    "х": "ㄏㄚ", "ц": "ㄘㄝ", "ч": "ㄔㄝ", "ш": "ㄕㄚ",
    "щ": "ㄕㄚ", "ь": "ㄇㄧㄚㄎㄧ ㄗㄋㄚㄎ",
    "ю": "ㄧㄡ", "я": "ㄧㄚ",
}

ZHUYIN_TO_UKRAINIAN = {
    "ㄅ": "б", "ㄆ": "п", "ㄇ": "м", "ㄈ": "ф",
    "ㄉ": "д", "ㄊ": "т", "ㄋ": "н", "ㄌ": "л",
    "ㄍ": "г", "ㄎ": "к", "ㄏ": "х", "ㄐ": "цз",
    "ㄑ": "ч", "ㄒ": "сь", "ㄓ": "чж", "ㄔ": "ч",
    "ㄕ": "ш", "ㄖ": "ж", "ㄗ": "ц", "ㄘ": "ц", "ㄙ": "с",
    "ㄚ": "а", "ㄛ": "о", "ㄜ": "е", "ㄝ": "е", "ㄞ": "ай",
    "ㄟ": "ей", "ㄠ": "ао", "ㄡ": "оу", "ㄢ": "ан",
    "ㄣ": "ен", "ㄤ": "ан", "ㄥ": "ен", "ㄦ": "ер",
    "ㄧ": "і", "ㄨ": "у", "ㄩ": "ю",
}

HUNGARIAN_TO_UKRAINIAN = {
    "a": "а", "á": "а", "b": "бе", "c": "це", "cs": "че",
    "d": "де", "dz": "дзе", "dzs": "дже", "e": "е", "é": "е",
    "f": "еф", "g": "ге", "gy": "дье", "h": "ха", "i": "и",
    "í": "и", "j": "йе", "k": "ка", "l": "ель", "ly": "йе",
    "m": "ем", "n": "ен", "ny": "нье", "o": "о", "ó": "о",
    "ö": "ьо", "ő": "ьо", "p": "пе", "q": "ку", "r": "эр",
    "s": "ш", "sz": "эс", "t": "те", "ty": "тье", "u": "у",
    "ú": "у", "ü": "ю", "ű": "ю", "v": "ве", "w": "дабл ве",
    "x": "икс", "y": "ипсилон", "z": "зе", "zs": "же",
}

UKRAINIAN_TO_HUNGARIAN = {
    "а": "á", "б": "bé", "в": "vé", "г": "hé", "ґ": "gé",
    "д": "dé", "е": "e", "є": "je", "ж": "zsé", "з": "zé",
    "и": "i", "і": "í", "ї": "jí", "й": "jót", "к": "ká",
    "л": "el", "м": "em", "н": "en", "о": "ó", "п": "pé",
    "р": "er", "с": "esz", "т": "té", "у": "ú", "ф": "ef",
    "х": "há", "ц": "cé", "ч": "csé", "ш": "sá", "щ": "scsá",
    "ь": "lágy jel", "ю": "jú", "я": "já",
}

HUNGARIAN_OUTPUT_SPOKEN_NAMES = {
    "'": "kemény jel",
    "ʹ": "lágy jel",
}

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004

VOICE_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "LANGUA" / "voices"
VOICEVOX_ENGINE_URL = os.environ.get(
    "LANGUA_VOICEVOX_URL",
    "http://127.0.0.1:50021",
).rstrip("/")
VOICEVOX_SPEAKER_ID = 3
VOICE_MODELS = {
    "hu": VOICE_DIR / "hu_HU-anna-medium.onnx",
    "ru": VOICE_DIR / "ru_RU-irina-medium.onnx",
    "en": VOICE_DIR / "en_US-lessac-medium.onnx",
    "zh": VOICE_DIR / "zh_CN-huayan-medium.onnx",
    "uk": VOICE_DIR / "uk_UA-lada-medium.onnx",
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
        self.japanese_ready = threading.Event()
        self.japanese_preload_queued = False
        self._generation_lock = threading.Lock()
        self._generation = 0
        self.worker = threading.Thread(target=self._run, daemon=True)
        self.worker.start()

    def _enqueue(self, text, voice):
        with self._generation_lock:
            self.jobs.put((text, voice, self._generation))

    def _is_current_generation(self, generation):
        with self._generation_lock:
            return generation == self._generation

    def speak(self, text, voice):
        if text:
            self._enqueue(text, voice)

    def preload_japanese(self):
        if not self.japanese_ready.is_set() and not self.japanese_preload_queued:
            self.japanese_preload_queued = True
            self._enqueue("", "ja")

    def stop(self):
        with self._generation_lock:
            self._generation += 1
            self.japanese_preload_queued = False
            while True:
                try:
                    self.jobs.get_nowait()
                except queue.Empty:
                    break
                else:
                    self.jobs.task_done()

            try:
                winsound.PlaySound(None, 0)
            except RuntimeError as error:
                self.errors.put(f"Nem sikerült leállítani a hangot: {error}")

    def close(self):
        self.jobs.put(None)

    def _voicevox_request(self, path, params=None, payload=None, method="GET"):
        url = f"{VOICEVOX_ENGINE_URL}{path}"
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"

        headers = {}
        if payload is not None:
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(
            url,
            data=payload,
            headers=headers,
            method=method,
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"VOICEVOX Engine hiba ({error.code}): {detail or error.reason}"
            ) from error
        except urllib.error.URLError as error:
            raise RuntimeError(
                f"VOICEVOX nem érhető el ({VOICEVOX_ENGINE_URL}); "
                "indítsd el a VOICEVOX Engine-t."
            ) from error

    def _synthesize_japanese(self, text):
        speaker = VOICEVOX_SPEAKER_ID
        audio_query = self._voicevox_request(
            "/audio_query",
            params={"text": text, "speaker": speaker},
            method="POST",
        )
        return self._voicevox_request(
            "/synthesis",
            params={"speaker": speaker},
            payload=audio_query,
            method="POST",
        )

    def _run(self):
        voices = {}
        failed_voices = set()
        synthesis_config = SynthesisConfig(length_scale=1.2)

        while True:
            job = self.jobs.get()
            if job is None:
                self.jobs.task_done()
                return

            text, voice_name, generation = job
            try:
                if not self._is_current_generation(generation):
                    continue

                if voice_name in failed_voices:
                    continue

                if voice_name == "ja":
                    if not text:
                        speakers = json.loads(
                            self._voicevox_request("/speakers").decode("utf-8")
                        )
                        if not any(
                            style.get("id") == VOICEVOX_SPEAKER_ID
                            for speaker in speakers
                            for style in speaker.get("styles", ())
                        ):
                            raise ValueError(
                                "A beállított VOICEVOX hangazonosító "
                                f"({VOICEVOX_SPEAKER_ID}) nem található."
                            )
                        self._synthesize_japanese("ア")
                        self.japanese_ready.set()
                        continue

                    audio_data = self._synthesize_japanese(text)
                    self.japanese_ready.set()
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
                    audio_data = audio.getvalue()

                if not self._is_current_generation(generation):
                    continue

                winsound.PlaySound(audio_data, winsound.SND_MEMORY)
            except Exception as error:
                if voice_name != "ja":
                    failed_voices.add(voice_name)
                else:
                    self.japanese_preload_queued = False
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

        tk.Button(
            self.control_frame,
            text="HANG LEÁLLÍTÁSA",
            font=("Arial", 9, "bold"),
            bg="#c0392b",
            fg="white",
            command=self.stop_speech,
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            self.control_frame,
            text="Restart",
            font=("Arial", 9, "bold"),
            bg="#2980b9",
            fg="white",
            command=self.restart,
        ).pack(side=tk.LEFT, padx=3)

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
            if error.startswith("VOICEVOX nem érhető el"):
                message = "Indítsd el a VOICEVOX Engine-t"
            else:
                message = f"Felolvasási hiba: {error[:40]}"
            self.status_label.config(text=message)

        if (
            self.mode.get() in JAPANESE_SPEECH_MODES
            and self.speech.japanese_ready.is_set()
        ):
            self.status_label.config(text="Japán hang készen áll")

        self.root.after(200, self.check_speech_errors)

    def close(self):
        self.speech.close()
        self.root.destroy()

    def stop_speech(self):
        self.speech.stop()

    def restart(self):
        self.speech.stop()
        command = [
            sys.executable,
            str(Path(__file__).resolve()),
            *sys.argv[1:],
        ]
        try:
            subprocess.Popen(command)
        except OSError as error:
            self.status_label.config(text=f"Restart failed: {error}")
            return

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
        if mode in (
            MODE_RUSSIAN_TO_LATIN,
            MODE_RUSSIAN_TO_HUNGARIAN,
            MODE_RUSSIAN_TO_CHINESE,
            MODE_RUSSIAN_TO_UKRAINIAN,
        ):
            layout = RUSSIAN_KEYS
        elif mode in (
            MODE_KATAKANA_TO_HUNGARIAN,
            MODE_KATAKANA_TO_ENGLISH,
            MODE_KATAKANA_TO_UKRAINIAN,
        ):
            layout = KATAKANA_KEYS
        elif mode in (
            MODE_CHINESE_TO_HUNGARIAN,
            MODE_CHINESE_TO_ENGLISH,
            MODE_CHINESE_TO_RUSSIAN,
            MODE_CHINESE_TO_UKRAINIAN,
        ):
            layout = ZHUYIN_KEYS
        elif mode == MODE_ENGLISH_TO_UKRAINIAN:
            layout = LATIN_KEYS
        elif mode == MODE_HUNGARIAN_TO_UKRAINIAN:
            layout = HUNGARIAN_KEYS
        elif mode in (
            MODE_UKRAINIAN_TO_RUSSIAN,
            MODE_UKRAINIAN_TO_ENGLISH,
            MODE_UKRAINIAN_TO_KATAKANA,
            MODE_UKRAINIAN_TO_CHINESE,
            MODE_UKRAINIAN_TO_HUNGARIAN,
        ):
            layout = UKRAINIAN_KEYS
        elif mode in (
            MODE_HUNGARIAN,
            MODE_HUNGARIAN_TO_RUSSIAN,
            MODE_HUNGARIAN_TO_ENGLISH,
            MODE_HUNGARIAN_TO_KATAKANA,
            MODE_HUNGARIAN_TO_CHINESE,
            MODE_HUNGARIAN_TO_UKRAINIAN,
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
        if self.mode.get() in JAPANESE_SPEECH_MODES:
            if self.speech.japanese_ready.is_set():
                self.status_label.config(text="Japán hang készen áll")
            else:
                self.status_label.config(text="Japán hang betöltése…")
                self.speech.preload_japanese()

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
        elif self.mode.get() == MODE_UKRAINIAN_TO_RUSSIAN:
            letter = key.lower()
            russian_text = UKRAINIAN_TO_RUSSIAN[letter]
            self.type_text(
                russian_text,
                spoken_text=UKRAINIAN_SPOKEN_NAMES[letter],
                voice="uk",
            )
            self.speech.speak(russian_text, "ru")
        elif self.mode.get() == MODE_RUSSIAN_TO_UKRAINIAN:
            letter = key.lower()
            ukrainian_text = RUSSIAN_TO_UKRAINIAN[letter]
            self.type_text(
                ukrainian_text,
                spoken_text=RUSSIAN_SPOKEN_NAMES[letter],
                voice="ru",
            )
            self.speech.speak(ukrainian_text, "uk")
        elif self.mode.get() == MODE_UKRAINIAN_TO_ENGLISH:
            letter = key.lower()
            english_text = UKRAINIAN_TO_ENGLISH[letter]
            self.type_text(
                english_text,
                spoken_text=UKRAINIAN_SPOKEN_NAMES[letter],
                voice="uk",
            )
            self.speech.speak(english_text, "en")
        elif self.mode.get() == MODE_ENGLISH_TO_UKRAINIAN:
            letter = key.lower()
            ukrainian_text = ENGLISH_TO_UKRAINIAN[letter]
            self.type_text(
                ukrainian_text,
                spoken_text=LATIN_SPOKEN_NAMES[letter],
                voice="en",
            )
            self.speech.speak(ukrainian_text, "uk")
        elif self.mode.get() == MODE_UKRAINIAN_TO_KATAKANA:
            letter = key.lower()
            katakana_text = UKRAINIAN_TO_KATAKANA[letter]
            self.type_text(
                katakana_text,
                spoken_text=UKRAINIAN_SPOKEN_NAMES[letter],
                voice="uk",
            )
            self.speech.speak(katakana_text, "ja")
        elif self.mode.get() == MODE_KATAKANA_TO_UKRAINIAN:
            ukrainian_text = KATAKANA_TO_UKRAINIAN[key]
            self.type_text(
                ukrainian_text,
                spoken_text=key,
                voice="ja",
            )
            self.speech.speak(ukrainian_text, "uk")
        elif self.mode.get() == MODE_UKRAINIAN_TO_CHINESE:
            letter = key.lower()
            zhuyin_text = UKRAINIAN_TO_ZHUYIN[letter]
            self.type_text(
                zhuyin_text,
                spoken_text=UKRAINIAN_SPOKEN_NAMES[letter],
                voice="uk",
            )
            self.speech.speak(zhuyin_text, "zh")
        elif self.mode.get() == MODE_CHINESE_TO_UKRAINIAN:
            ukrainian_text = ZHUYIN_TO_UKRAINIAN[key]
            self.type_text(
                ukrainian_text,
                spoken_text=key,
                voice="zh",
            )
            self.speech.speak(ukrainian_text, "uk")
        elif self.mode.get() == MODE_HUNGARIAN_TO_UKRAINIAN:
            letter = key.lower()
            ukrainian_text = HUNGARIAN_TO_UKRAINIAN[letter]
            self.type_text(
                ukrainian_text,
                spoken_text=HUNGARIAN_SPOKEN_NAMES[letter],
                voice="hu",
            )
            self.speech.speak(ukrainian_text, "uk")
        elif self.mode.get() == MODE_UKRAINIAN_TO_HUNGARIAN:
            letter = key.lower()
            hungarian_text = UKRAINIAN_TO_HUNGARIAN[letter]
            self.type_text(
                hungarian_text,
                spoken_text=UKRAINIAN_SPOKEN_NAMES[letter],
                voice="uk",
            )
            self.speech.speak(hungarian_text, "hu")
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
            spoken_hungarian = "en" if key == "ン" else hungarian_text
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
            spoken_english = "en" if key == "ン" else english_text
            self.speech.speak(spoken_english, "en")
        elif self.mode.get() == MODE_HUNGARIAN_TO_CHINESE:
            letter = key.lower()
            zhuyin_text = HUNGARIAN_TO_ZHUYIN[letter]
            self.type_text(
                zhuyin_text,
                spoken_text=HUNGARIAN_SPOKEN_NAMES[letter],
                voice="hu",
            )
            self.speech.speak(zhuyin_text, "zh")
        elif self.mode.get() == MODE_CHINESE_TO_HUNGARIAN:
            hungarian_text = ZHUYIN_TO_HUNGARIAN[key]
            self.type_text(
                hungarian_text,
                spoken_text=hungarian_text,
                voice="hu",
            )
        elif self.mode.get() == MODE_ENGLISH_TO_CHINESE:
            letter = key.lower()
            zhuyin_text = ENGLISH_TO_ZHUYIN[letter]
            self.type_text(
                zhuyin_text,
                spoken_text=LATIN_SPOKEN_NAMES[letter],
                voice="en",
            )
            self.speech.speak(zhuyin_text, "zh")
        elif self.mode.get() == MODE_CHINESE_TO_ENGLISH:
            english_text = ZHUYIN_TO_ENGLISH[key]
            self.type_text(
                english_text,
                spoken_text=english_text,
                voice="en",
            )
        elif self.mode.get() == MODE_RUSSIAN_TO_CHINESE:
            letter = key.lower()
            zhuyin_text = RUSSIAN_TO_ZHUYIN[letter]
            self.type_text(
                zhuyin_text,
                spoken_text=RUSSIAN_SPOKEN_NAMES[letter],
                voice="ru",
            )
            self.speech.speak(zhuyin_text, "zh")
        elif self.mode.get() == MODE_CHINESE_TO_RUSSIAN:
            russian_text = ZHUYIN_TO_RUSSIAN[key]
            self.type_text(
                russian_text,
                spoken_text=russian_text,
                voice="ru",
            )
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
            elif any("\u3100" <= char <= "\u312f" for char in text):
                voice = "zh"
            else:
                voice = "en"
                if len(text) == 1:
                    spoken_text = LATIN_SPOKEN_NAMES.get(text.lower(), spoken_text)
        self.speech.speak(spoken_text, voice)


if __name__ == "__main__":
    root = tk.Tk()
    app = VirtualKeyboard(root)
    root.mainloop()
