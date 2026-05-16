import tkinter as tk
from tkinter import font as tkfont, messagebox
import threading
import requests

BG = "#0a0e1a"
CARD = "#111827"
ACCENT = "#2196f3"
GREEN = "#22c55e"
RED = "#ef4444"
FG = "#e2e8f0"


class TelegramSender(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Telegram Message Sender")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.geometry("540x560")
        self._build()

    def _build(self):
        tk.Label(self, text="✈  Telegram Messenger", bg=BG, fg=FG,
                 font=tkfont.Font(family="Helvetica", size=20, weight="bold")).pack(pady=(24,4))
        tk.Label(self, text="Send messages via Telegram Bot API", bg=BG, fg="#64748b",
                 font=tkfont.Font(family="Helvetica", size=11)).pack(pady=(0,16))

        card = tk.Frame(self, bg=CARD, padx=30, pady=24)
        card.pack(padx=24, fill="x")

        lf = tkfont.Font(family="Helvetica", size=11)
        ef = tkfont.Font(family="Helvetica", size=13)

        # Bot Token
        tk.Label(card, text="Bot Token:", bg=CARD, fg="#94a3b8", font=lf).pack(anchor="w")
        self.token_var = tk.StringVar(value="YOUR_BOT_TOKEN")
        tk.Entry(card, textvariable=self.token_var, width=46, font=ef,
                 bg="#1e293b", fg=FG, insertbackground=FG, relief="flat",
                 show="*").pack(fill="x", pady=(4,14), ipady=6)

        # Chat ID
        tk.Label(card, text="Chat ID / Username:", bg=CARD, fg="#94a3b8", font=lf).pack(anchor="w")
        self.chatid_var = tk.StringVar(value="@your_username")
        tk.Entry(card, textvariable=self.chatid_var, width=46, font=ef,
                 bg="#1e293b", fg=FG, insertbackground=FG, relief="flat").pack(fill="x", pady=(4,14), ipady=6)

        # Parse mode
        parse_f = tk.Frame(card, bg=CARD)
        parse_f.pack(fill="x", pady=(0,10))
        tk.Label(parse_f, text="Format:", bg=CARD, fg="#94a3b8", font=lf).pack(side="left", padx=(0,10))
        self.parse_mode = tk.StringVar(value="HTML")
        for mode in ["HTML", "Markdown", "None"]:
            tk.Radiobutton(parse_f, text=mode, variable=self.parse_mode, value=mode,
                           bg=CARD, fg=FG, selectcolor=ACCENT, activebackground=CARD,
                           font=lf).pack(side="left", padx=6)

        # Message
        tk.Label(card, text="Message:", bg=CARD, fg="#94a3b8", font=lf).pack(anchor="w")
        self.msg_text = tk.Text(card, height=6, font=ef, bg="#1e293b", fg=FG,
                                insertbackground=FG, relief="flat", padx=10, pady=8, wrap="word")
        self.msg_text.pack(fill="x", pady=(4,14))
        self.msg_text.insert("end", "Hello from Python! 🐍")

        # Silent mode
        self.silent_var = tk.BooleanVar(value=False)
        tk.Checkbutton(card, text="Send silently (no notification)", variable=self.silent_var,
                       bg=CARD, fg=FG, selectcolor=ACCENT, activebackground=CARD, font=lf).pack(anchor="w")

        # Buttons
        btn_f = tk.Frame(self, bg=BG)
        btn_f.pack(pady=16)
        tk.Button(btn_f, text="📤  Send Message", command=self._send,
                  bg=ACCENT, fg=FG, relief="flat",
                  font=tkfont.Font(family="Helvetica", size=13, weight="bold"),
                  padx=24, pady=10, cursor="hand2").pack(side="left", padx=8)
        tk.Button(btn_f, text="🔍  Get Chat ID", command=self._get_updates,
                  bg="#374151", fg=FG, relief="flat",
                  font=tkfont.Font(family="Helvetica", size=12),
                  padx=16, pady=10, cursor="hand2").pack(side="left", padx=8)

        self.status = tk.Label(self, text="", bg=BG, fg=GREEN,
                               font=tkfont.Font(family="Helvetica", size=11))
        self.status.pack()

    def _send(self):
        token  = self.token_var.get().strip()
        chatid = self.chatid_var.get().strip()
        msg    = self.msg_text.get("1.0", "end").strip()
        if not all([token, chatid, msg]):
            messagebox.showwarning("Missing", "Fill all fields")
            return
        self.status.config(text="Sending...", fg=ACCENT)
        threading.Thread(target=self._do_send, args=(token, chatid, msg), daemon=True).start()

    def _do_send(self, token, chatid, msg):
        try:
            pm = None if self.parse_mode.get() == "None" else self.parse_mode.get()
            data = {"chat_id": chatid, "text": msg, "disable_notification": self.silent_var.get()}
            if pm:
                data["parse_mode"] = pm
            r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json=data, timeout=10)
            if r.status_code == 200:
                self.status.config(text="✅ Message sent successfully!", fg=GREEN)
            else:
                self.status.config(text=f"❌ Error {r.status_code}: {r.json().get('description','')}", fg=RED)
        except Exception as e:
            self.status.config(text=f"❌ {e}", fg=RED)

    def _get_updates(self):
        token = self.token_var.get().strip()
        if not token:
            messagebox.showwarning("Missing", "Enter bot token first")
            return
        try:
            r = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=8)
            data = r.json()
            if data.get("ok") and data.get("result"):
                ids = set()
                for upd in data["result"]:
                    chat = upd.get("message", {}).get("chat", {})
                    if chat:
                        ids.add(f"{chat.get('first_name','')} → {chat.get('id','')}")
                messagebox.showinfo("Chat IDs Found", "\n".join(ids) or "No recent chats found")
            else:
                messagebox.showinfo("Updates", "No updates found. Send a message to your bot first.")
        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    TelegramSender().mainloop()
