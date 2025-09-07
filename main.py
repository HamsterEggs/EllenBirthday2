import tkinter as tk
from tkinter import messagebox
import json, os, random
from datetime import datetime

# Config
DEFAULT_FILENAME = "marcus_ellen_chat.json"
DEFAULT_ME_NAME = "Marcus"
DEFAULT_HER_NAME = "Ellen"
DEFAULT_THEME = "calm"

THEMES = {
    "calm": {
        "bg": "#f0f4f8",
        "panel": "#ffffff",
        "me_bubble": "#d1e7dd",
        "her_bubble": "#f8d7da",
        "text": "#212529",
        "accent": "#0d6efd"
    },
    "vibrant": {
        "bg": "#fff4e6",
        "panel": "#0b1220",
        "me_bubble": "#ffe066",
        "her_bubble": "#ff6b6b",
        "text": "#ffffff",
        "accent": "#fbbf24"
    }
}

def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def ensure_file(path):
    d = os.path.dirname(path)
    if d and not os.path.exists(d):
        os.makedirs(d)

class BirthdayChatApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Birthday Messenger")
        self.geometry("820x620")
        self.minsize(640,480)

        # state
        self.me_name = DEFAULT_ME_NAME
        self.her_name = DEFAULT_HER_NAME
        self.filename = DEFAULT_FILENAME
        self.theme = DEFAULT_THEME
        self.history = []
        self.current_sender = self.her_name  # start as Ellen

        self.configure(bg=THEMES[self.theme]['bg'])
        self._build_ui()
        # starter message
        self.history = [
            {'sender': self.her_name, 'text': "I love you have an amazing day!!! 💖", 'time': timestamp()},
        ]
        self._render_history()

    def _build_ui(self):
        theme = THEMES[self.theme]
        # top bar
        top = tk.Frame(self, bg=theme['panel'], height=64)
        top.pack(fill=tk.X, side=tk.TOP)
        top.pack_propagate(False)

        lbl = tk.Label(top, text=f"{self.her_name}'s Birthday Chat", bg=theme['panel'], fg=theme['text'], font=("Helvetica",16,"bold"))
        lbl.pack(side=tk.LEFT, padx=12)

        btn_frame = tk.Frame(top, bg=theme['panel'])
        btn_frame.pack(side=tk.RIGHT, padx=8)

        # sender toggle button
        self.toggle_btn = tk.Button(btn_frame, text=f"Sender: {self.current_sender}", command=self._toggle_sender)
        self.toggle_btn.pack(side=tk.LEFT, padx=4, pady=8)

        save_btn = tk.Button(btn_frame, text="Save", command=self.save_history)
        load_btn = tk.Button(btn_frame, text="Load", command=self.load_history)
        celebrate_btn = tk.Button(btn_frame, text="Celebrate 🎉", command=self._celebrate)
        theme_btn = tk.Button(btn_frame, text="Theme", command=self._cycle_theme)
        for b in (save_btn, load_btn, celebrate_btn, theme_btn):
            b.pack(side=tk.LEFT, padx=4, pady=8)

        # main chat area
        main = tk.Frame(self, bg=theme['bg'])
        main.pack(fill=tk.BOTH, expand=True)

        self.chat_canvas = tk.Canvas(main, bg=theme['bg'], highlightthickness=0)
        self.v_scroll = tk.Scrollbar(main, orient=tk.VERTICAL, command=self.chat_canvas.yview)
        self.chat_canvas.configure(yscrollcommand=self.v_scroll.set)
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.chat_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.chat_frame = tk.Frame(self.chat_canvas, bg=theme['bg'])
        self.chat_window = self.chat_canvas.create_window((0,0), window=self.chat_frame, anchor='nw')
        self.chat_frame.bind("<Configure>", lambda e: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all")))
        self.chat_canvas.bind("<Configure>", lambda e: self.chat_canvas.itemconfig(self.chat_window, width=e.width))

        # bottom entry
        entry_panel = tk.Frame(self, bg=theme['panel'], height=100)
        entry_panel.pack(fill=tk.X, side=tk.BOTTOM)
        entry_panel.pack_propagate(False)

        self.entry = tk.Text(entry_panel, height=3, wrap=tk.WORD, font=("Helvetica",12))
        self.entry.pack(side=tk.LEFT, padx=12, pady=12, fill=tk.BOTH, expand=True)
        self.entry.bind("<Return>", self._on_enter_pressed)
        self.entry.bind("<Shift-Return>", lambda e: None)

        right_panel = tk.Frame(entry_panel, bg=theme['panel'])
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=8)

        self.send_btn = tk.Button(right_panel, text="Send ▶", width=10, command=self._send_message)
        self.send_btn.pack(pady=(12,6))
        self.typing_label = tk.Label(right_panel, text="", bg=theme['panel'], fg=theme['text'])
        self.typing_label.pack(pady=(6,12))

    def _on_enter_pressed(self, event):
        if event.state & 0x0001:  # shift pressed
            return
        self._send_message()
        return "break"

    def _toggle_sender(self):
        self.current_sender = self.me_name if self.current_sender == self.her_name else self.her_name
        self.toggle_btn.config(text=f"Sender: {self.current_sender}")

    def _send_message(self):
        txt = self.entry.get("1.0", tk.END).strip()
        if not txt:
            return
        t = timestamp()
        self.history.append({'sender': self.current_sender, 'text': txt, 'time': t})
        self.entry.delete("1.0", tk.END)
        self._render_message(self.current_sender, txt, t)
        self.save_history()
        other = self.her_name if self.current_sender == self.me_name else self.me_name
        self.typing_label.config(text=f"{other} is typing...")
        self.after(800, lambda: self.typing_label.config(text=''))
        if any(k in txt.lower() for k in ('happy','birthday','bday')):
            self._celebrate()

    def _render_history(self):
        for w in self.chat_frame.winfo_children():
            w.destroy()
        for msg in self.history:
            self._render_message(msg['sender'], msg['text'], msg['time'])

    def _render_message(self, sender, text, time_str):
        theme = THEMES[self.theme]
        frame = tk.Frame(self.chat_frame, bg=theme['bg'])
        frame.pack(fill=tk.X, pady=0, padx=12, anchor=('e' if sender == self.me_name else 'w'))  # no vertical gap

        is_me = (sender == self.me_name)
        bubble_color = theme['me_bubble'] if is_me else theme['her_bubble']
        avatar_letter = 'M' if is_me else 'E'

        avatar = tk.Canvas(frame, width=38, height=38, bg=theme['bg'], highlightthickness=0)
        avatar.pack(side=('right' if is_me else 'left'), padx=6)
        avatar.create_oval(4,4,34,34, fill=theme['accent'] if is_me else theme['panel'], outline='')
        avatar.create_text(19,19, text=avatar_letter, fill=theme['text'], font=("Helvetica",10,'bold'))

        bubble_holder = tk.Frame(frame, bg=theme['bg'])
        bubble_holder.pack(side=('right' if is_me else 'left'), padx=4)

        c = tk.Canvas(bubble_holder, bg=theme['bg'], bd=0, highlightthickness=0)
        c.pack()

        # Measure text size
        temp = c.create_text(10,10, anchor='nw', text=text, font=("Helvetica",12), width=420, fill=theme['text'])
        bbox = c.bbox(temp)
        if bbox is None:
            bbox = (0,0,100,20)
        x1,y1,x2,y2 = bbox
        c.delete(temp)

        # Measure timestamp
        time_only = time_str.split(' ')[1]
        temp_time = c.create_text(0,0, text=time_only, font=("Helvetica",8))
        tbbox = c.bbox(temp_time)
        c.delete(temp_time)
        if tbbox:
            tx1,ty1,tx2,ty2 = tbbox
            time_height = ty2-ty1
        else:
            time_height = 10

        pad = 10
        # Bubble height = text height + timestamp height
        bubble_height = (y2-y1) + pad*2 + time_height

        # Draw bubble
        c.create_rectangle(x1-pad, y1-pad, x2+pad, y1 + bubble_height, fill=bubble_color, outline='', width=0)

        # Draw text
        c.create_text(10,10, anchor='nw', text=text, font=("Helvetica",12), width=420, fill=theme['text'])

        # Draw timestamp inside bubble bottom-right
        c.create_text(x2+pad-6, y2+pad-2, anchor='se', text=time_only, font=("Helvetica",8), fill="#555")

        self.chat_canvas.update_idletasks()
        self.chat_canvas.yview_moveto(1.0)

    def save_history(self):
        ensure_file(self.filename)
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump({'me_name': self.me_name, 'her_name': self.her_name, 'history': self.history}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def load_history(self):
        if not os.path.exists(self.filename):
            messagebox.showwarning("Not found", f"No history file at {self.filename}")
            return
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.me_name = data.get('me_name', self.me_name)
            self.her_name = data.get('her_name', self.her_name)
            self.history = data.get('history', [])
            self._render_history()
            messagebox.showinfo("Loaded", f"Chat loaded from {self.filename}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _cycle_theme(self):
        self.theme = 'vibrant' if self.theme == 'calm' else 'calm'
        self.configure(bg=THEMES[self.theme]['bg'])
        self.chat_canvas.config(bg=THEMES[self.theme]['bg'])
        self._render_history()

    def _celebrate(self):
        w = self.chat_canvas.winfo_width() or 600
        h = self.chat_canvas.winfo_height() or 400
        particles = []
        for _ in range(40):
            x = random.randint(0, w)
            y = random.randint(-40, 0)
            size = random.randint(6, 12)
            color = random.choice([THEMES[self.theme]['accent'], THEMES[self.theme]['me_bubble'], THEMES[self.theme]['her_bubble']])
            pid = self.chat_canvas.create_oval(x, y, x+size, y+size, fill=color, outline='')
            particles.append(pid)
        self.after(900, lambda: [self.chat_canvas.delete(p) for p in particles])

if __name__ == "__main__":
    app = BirthdayChatApp()
    app.mainloop()

