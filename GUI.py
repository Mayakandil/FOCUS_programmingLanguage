import tkinter as tk
from tkinter import scrolledtext, simpledialog
import io
import sys
import random

# Ensure these files are in the same folder
from scanner import FocusScriptScanner
from parser import FocusScriptParser
from semanticAnalyser import FocusScriptSemanticAnalyzer
from transpiler import FocusScriptTranspiler

class LineNumbers(tk.Canvas):
    def __init__(self, *args, **kwargs):
        tk.Canvas.__init__(self, *args, **kwargs)
        self.textwidget = None

    def redraw(self, *args):
        self.delete("all")
        i = self.textwidget.index("@0,0")
        while True:
            dline = self.textwidget.dlineinfo(i)
            if dline is None: break
            y = dline[1]
            linenum = str(i).split(".")[0]
            # Muted color for line numbers to blend in
            self.create_text(25, y, anchor="ne", text=linenum, fill="#7F8C8D", font=("JetBrains Mono", 11))
            i = self.textwidget.index("%s+1line" % i)


class FocusStudioPro:
    def __init__(self, root):
        self.root = root
        self.root.title("FocusScript Studio | ADHD-Friendly")
        self.root.geometry("1450x900")
        
        self.theme_widgets = {"labels": [], "boxes": [], "frames": [], "hover_btns":[]}
        self.notification_window = None
        
        
        self.dark_mode = True
        self.themes = {
            "light": {
                "bg": "#F8F9FB", "sidebar": "#FFFFFF", "card": "#FFFFFF",
                "text": "#2C3E50", "muted": "#7F8C8D", "accent": "#9B59B6",
                "purple_light": "#F3E5F5", "border": "#E0E0E0", "hover": "#F0F0F0",
                "success": "#27AE60", "error": "#E74C3C", "warning": "#F39C12"
            },
            "dark": {
                "bg": "#1E1E2E", "sidebar": "#181825", "card": "#2A2D3E",
                "text": "#CDD6F4", "muted": "#9399B2", "accent": "#CBA6F7",
                "purple_light": "#313244", "border": "#45475A", "hover": "#313244",
                "success": "#A6E3A1", "error": "#F38BA8", "warning": "#F9E2AF"
            }
        }

        self.setup_ui()
        self.apply_theme()

        # Start the automatic health/water reminder (Runs every 3 minutes)
        self.root.after(3000, self.auto_health_reminder)

    def setup_ui(self):
        # 1. SIDEBAR
        self.sidebar = tk.Frame(self.root, width=150)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)

        self.logo_lbl = tk.Label(self.sidebar, text="🧠", font=("Segoe UI", 30))
        self.logo_lbl.pack(pady=20)

        menu =[
            ("📝 Editor", self.focus_editor),
            ("🔍 Scan", self.run_scanner),
            ("🌿 Parse", self.run_parser),
            ("✅ Analyze", self.run_semantic),
            ("▶️ Run Code", self.run_full),
        ]

        # Dynamic Hover Menu
        for text, cmd in menu:
            btn = tk.Label(self.sidebar, text=text, font=("Inter", 11, "bold"), pady=15, cursor="hand2")
            btn.pack(fill=tk.X, padx=10, pady=2)
            if cmd: 
                btn.bind("<Button-1>", lambda e, c=cmd: c())
            
            # Add to hover list for dynamic interactivity
            self.theme_widgets["hover_btns"].append(btn)
            btn.bind("<Enter>", lambda e, w=btn: w.configure(background=self.themes["dark" if self.dark_mode else "light"]["hover"]))
            btn.bind("<Leave>", lambda e, w=btn: w.configure(background=self.themes["dark" if self.dark_mode else "light"]["sidebar"]))
            self.theme_widgets["labels"].append(btn)

        # Mascot / Break Box
        self.mascot_box = tk.Frame(self.sidebar, padx=15, pady=15)
        self.mascot_box.pack(side=tk.BOTTOM, padx=10, pady=30)
        
        m_msg = tk.Label(self.mascot_box, text="Need a break?\nTake a breath.", font=("Inter", 9))
        m_msg.pack()
        self.theme_widgets["labels"].append(m_msg)
        
        # Interactive Run Button
        self.focus_btn = tk.Label(self.mascot_box, text="Let's focus ✦", font=("Inter", 10, "bold"), pady=8, cursor="hand2")
        self.focus_btn.pack(fill=tk.X, pady=(10, 0))
        self.focus_btn.bind("<Button-1>", lambda e: self.run_full())
        self.focus_btn.bind("<Enter>", lambda e: self.focus_btn.configure(foreground="#FFFFFF", background="#B48EAD" if self.dark_mode else "#8E44AD"))
        self.focus_btn.bind("<Leave>", lambda e: self.focus_btn.configure(foreground="#FFFFFF", background=self.themes["dark" if self.dark_mode else "light"]["accent"]))

        # 2. MAIN CONTAINER
        self.main_container = tk.Frame(self.root)
        self.main_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Header
        self.header = tk.Frame(self.main_container, pady=10)
        self.header.pack(fill=tk.X, padx=20)
        
        self.title_lbl = tk.Label(self.header, text="FocusScript Studio", font=("Inter", 16, "bold"))
        self.title_lbl.pack(side=tk.LEFT)
        
        self.zen_btn = tk.Label(self.header, text="🌙 Zen Mode", font=("Inter", 10, "bold"), cursor="hand2", padx=10, pady=5)
        self.zen_btn.pack(side=tk.RIGHT, padx=10)
        self.zen_btn.bind("<Button-1>", lambda e: self.toggle_zen())
        self.zen_btn.bind("<Enter>", lambda e: self.zen_btn.configure(background=self.themes["dark" if self.dark_mode else "light"]["hover"]))
        self.zen_btn.bind("<Leave>", lambda e: self.zen_btn.configure(background=self.themes["dark" if self.dark_mode else "light"]["bg"]))

        # Workspace
        self.workspace = tk.Frame(self.main_container)
        self.workspace.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # LEFT: Editor Frame
        self.editor_frame = tk.Frame(self.workspace, bd=1, relief=tk.FLAT, highlightthickness=1)
        self.editor_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.ed_lbl = tk.Label(self.editor_frame, text="📝 example.fs", font=("Inter", 10, "bold"), pady=10)
        self.ed_lbl.pack(anchor="w", padx=15)
        self.theme_widgets["labels"].append(self.ed_lbl)
        
        self.edit_area = tk.Frame(self.editor_frame)
        self.edit_area.pack(fill=tk.BOTH, expand=True)

        self.line_nums = LineNumbers(self.edit_area, width=35, bd=0, highlightthickness=0)
        self.line_nums.pack(side=tk.LEFT, fill=tk.Y)

        self.code_input = scrolledtext.ScrolledText(self.edit_area, font=("JetBrains Mono", 12), bd=0, padx=15, pady=10)
        self.code_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.line_nums.textwidget = self.code_input
        self.code_input.bind("<KeyRelease>", lambda e: self.line_nums.redraw())
        self.code_input.bind("<MouseWheel>", lambda e: self.line_nums.redraw())

        # RIGHT: 2x2 Output Grid
        self.grid_container = tk.Frame(self.workspace)
        self.grid_container.pack(side=tk.RIGHT, fill=tk.BOTH)

        self.box_scan = self.create_output_box(self.grid_container, "🔍 SCANNER", 0, 0)
        self.box_parse = self.create_output_box(self.grid_container, "🌿 PARSER", 0, 1)
        self.box_sem = self.create_output_box(self.grid_container, "✅ SEMANTIC", 1, 0)
        self.box_out = self.create_output_box(self.grid_container, "▶️ OUTPUT", 1, 1)

    def create_output_box(self, parent, title, r, c):
        # The frame acts as the container. No extra borders separating the title from the text.
        frame = tk.Frame(parent, bd=0, highlightthickness=1, width=350, height=350)
        frame.grid(row=r, column=c, padx=8, pady=8, sticky="nsew")
        
        parent.grid_columnconfigure(c, weight=1)
        parent.grid_rowconfigure(r, weight=1)

        # Title blends directly into the card background
        lbl = tk.Label(frame, text=title, font=("Inter", 10, "bold"), pady=8)
        lbl.pack(anchor="w", padx=10)
        self.theme_widgets["labels"].append(lbl)
        
        txt = scrolledtext.ScrolledText(frame, font=("JetBrains Mono", 10), bd=0, width=40, height=15)
        txt.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.theme_widgets["boxes"].append(txt)
        self.theme_widgets["frames"].append(frame)
        return txt

    def apply_theme(self):
        t = self.themes["dark" if self.dark_mode else "light"]
        
        self.root.configure(background=t["bg"])
        self.sidebar.configure(background=t["sidebar"])
        self.logo_lbl.configure(background=t["sidebar"])
        self.main_container.configure(background=t["bg"])
        self.header.configure(background=t["bg"])
        self.workspace.configure(background=t["bg"])
        self.grid_container.configure(background=t["bg"])

        self.title_lbl.configure(background=t["bg"], foreground=t["text"])
        self.zen_btn.configure(background=t["bg"], foreground=t["accent"], text="☀️ Light Mode" if self.dark_mode else "🌙 Zen Mode")
        
        for lbl in self.theme_widgets["labels"]:
            # Force it to use the exact 'card' background if it's inside the grid!
            bg_color = t["card"] if "grid" in str(lbl.master) else t["sidebar"]
            if lbl.master == self.header: bg_color = t["bg"]
            lbl.configure(background=bg_color, foreground=t["muted"])

        # Reset hover button backgrounds to match sidebar
        for btn in self.theme_widgets["hover_btns"]:
            btn.configure(background=t["sidebar"])

        self.focus_btn.configure(background=t["accent"], foreground="#FFFFFF")
        self.mascot_box.configure(background=t["purple_light"])
        
        self.editor_frame.configure(background=t["card"], highlightbackground=t["border"])
        self.edit_area.configure(background=t["card"])
        self.line_nums.configure(background=t["card"])
        self.code_input.configure(background=t["card"], foreground=t["text"], insertbackground=t["accent"])

        # Blend the boxes! The frame, header, and text area all share the exact same 'card' background
        for box, frame in zip(self.theme_widgets["boxes"], self.theme_widgets["frames"]):
            box.configure(background=t["card"], foreground=t["text"], insertbackground=t["text"])
            frame.configure(background=t["card"], highlightbackground=t["border"])

        self.line_nums.redraw()

    def toggle_zen(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    # --- TOP RIGHT MINIMALIST NOTIFICATIONS ---
    def show_notification(self, title, message, kind="success"):
        if self.notification_window is not None and self.notification_window.winfo_exists():
            self.notification_window.destroy()

        t = self.themes["dark" if self.dark_mode else "light"]
        accent_map = {"success": t['success'], "error": t['error'], "warning": t['warning'], "spark": t['accent']}
        symbol_map = {"success": "✓", "error": "✕", "warning": "⚠", "spark": "✦"}
        accent = accent_map.get(kind, t['accent'])

        popup = tk.Toplevel(self.root)
        self.notification_window = popup
        popup.overrideredirect(True)
        # Uses the card background so it matches the theme perfectly
        popup.configure(bg=t['card'], highlightthickness=1, highlightbackground=t['border'])
        popup.attributes("-topmost", True)

        width = 320
        height = 90
        self.root.update_idletasks()
        
        x = self.root.winfo_x() + self.root.winfo_width() - width - 30
        y = self.root.winfo_y() + 60 
        popup.geometry(f"{width}x{height}+{x}+{y}")

        color_bar = tk.Frame(popup, bg=accent, width=4)
        color_bar.pack(side=tk.LEFT, fill=tk.Y)

        content = tk.Frame(popup, bg=t['card'], padx=15, pady=12)
        content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(content, text=f"{symbol_map.get(kind, '✦')}  {title}", 
                 font=("Inter", 11, "bold"), fg=accent, bg=t['card']).pack(anchor="w")
        tk.Label(content, text=message, font=("Inter", 9), fg=t['muted'], 
                 bg=t['card'], wraplength=270, justify="left").pack(anchor="w", pady=(2, 0))

        popup.after(4500, lambda: popup.destroy() if popup.winfo_exists() else None)

    # --- ADHD FEATURES ---
    def auto_health_reminder(self):
        """Automatically fires every 3 minutes."""
        tips =["Take a sip of water 💧", "Time to stretch your back!", "Rest your eyes for 20 seconds.", "Adjust your posture!"]
        self.show_notification("Health Check", random.choice(tips), "spark")
        self.root.after(180000, self.auto_health_reminder)

    def dopamine_boost(self):
        """Triggers after a successful run."""
        boosts = ["Execution completed successfully.", "All checks passed. Great logic.", "Clean run. Good job."]
        self.show_notification("Status", random.choice(boosts), "success")

    def start_timer(self, duration_minutes, message):
        """Triggered manually by the user's 'timer' code command."""
        duration_ms = int(float(duration_minutes) * 60 * 1000)
        self.root.after(duration_ms, lambda: self.show_notification("Timer Complete!", message, "spark"))

    def focus_editor(self):
        self.code_input.focus_set()

    # --- COMPILER PIPELINE ---
    def run_scanner(self):
        self.box_scan.delete('1.0', tk.END)
        code = self.code_input.get('1.0', tk.END).strip()
        if not code: return
        try:
            scanner = FocusScriptScanner(code)
            tokens = list(scanner.tokenize())
            for i, t in enumerate(tokens, 1):
                self.box_scan.insert(tk.END, f"{i:<3} | {t.type:<12} | {t.value}\n")
        except Exception as e: 
            self.box_scan.insert(tk.END, f"Error: {e}")

    def run_parser(self):
        self.run_scanner()
        self.box_parse.delete('1.0', tk.END)
        code = self.code_input.get('1.0', tk.END).strip()
        if not code: return
        try:
            scanner = FocusScriptScanner(code)
            parser = FocusScriptParser(list(scanner.tokenize()))
            ast = parser.parse_program()
            
            def walk(n, d=0):
                res = "  " * d + f"• {n.type} ({n.value})\n"
                for c in n.children: res += walk(c, d + 1)
                return res
            
            self.box_parse.insert(tk.END, walk(ast))
        except Exception as e: 
            self.box_parse.insert(tk.END, f"Error: {e}")

    def run_semantic(self):
        self.run_parser()
        self.box_sem.delete('1.0', tk.END)
        code = self.code_input.get('1.0', tk.END).strip()
        if not code: return
        try:
            scanner = FocusScriptScanner(code)
            parser = FocusScriptParser(list(scanner.tokenize()))
            ast = parser.parse_program()
            analyzer = FocusScriptSemanticAnalyzer(ast)
            
            cap = io.StringIO()
            sys.stdout = cap
            analyzer.analyze()
            sys.stdout = sys.__stdout__
            
            res = cap.getvalue()
            self.box_sem.insert(tk.END, res if res.strip() else "All logic is perfect! ✅")
            if "Semantic Error" in res:
                self.show_notification("Semantic Error", "Check the Semantic Analysis box.", "error")
        except Exception as e: 
            sys.stdout = sys.__stdout__
            self.box_sem.insert(tk.END, f"Error: {e}")

    def run_full(self):
        self.run_semantic()
        if "Semantic Error" in self.box_sem.get("1.0", tk.END):
            self.box_out.delete('1.0', tk.END)
            # --- START OF COLORPING FIX ---
            self.box_out.tag_config("color_text", foreground="#CBA6F7", font=("JetBrains Mono", 11, "bold"))
            
            raw_output = out_cap.getvalue()
            if not raw_output.strip():
                self.box_out.insert(tk.END, "Executed Successfully! 🚀\n")
            else:
                for line in raw_output.split('\n'):
                    if line.startswith('✨COLORPING✨'):
                        clean_line = line.replace('✨COLORPING✨', '')
                        self.box_out.insert(tk.END, clean_line + '\n', "color_text")
                    elif line:
                        self.box_out.insert(tk.END, line + '\n')
            
            self.dopamine_boost()
            # --- END OF COLORPING FIX ---
            return

        self.box_out.delete('1.0', tk.END)
        code = self.code_input.get('1.0', tk.END).strip()
        if not code: return
        try:
            scanner = FocusScriptScanner(code)
            parser = FocusScriptParser(list(scanner.tokenize()))
            ast = parser.parse_program()
            transpiler = FocusScriptTranspiler(ast)
            py_code = transpiler.transpile()
            
            out_cap = io.StringIO()
            sys.stdout = out_cap
            
            # The Timer command in the user's code relies on this!
            exec_globals = {
                "get_input": lambda m: simpledialog.askstring("Input", m),
                "start_timer": self.start_timer
            }
            exec(py_code, exec_globals)
            sys.stdout = sys.__stdout__
            
            self.box_out.insert(tk.END, out_cap.getvalue() or "Executed Successfully! 🚀")
            self.dopamine_boost()
            
        except Exception as e: 
            sys.stdout = sys.__stdout__
            self.show_notification("Error", str(e), "error")
            self.box_out.insert(tk.END, f"Error: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FocusStudioPro(root)
    root.mainloop()