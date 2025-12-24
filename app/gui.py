import threading
import tkinter as tk
from tkinter import ttk, messagebox

from metamaplite_client import run_metamap_lite
from parser import parse_metamap_json


# -------- Styling --------
BG_COLOR = "#e6f2ff"
CARD_COLOR = "#ffffff"

FONT_NORMAL = ("Arial", 12)
FONT_HEADER = ("Arial", 13, "bold")
FONT_BUTTON = ("Arial", 12, "bold")

NEGATIVE_COLOR = "#555555"
POSITIVE_COLOR = "#000000"
MED_COLOR = "#1b5e20"


def deduplicate_by_cui(concepts):
    unique = {}
    for c in concepts:
        unique[c["cui"]] = c
    return list(unique.values())


class ClinicalMapperGUI(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Clinical Text to Standard Codes Mapper")
        self.geometry("950x700")
        self.configure(bg=BG_COLOR)

        self._configure_styles()
        self._build_ui()

    def _build_ui(self):
        # -------- Input Card --------
        input_card = tk.Frame(self, bg=CARD_COLOR)
        input_card.pack(fill="x", padx=20, pady=(20, 10))

        input_label = tk.Label(
            input_card,
            text="Clinical Text Input",
            bg=CARD_COLOR,
            font=FONT_HEADER
        )
        input_label.pack(anchor="w", padx=15, pady=(12, 6))

        # Container for text box + submit button
        input_row = tk.Frame(input_card, bg=CARD_COLOR)
        input_row.pack(fill="x", padx=15, pady=(0, 12))

        # Text input
        self.text_input = tk.Text(
            input_row,
            height=9,
            wrap="word",
            font=FONT_NORMAL,
            bd=0,
            highlightthickness=1,
            highlightbackground="#cccccc",
            highlightcolor="#4a90e2"
        )
        self.text_input.pack(side="left", fill="both", expand=True)

        # Submit button
        self.submit_btn = ttk.Button(
            input_row,
            text="Submit",
            style="Accent.TButton",
            width = 8,
            command=self.process_text
        )
        self.submit_btn.pack(side="right", fill="y")

        # Keyboard bindings
        self.text_input.bind("<Return>", self._on_enter)
        self.text_input.bind("<Shift-Return>", self._on_shift_enter)
        self.text_input.bind("<Control-a>", self._select_all)
        self.text_input.bind("<Control-A>", self._select_all)

        # -------- Output Card --------
        output_card = tk.Frame(self, bg=CARD_COLOR)
        output_card.pack(fill="both", expand=True, padx=20, pady=10)

        output_label = tk.Label(
            output_card,
            text="Results",
            bg=CARD_COLOR,
            font=FONT_HEADER
        )
        output_label.pack(anchor="w", padx=15, pady=(12, 6))

        self.output_text = tk.Text(
            output_card,
            wrap="word",
            state="disabled",
            font=FONT_NORMAL,
            bd=0
        )
        self.output_text.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        # Output styling
        self.output_text.tag_configure("header", font=FONT_HEADER)
        self.output_text.tag_configure("positive", foreground=POSITIVE_COLOR)
        self.output_text.tag_configure("negative", foreground=NEGATIVE_COLOR)
        self.output_text.tag_configure("medication", foreground=MED_COLOR)

    # -------- Keyboard Handlers --------
    def _on_enter(self, event):
        self.process_text()
        return "break"

    def _on_shift_enter(self, event):
        self.text_input.insert("insert", "\n")
        return "break"
    
    def _select_all(self, event):
        self.text_input.event_generate("<<SelectAll>>")
        return "break"


    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("default")

        style.configure(
            "Accent.TButton",
            font=FONT_BUTTON,
            padding=(14, 8),
            background="#6FA8DC",
            foreground="white",
            borderwidth=0
        )

        style.map(
            "Accent.TButton",
            background=[
                ("active", "#5C95C9"),
                ("pressed", "#4F85B5")
            ],
            foreground=[
                ("disabled", "#e0e0e0")
            ]
        )

    # -------- Processing --------
    def process_text(self):
        text = self.text_input.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("Input Required", "Please enter clinical text.")
            return

        # Disable button (it will look slightly darker)
        self.submit_btn.config(state="disabled")

        # Run processing in background thread
        threading.Thread(
            target=self._process_text_worker,
            args=(text,),
            daemon=True
        ).start()

    def _process_text_worker(self, text):
        try:
            json_output = run_metamap_lite(text)
            conditions, medications = parse_metamap_json(json_output, text)

            conditions = deduplicate_by_cui(conditions)
            medications = deduplicate_by_cui(medications)

            # Safely update UI from main thread
            self.after(
                0,
                lambda: self._on_processing_done(conditions, medications)
            )

        except Exception as e:
            self.after(
                0,
                lambda: self._on_processing_error(str(e))
            )
            
    def _on_processing_done(self, conditions, medications):
        # Re-enable button
        self.submit_btn.config(state="normal")
        self._display_results(conditions, medications)


    def _on_processing_error(self, error_message):
        # Re-enable button
        self.submit_btn.config(state="normal")
        messagebox.showerror("Error", error_message)
    
    
    def _display_results(self, conditions, medications):
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", "end")

        # Conditions
        self.output_text.insert("end", "Conditions (SNOMED CT)\n", "header")

        if not conditions:
            self.output_text.insert("end", "  None\n\n")
        else:
            for c in conditions:
                tag = "negative" if c["assertion"] == "negative" else "positive"
                label = "NEGATED" if c["assertion"] == "negative" else "POSITIVE"

                self.output_text.insert(
                    "end",
                    f"- {c['preferred_name']} (CUI: {c['cui']}) [{label}]\n",
                    tag
                )
            self.output_text.insert("end", "\n")

        # Medications
        self.output_text.insert("end", "Medications (RxNorm)\n", "header")

        if not medications:
            self.output_text.insert("end", "  None\n")
        else:
            for m in medications:
                self.output_text.insert(
                    "end",
                    f"- {m['preferred_name']} (CUI: {m['cui']})\n",
                    "medication"
                )

        self.output_text.config(state="disabled")


if __name__ == "__main__":
    app = ClinicalMapperGUI()
    app.mainloop()
