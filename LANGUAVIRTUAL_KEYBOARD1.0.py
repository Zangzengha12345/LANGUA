import ctypes
import os
import sys
import tkinter as tk
from ctypes import wintypes


MODE_LATIN = "Latin"
MODE_LATIN_TO_RUSSIAN = "Latin → Orosz"
MODE_RUSSIAN_TO_LATIN = "Orosz → Latin"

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

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004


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


class VirtualKeyboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Virtuális billentyűzet")
        self.root.attributes("-topmost", True)
        self.root.resizable(False, False)

        self.mode = tk.StringVar(value=MODE_LATIN)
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

        for label in (MODE_LATIN, MODE_LATIN_TO_RUSSIAN, MODE_RUSSIAN_TO_LATIN):
            tk.Radiobutton(
                self.control_frame,
                text=label,
                value=label,
                variable=self.mode,
                command=self.change_mode,
                indicatoron=False,
                font=("Arial", 10, "bold"),
                padx=8,
                pady=5,
                bg="#ecf0f1",
                selectcolor="#2ecc71",
            ).pack(side=tk.LEFT, padx=3)

        self.status_label = tk.Label(
            self.control_frame,
            text="Először kattints a szövegmezőbe",
            font=("Arial", 9),
            bg="#34495e",
            fg="white",
        )
        self.status_label.pack(side=tk.RIGHT, padx=8)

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

        if self.mode.get() == MODE_RUSSIAN_TO_LATIN:
            layout = RUSSIAN_KEYS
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
                    label, width, color = key, 5, "#ecf0f1"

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

    def change_mode(self):
        self.close_variant_popup()
        self.cancel_press()
        self.create_keys()

    def on_key_press(self, event, key):
        if self.mode.get() != MODE_LATIN or key not in LATIN_TO_RUSSIAN:
            return

        self.close_variant_popup()
        self.cancel_press()
        self.pressed_key = key
        self.press_job = self.root.after(10, self.show_variants, event.widget, key) #after milisecond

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
            self.type_text(" ")
        elif key == "BACKSPACE":
            if self.restore_target_focus():
                self.send_virtual_key(0x08)
        elif self.mode.get() == MODE_LATIN:
            self.type_text(key.lower())
        elif self.mode.get() == MODE_LATIN_TO_RUSSIAN:
            self.type_text(LATIN_TO_RUSSIAN[key])
        else:
            self.type_text(RUSSIAN_TO_LATIN[key.lower()])

    def type_text(self, text):
        if text and self.restore_target_focus():
            self.send_unicode_text(text)


if __name__ == "__main__":
    root = tk.Tk()
    app = VirtualKeyboard(root)
    root.mainloop()
