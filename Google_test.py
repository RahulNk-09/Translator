import tkinter as tk
from tkinter import messagebox
from ttkbootstrap import Style
from ttkbootstrap.widgets import Frame, Label, Button, Entry, Combobox
from deep_translator import GoogleTranslator
from gtts import gTTS
import os, tempfile, threading

try:
    from playsound import playsound
except Exception:
    playsound = None

# Build language list from deep-translator
lang_dict = GoogleTranslator().get_supported_languages(as_dict=True)
lang_name_to_code = {name.title(): code for name, code in lang_dict.items()}
language_names = sorted(lang_name_to_code.keys())

class TranslatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🌐 Mini Google Translator")
        self.geometry("800x500")
        self.resizable(True, True)

        # Apply modern theme
        self.style = Style(theme="minty")  # try "superhero" for dark theme
        self._build_ui()

    def _build_ui(self):
        # Header
        header = Frame(self, padding=10)
        header.pack(fill="x")
        Label(header, text="🌐 Mini Google Translator", font=("Segoe UI", 18, "bold")).pack(side="left")

        # Input
        input_frame = Frame(self, padding=10)
        input_frame.pack(fill="x")
        Label(input_frame, text="Enter Text:", font=("Segoe UI", 11)).pack(anchor="w")
        self.input_text = tk.Text(input_frame, wrap="word", height=6, font=("Segoe UI", 11))
        self.input_text.pack(fill="x", pady=5)

        # Controls
        ctrl_frame = Frame(self, padding=10)
        ctrl_frame.pack(fill="x")
        Label(ctrl_frame, text="Target Language:", font=("Segoe UI", 11)).grid(row=0, column=0, sticky="w")
        self.lang_combo = Combobox(ctrl_frame, values=language_names, state="readonly")
        self.lang_combo.set("Hindi")
        self.lang_combo.grid(row=0, column=1, padx=5, sticky="ew")

        Label(ctrl_frame, text="Source Language Code (auto if blank):", font=("Segoe UI", 11)).grid(row=1, column=0, sticky="w", pady=(5,0))
        self.src_entry = Entry(ctrl_frame)
        self.src_entry.grid(row=1, column=1, padx=5, sticky="ew", pady=(5,0))
        ctrl_frame.columnconfigure(1, weight=1)

        btn_frame = Frame(self, padding=10)
        btn_frame.pack(fill="x")
        Button(btn_frame, text="Translate", bootstyle="success", command=self.on_translate).pack(side="left", padx=5)
        Button(btn_frame, text="Clear", bootstyle="secondary", command=self.on_clear).pack(side="left")

        # Output
        out_frame = Frame(self, padding=10)
        out_frame.pack(fill="both", expand=True)
        Label(out_frame, text="Output:", font=("Segoe UI", 11)).pack(anchor="w")
        self.output_text = tk.Text(out_frame, wrap="word", height=6, font=("Segoe UI", 11), bg="#f9f9f9")
        self.output_text.pack(fill="both", expand=True, pady=5)

        # Bottom
        bottom = Frame(self, padding=10)
        bottom.pack(fill="x")
        Button(bottom, text="Copy Output", bootstyle="info", command=self.copy_output).pack(side="left", padx=5)
        Button(bottom, text="Speak Output (TTS)", bootstyle="warning", command=self.on_speak).pack(side="left")
        self.status_lbl = Label(bottom, text="", anchor="e")
        self.status_lbl.pack(side="right")

    def set_status(self, text):
        self.status_lbl.config(text=text)
        self.update_idletasks()

    def on_clear(self):
        self.input_text.delete('1.0', tk.END)
        self.output_text.delete('1.0', tk.END)
        self.set_status("Cleared")

    def copy_output(self):
        text = self.output_text.get('1.0', tk.END).strip()
        if text:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.set_status("Copied to clipboard")
        else:
            self.set_status("Nothing to copy")

    def on_translate(self):
        raw = self.input_text.get('1.0', tk.END).strip()
        if not raw:
            messagebox.showinfo("Info", "Please enter text to translate.")
            return
        target_name = self.lang_combo.get()
        dest_code = lang_name_to_code.get(target_name)
        src_override = self.src_entry.get().strip() or 'auto'
        threading.Thread(target=self._translate_thread, args=(raw, dest_code, src_override), daemon=True).start()

    def _translate_thread(self, raw_text, dest_code, src_override):
        self.set_status("Translating...")
        try:
            out = GoogleTranslator(source=src_override, target=dest_code).translate(raw_text)
            self.output_text.delete('1.0', tk.END)
            self.output_text.insert(tk.END, out)
            self.set_status("Done.")
        except Exception as e:
            self.output_text.delete('1.0', tk.END)
            self.output_text.insert(tk.END, f"Translation failed: {e}")
            self.set_status("Error")

    def on_speak(self):
        text = self.output_text.get('1.0', tk.END).strip()
        if not text:
            messagebox.showinfo("Info", "Nothing to speak. Translate first.")
            return
        target_name = self.lang_combo.get()
        dest_code = lang_name_to_code.get(target_name, "en")
        threading.Thread(target=self._speak_thread, args=(text, dest_code), daemon=True).start()

    def _speak_thread(self, text, lang_code):
        self.set_status("Generating speech...")
        try:
            tts = gTTS(text=text, lang=lang_code)
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
            tmp_name = tmp.name
            tmp.close()
            tts.save(tmp_name)
            if playsound:
                playsound(tmp_name)
            else:
                if os.name == 'nt':
                    os.startfile(tmp_name)
                else:
                    os.system(f"xdg-open \"{tmp_name}\"")
            try:
                os.remove(tmp_name)
            except:
                pass
            self.set_status("Done speaking")
        except Exception as e:
            self.set_status(f"TTS error: {e}")

if __name__ == "__main__":
    app = TranslatorApp()
    app.mainloop()
