import customtkinter as ctk
import threading
import time
import datetime
import winsound
import requests
import json
import wave
import struct
import math
import os
from tkinter import messagebox
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ─────────────────────────────────────────────
#  COLORS
# ─────────────────────────────────────────────
BG        = "#0D0D1A"
CARD      = "#13132B"
CARD2     = "#1A1A35"
PURPLE    = "#7C3AED"
PURPLE2   = "#9D5CF6"
CYAN      = "#06B6D4"
CYAN2     = "#22D3EE"
GOLD      = "#F59E0B"
GOLD2     = "#FCD34D"
GREEN     = "#10B981"
RED       = "#EF4444"
TEXT      = "#F1F5F9"
SUBTEXT   = "#94A3B8"
BORDER    = "#2D2D5E"

# ─────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("✨ Multi-Tool Pro")
        self.geometry("950x700")
        self.resizable(True, True)
        self.configure(fg_color=BG)

        self._build_sidebar()
        self._build_content()
        self.show_frame("tasbeh")

    # ── SIDEBAR ──────────────────────────────
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=200, fg_color=CARD, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo
        logo_fr = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_fr.pack(pady=(30, 10), padx=20, fill="x")
        ctk.CTkLabel(logo_fr, text="⚡", font=("Segoe UI", 36)).pack()
        ctk.CTkLabel(logo_fr, text="Multi-Tool Pro",
                     font=("Segoe UI", 16, "bold"), text_color=TEXT).pack()
        ctk.CTkLabel(logo_fr, text="Sizning raqamli yordamchingiz",
                     font=("Segoe UI", 9), text_color=SUBTEXT, wraplength=160).pack(pady=(2,0))

        sep = ctk.CTkFrame(self.sidebar, height=1, fg_color=BORDER)
        sep.pack(fill="x", padx=16, pady=20)

        # Nav buttons
        self.nav_buttons = {}
        nav_items = [
            ("tasbeh",   "📿", "Tasbeh"),
            ("valyuta",  "💱", "Valyuta"),
            ("taymer",   "⏱️", "Taymer"),
            ("budilnik", "⏰", "Budilnik"),
        ]
        for key, icon, label in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"  {icon}  {label}",
                anchor="w",
                font=("Segoe UI", 14),
                fg_color="transparent",
                hover_color=CARD2,
                text_color=SUBTEXT,
                height=50,
                corner_radius=12,
                command=lambda k=key: self.show_frame(k),
            )
            btn.pack(fill="x", padx=12, pady=4)
            self.nav_buttons[key] = btn

        # Time display at bottom
        self.sidebar_time = ctk.CTkLabel(
            self.sidebar, text="", font=("Segoe UI", 13, "bold"),
            text_color=CYAN2)
        self.sidebar_time.pack(side="bottom", pady=20)
        self._update_sidebar_time()

    def _update_sidebar_time(self):
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.sidebar_time.configure(text=f"🕐 {now}")
        self.after(1000, self._update_sidebar_time)

    # ── CONTENT AREA ─────────────────────────
    def _build_content(self):
        self.content = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.content.pack(side="right", fill="both", expand=True)

        self.frames = {}
        self.frames["tasbeh"]   = TasbehFrame(self.content)
        self.frames["valyuta"]  = ValyutaFrame(self.content)
        self.frames["taymer"]   = TaymerFrame(self.content)
        self.frames["budilnik"] = BudilnikFrame(self.content)

        for f in self.frames.values():
            f.place(relwidth=1, relheight=1)

    def show_frame(self, key):
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color=PURPLE, text_color=TEXT)
            else:
                btn.configure(fg_color="transparent", text_color=SUBTEXT)
        self.frames[key].tkraise()


# ══════════════════════════════════════════════
#  1.  TASBEH (COUNTER)
# ══════════════════════════════════════════════
class TasbehFrame(ctk.CTkFrame):
    COLORS  = [CYAN, PURPLE2, GOLD, GREEN, RED, CYAN2]
    TARGETS = [33, 99, 100, 500, 1000]

    def __init__(self, parent):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.count       = 0
        self.target      = 33
        self.total_count = 0
        self.color_idx   = 0
        self.done        = False   # True when target reached
        self._build()

    def _build(self):
        # Header
        ctk.CTkLabel(self, text="📿  Tasbeh",
                     font=("Segoe UI", 26, "bold"), text_color=TEXT).pack(pady=(26, 4))
        ctk.CTkLabel(self, text="Maqsadga yetganda to'xtaydi — yangi maqsad tanlab davom eting",
                     font=("Segoe UI", 11), text_color=SUBTEXT).pack()

        # ── Target row ─────────
        tgt_fr = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14)
        tgt_fr.pack(pady=12, padx=60, fill="x")

        hdr = ctk.CTkFrame(tgt_fr, fg_color="transparent")
        hdr.pack(padx=16, pady=(12, 6), fill="x")
        ctk.CTkLabel(hdr, text="🎯  Maqsad tanlang:",
                     font=("Segoe UI", 12, "bold"), text_color=SUBTEXT).pack(side="left")
        self.target_lbl = ctk.CTkLabel(hdr, text=f"Hozirgi: {self.target}",
                                        font=("Segoe UI", 12, "bold"), text_color=GOLD2)
        self.target_lbl.pack(side="right")

        btn_row = ctk.CTkFrame(tgt_fr, fg_color="transparent")
        btn_row.pack(padx=12, pady=(0, 12))
        self._tgt_btns = {}
        for v in self.TARGETS:
            b = ctk.CTkButton(
                btn_row, text=str(v), width=88, height=40,
                corner_radius=10, font=("Segoe UI", 14, "bold"),
                fg_color=PURPLE if v == self.target else CARD2,
                hover_color=PURPLE2,
                command=lambda t=v: self._set_target(t)
            )
            b.pack(side="left", padx=5)
            self._tgt_btns[v] = b

        # ── Counter display ─────────
        self._disp_fr = ctk.CTkFrame(self, fg_color=CARD, corner_radius=26,
                                      border_width=2, border_color=PURPLE)
        self._disp_fr.pack(pady=8, padx=60, fill="x")

        self.count_lbl = ctk.CTkLabel(
            self._disp_fr, text="0", font=("Segoe UI", 96, "bold"), text_color=GOLD2)
        self.count_lbl.pack(pady=(18, 0))

        self.prog_lbl = ctk.CTkLabel(
            self._disp_fr, text=f"0 / {self.target}",
            font=("Segoe UI", 14), text_color=SUBTEXT)
        self.prog_lbl.pack(pady=(0, 6))

        self.progress = ctk.CTkProgressBar(
            self._disp_fr, width=340, height=14,
            fg_color=CARD2, progress_color=GOLD)
        self.progress.pack(pady=(0, 18))
        self.progress.set(0)

        # ── TAP button ─────────
        self.tap_btn = ctk.CTkButton(
            self, text="📿  BOSING!", height=85,
            font=("Segoe UI", 24, "bold"),
            fg_color=PURPLE, hover_color=PURPLE2, corner_radius=24,
            command=self._tap)
        self.tap_btn.pack(padx=60, pady=10, fill="x")

        # ── "Yangi boshlash" button (hidden initially) ───
        self.new_btn = ctk.CTkButton(
            self, text="🎉  Maqsad bajarildi!  —  Yangi boshlash", height=85,
            font=("Segoe UI", 20, "bold"),
            fg_color=GREEN, hover_color="#059669", corner_radius=24,
            command=self._new_round)
        # NOT packed yet — shown only when done

        # ── Bottom controls ─────────
        bot_fr = ctk.CTkFrame(self, fg_color="transparent")
        bot_fr.pack(pady=4)
        ctk.CTkButton(bot_fr, text="➖1", width=65, height=38,
                       fg_color=CARD2, hover_color=RED, corner_radius=10,
                       font=("Segoe UI", 14, "bold"),
                       command=self._decrement).pack(side="left", padx=5)
        ctk.CTkButton(bot_fr, text="🔄 Reset", width=110, height=38,
                       fg_color=CARD2, hover_color=RED, corner_radius=10,
                       font=("Segoe UI", 12),
                       command=self._reset).pack(side="left", padx=5)
        self.total_lbl = ctk.CTkLabel(
            bot_fr, text="Jami: 0",
            font=("Segoe UI", 13), text_color=SUBTEXT)
        self.total_lbl.pack(side="left", padx=14)

    # ── helpers ──────────────────────────────────
    def _set_target(self, t):
        if self.done:
            return   # locked until new_round
        self.target = t
        self.target_lbl.configure(text=f"Hozirgi: {t}")
        for v, b in self._tgt_btns.items():
            b.configure(fg_color=PURPLE if v == t else CARD2)
        ratio = self.count / t if t else 0
        self.prog_lbl.configure(text=f"{self.count} / {t}")
        self.progress.set(min(ratio, 1.0))

    def _tap(self):
        if self.done:
            return
        self.count       += 1
        self.total_count += 1
        t     = self.target
        ratio = self.count / t if t else 0

        self.count_lbl.configure(text=str(self.count))
        self.prog_lbl.configure(text=f"{self.count} / {t}")
        self.progress.set(min(ratio, 1.0))
        self.total_lbl.configure(text=f"Jami: {self.total_count}")

        # Color flash
        accent = self.COLORS[self.color_idx % len(self.COLORS)]
        self.tap_btn.configure(fg_color=accent)
        self.count_lbl.configure(text_color=accent)
        self.after(120, lambda: (
            self.tap_btn.configure(fg_color=PURPLE),
            self.count_lbl.configure(text_color=GOLD2)
        ))

        # Target reached — STOP
        if self.count >= t:
            self._complete()

    def _complete(self):
        """Target reached: lock tap button, show 'Yangi boshlash'."""
        self.done = True
        self.progress.set(1.0)
        self.progress.configure(progress_color=GREEN)
        self.count_lbl.configure(text="✅", text_color=GREEN)
        self.prog_lbl.configure(
            text=f"✓ {self.target} ta bajarildi!", )
        self.tap_btn.pack_forget()
        self.new_btn.pack(padx=60, pady=10, fill="x")
        try:
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
        except:
            pass

    def _new_round(self):
        """Hide 'Yangi boshlash', reset counter, unlock tap button."""
        self.done = False
        self.count = 0
        self.color_idx += 1
        self.count_lbl.configure(text="0", text_color=GOLD2)
        self.prog_lbl.configure(text=f"0 / {self.target}")
        self.progress.set(0)
        self.progress.configure(progress_color=GOLD)
        self.new_btn.pack_forget()
        self.tap_btn.pack(padx=60, pady=10, fill="x")

    def _decrement(self):
        if self.done or self.count <= 0:
            return
        self.count -= 1
        t = self.target
        self.count_lbl.configure(text=str(self.count))
        self.prog_lbl.configure(text=f"{self.count} / {t}")
        self.progress.set(self.count / t if t else 0)

    def _reset(self):
        self.done        = False
        self.count       = 0
        self.total_count = 0
        self.color_idx   = 0
        self.count_lbl.configure(text="0", text_color=GOLD2)
        self.prog_lbl.configure(text=f"0 / {self.target}")
        self.progress.set(0)
        self.progress.configure(progress_color=GOLD)
        self.total_lbl.configure(text="Jami: 0")
        # Ensure tap_btn visible, new_btn hidden
        self.new_btn.pack_forget()
        self.tap_btn.pack(padx=60, pady=10, fill="x")


# ══════════════════════════════════════════════
#  2.  VALYUTA CONVERTER
# ══════════════════════════════════════════════
class ValyutaFrame(ctk.CTkFrame):
    CURRENCIES = [
        "USD","EUR","GBP","JPY","CNY","RUB","KZT","UZS",
        "AED","SAR","TRY","KRW","INR","CAD","AUD","CHF",
        "SEK","NOK","DKK","BRL","MXN","ZAR","SGD","HKD",
    ]

    def __init__(self, parent):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.rates   = {}
        self.loading = False
        self._build()
        self._fetch_rates()

    def _build(self):
        ctk.CTkLabel(self, text="💱  Valyuta Konverter",
                     font=("Segoe UI", 24, "bold"), text_color=TEXT).pack(pady=(30,5))
        ctk.CTkLabel(self, text="Haqiqiy kurslar (ExchangeRate-API)",
                     font=("Segoe UI",12), text_color=SUBTEXT).pack()

        # Status bar
        self.status_lbl = ctk.CTkLabel(self, text="⏳ Kurslar yuklanmoqda...",
                                        font=("Segoe UI",11), text_color=GOLD2)
        self.status_lbl.pack(pady=6)

        # Input card
        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=20)
        card.pack(padx=40, pady=8, fill="x")

        row1 = ctk.CTkFrame(card, fg_color="transparent")
        row1.pack(padx=20, pady=(20,8), fill="x")
        ctk.CTkLabel(row1, text="Miqdor:", font=("Segoe UI",12),
                     text_color=SUBTEXT).pack(side="left")
        self.amount_entry = ctk.CTkEntry(
            row1, width=180, height=42, font=("Segoe UI",16,"bold"),
            fg_color=CARD2, border_color=PURPLE, text_color=TEXT,
            placeholder_text="1.00")
        self.amount_entry.pack(side="left", padx=(12,0))
        self.amount_entry.insert(0, "1")

        row2 = ctk.CTkFrame(card, fg_color="transparent")
        row2.pack(padx=20, pady=8, fill="x")
        ctk.CTkLabel(row2, text="Dan:", font=("Segoe UI",12),
                     text_color=SUBTEXT, width=50).pack(side="left")
        self.from_var = ctk.StringVar(value="USD")
        self.from_cb  = ctk.CTkComboBox(row2, variable=self.from_var,
                                         values=self.CURRENCIES, width=140, height=38,
                                         font=("Segoe UI",13), fg_color=CARD2,
                                         border_color=CYAN, button_color=CYAN,
                                         command=lambda _: self._convert())
        self.from_cb.pack(side="left", padx=(8,0))

        ctk.CTkButton(row2, text="⇄", width=42, height=38, fg_color=PURPLE,
                       hover_color=PURPLE2, font=("Segoe UI",16,"bold"),
                       corner_radius=10, command=self._swap).pack(side="left", padx=12)

        self.to_var = ctk.StringVar(value="UZS")
        self.to_cb  = ctk.CTkComboBox(row2, variable=self.to_var,
                                       values=self.CURRENCIES, width=140, height=38,
                                       font=("Segoe UI",13), fg_color=CARD2,
                                       border_color=CYAN, button_color=CYAN,
                                       command=lambda _: self._convert())
        self.to_cb.pack(side="left")

        # Result
        res_fr = ctk.CTkFrame(card, fg_color=CARD2, corner_radius=14)
        res_fr.pack(padx=20, pady=16, fill="x")
        self.result_lbl = ctk.CTkLabel(res_fr, text="—",
                                        font=("Segoe UI",36,"bold"), text_color=GOLD2)
        self.result_lbl.pack(pady=18)
        self.rate_lbl   = ctk.CTkLabel(res_fr, text="",
                                        font=("Segoe UI",11), text_color=SUBTEXT)
        self.rate_lbl.pack(pady=(0,12))

        ctk.CTkButton(card, text="🔄 Hisoblash", height=44, font=("Segoe UI",14,"bold"),
                       fg_color=PURPLE, hover_color=PURPLE2, corner_radius=12,
                       command=self._convert).pack(padx=20, pady=(0,20), fill="x")

        # Quick view table
        ctk.CTkLabel(self, text="📊 Asosiy kurslar (1 USD)",
                     font=("Segoe UI",14,"bold"), text_color=CYAN2).pack(pady=(16,6))

        tbl_frame = ctk.CTkScrollableFrame(self, fg_color=CARD, corner_radius=16,
                                            height=180)
        tbl_frame.pack(padx=40, fill="x", pady=(0,16))
        self.tbl_frame = tbl_frame
        self.rate_labels = {}

        pairs_show = ["EUR","GBP","UZS","RUB","CNY","JPY","AED","KZT",
                      "TRY","INR","KRW","CHF"]
        cols = 4
        for i, cur in enumerate(pairs_show):
            r, c = divmod(i, cols)
            cell = ctk.CTkFrame(tbl_frame, fg_color=CARD2, corner_radius=10)
            cell.grid(row=r, column=c, padx=6, pady=5, sticky="ew")
            tbl_frame.grid_columnconfigure(c, weight=1)
            ctk.CTkLabel(cell, text=cur, font=("Segoe UI",11,"bold"),
                         text_color=CYAN2).pack(pady=(6,0))
            lbl = ctk.CTkLabel(cell, text="...", font=("Segoe UI",12),
                                text_color=TEXT)
            lbl.pack(pady=(0,6))
            self.rate_labels[cur] = lbl

    def _fetch_rates(self):
        def fetch():
            try:
                r = requests.get(
                    "https://api.exchangerate-api.com/v4/latest/USD",
                    timeout=8)
                data = r.json()
                self.rates = data.get("rates", {})
                self.after(0, self._on_rates_loaded)
            except Exception as e:
                self.after(0, lambda: self.status_lbl.configure(
                    text=f"❌ Xato: {e}", text_color=RED))
        threading.Thread(target=fetch, daemon=True).start()

    def _on_rates_loaded(self):
        date = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
        self.status_lbl.configure(
            text=f"✅ Ma'lumot yangilandi: {date}", text_color=GREEN)
        for cur, lbl in self.rate_labels.items():
            val = self.rates.get(cur, 0)
            lbl.configure(text=f"{val:,.2f}")
        self._convert()

    def _convert(self):
        if not self.rates:
            return
        try:
            amount = float(self.amount_entry.get() or 1)
        except ValueError:
            self.result_lbl.configure(text="❌ Xato", text_color=RED)
            return
        frm = self.from_var.get()
        to  = self.to_var.get()
        r_frm = self.rates.get(frm, 1)
        r_to  = self.rates.get(to,  1)
        result = amount * (r_to / r_frm)
        self.result_lbl.configure(
            text=f"{result:,.4f} {to}", text_color=GOLD2)
        rate = r_to / r_frm
        self.rate_lbl.configure(
            text=f"1 {frm} = {rate:.4f} {to}")

    def _swap(self):
        f, t = self.from_var.get(), self.to_var.get()
        self.from_var.set(t)
        self.to_var.set(f)
        self._convert()


# ══════════════════════════════════════════════
#  3.  TAYMER
# ══════════════════════════════════════════════
class TaymerFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.running   = False
        self.elapsed   = 0.0
        self._thread   = None
        self._stop_evt = threading.Event()
        # Stopwatch
        self.sw_running   = False
        self.sw_elapsed   = 0.0
        self._sw_stop_evt = threading.Event()
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="⏱️  Taymer & Sekundomer",
                     font=("Segoe UI",24,"bold"), text_color=TEXT).pack(pady=(30,5))

        nb = ctk.CTkTabview(self, fg_color=CARD, corner_radius=16,
                            segmented_button_fg_color=CARD2,
                            segmented_button_selected_color=PURPLE,
                            segmented_button_selected_hover_color=PURPLE2)
        nb.pack(padx=30, pady=16, fill="both", expand=True)
        nb.add("⏳ Orqaga hisob")
        nb.add("⏱ Sekundomer")

        self._build_countdown(nb.tab("⏳ Orqaga hisob"))
        self._build_stopwatch(nb.tab("⏱ Sekundomer"))

    # ── COUNTDOWN ─────────────────────
    def _build_countdown(self, parent):
        ctk.CTkLabel(parent, text="Vaqtni kiriting",
                     font=("Segoe UI",13), text_color=SUBTEXT).pack(pady=(20,10))

        inp = ctk.CTkFrame(parent, fg_color="transparent")
        inp.pack()
        for lbl, attr in [("Soat","cd_h"),("Daqiqa","cd_m"),("Soniya","cd_s")]:
            col = ctk.CTkFrame(inp, fg_color="transparent")
            col.pack(side="left", padx=12)
            entry = ctk.CTkEntry(col, width=80, height=55, font=("Segoe UI",24,"bold"),
                                  fg_color=CARD2, border_color=CYAN, text_color=TEXT,
                                  justify="center")
            entry.insert(0,"00")
            entry.pack()
            ctk.CTkLabel(col, text=lbl, font=("Segoe UI",10),
                         text_color=SUBTEXT).pack()
            setattr(self, attr, entry)

        self.cd_display = ctk.CTkLabel(parent, text="00:00:00",
                                        font=("Segoe UI",64,"bold"), text_color=GOLD2)
        self.cd_display.pack(pady=20)

        self.cd_progress = ctk.CTkProgressBar(parent, width=400, height=12,
                                               fg_color=CARD2, progress_color=GOLD)
        self.cd_progress.pack()
        self.cd_progress.set(0)

        btns = ctk.CTkFrame(parent, fg_color="transparent")
        btns.pack(pady=20)
        self.cd_start_btn = ctk.CTkButton(btns, text="▶ Boshlash", width=130,
                                           height=44, font=("Segoe UI",14,"bold"),
                                           fg_color=GREEN, hover_color="#059669",
                                           corner_radius=12,
                                           command=self._cd_start)
        self.cd_start_btn.pack(side="left", padx=8)
        ctk.CTkButton(btns, text="⏹ To'xtatish", width=130, height=44,
                       font=("Segoe UI",14,"bold"), fg_color=RED,
                       hover_color="#B91C1C", corner_radius=12,
                       command=self._cd_stop).pack(side="left", padx=8)
        ctk.CTkButton(btns, text="🔄 Reset", width=100, height=44,
                       font=("Segoe UI",14,"bold"), fg_color=CARD2,
                       hover_color=PURPLE, corner_radius=12,
                       command=self._cd_reset).pack(side="left", padx=8)

    def _cd_start(self):
        if self.running:
            return
        try:
            h = int(self.cd_h.get() or 0)
            m = int(self.cd_m.get() or 0)
            s = int(self.cd_s.get() or 0)
        except ValueError:
            return
        self.cd_total   = h * 3600 + m * 60 + s
        self.cd_remain  = self.cd_total
        if self.cd_total <= 0:
            return
        self.running = True
        self._stop_evt.clear()
        self.cd_start_btn.configure(state="disabled")

        def run():
            while self.cd_remain > 0 and not self._stop_evt.is_set():
                self.after(0, self._cd_update)
                time.sleep(1)
                self.cd_remain -= 1
            if not self._stop_evt.is_set():
                self.after(0, self._cd_done)

        self._thread = threading.Thread(target=run, daemon=True)
        self._thread.start()

    def _cd_update(self):
        h, rem = divmod(self.cd_remain, 3600)
        m, s   = divmod(rem, 60)
        self.cd_display.configure(text=f"{h:02}:{m:02}:{s:02}")
        ratio = 1 - (self.cd_remain / self.cd_total) if self.cd_total else 0
        self.cd_progress.set(ratio)

    def _cd_stop(self):
        self._stop_evt.set()
        self.running = False
        self.cd_start_btn.configure(state="normal")

    def _cd_reset(self):
        self._cd_stop()
        self.cd_display.configure(text="00:00:00", text_color=GOLD2)
        self.cd_progress.set(0)
        for e in [self.cd_h, self.cd_m, self.cd_s]:
            e.delete(0, "end")
            e.insert(0, "00")

    def _cd_done(self):
        self.running = False
        self.cd_start_btn.configure(state="normal")
        self.cd_display.configure(text="✅ Tugadi!", text_color=GREEN)
        self.cd_progress.set(1)

        # ── 1. Create a quick energetic Timer ringtone
        timer_wav = os.path.join(os.getcwd(), "timer_sound.wav")
        sample_rate = 44100
        notes = [(880, 150), (0, 50), (880, 150), (0, 300), 
                 (1046, 150), (0, 50), (1046, 150), (0, 500)]
        try:
            with wave.open(timer_wav, 'w') as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(sample_rate)
                for freq, dur in notes:
                    num_samples = int((dur / 1000.0) * sample_rate)
                    if freq == 0:
                        f.writeframesraw(b'\x00\x00' * num_samples)
                    else:
                        for i in range(num_samples):
                            value = int(32767.0 * math.sin(2.0 * math.pi * freq * (i / float(sample_rate))))
                            f.writeframesraw(struct.pack('<h', value))
            winsound.PlaySound(timer_wav, winsound.SND_FILENAME | winsound.SND_LOOP | winsound.SND_ASYNC)
        except:
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_LOOP | winsound.SND_ASYNC)

        # ── 2. Custom Dialog to stop sound
        def show_dialog():
            dlg = ctk.CTkToplevel(self)
            dlg.title("⏳ Taymer")
            dlg.geometry("380x250")
            dlg.resizable(False, False)
            dlg.configure(fg_color=BG)
            dlg.grab_set()
            dlg.lift()
            dlg.attributes("-topmost", True)

            ctk.CTkLabel(dlg, text="⏳ Vaqt tugadi!", font=("Segoe UI", 28, "bold"), text_color=GREEN).pack(pady=(30, 10))
            ctk.CTkLabel(dlg, text="Taymer o'z nihoyasiga yetdi.", font=("Segoe UI", 14), text_color=TEXT).pack()

            def stop_timer_alarm():
                winsound.PlaySound(None, winsound.SND_PURGE)
                dlg.destroy()

            ctk.CTkButton(
                dlg, text="⏹ Yopish", height=50,
                font=("Segoe UI", 16, "bold"),
                fg_color=CARD2, hover_color=RED,
                corner_radius=12, command=stop_timer_alarm
            ).pack(padx=60, pady=30, fill="x")

        self.after(0, show_dialog)

    # ── STOPWATCH ─────────────────────
    def _build_stopwatch(self, parent):
        self.sw_display = ctk.CTkLabel(parent, text="00:00:00.0",
                                        font=("Segoe UI",64,"bold"), text_color=CYAN2)
        self.sw_display.pack(pady=(40,20))

        btns = ctk.CTkFrame(parent, fg_color="transparent")
        btns.pack(pady=10)
        self.sw_btn = ctk.CTkButton(btns, text="▶ Boshlash", width=150, height=50,
                                     font=("Segoe UI",16,"bold"), fg_color=GREEN,
                                     hover_color="#059669", corner_radius=14,
                                     command=self._sw_toggle)
        self.sw_btn.pack(side="left", padx=10)
        ctk.CTkButton(btns, text="🔄 Reset", width=100, height=50,
                       font=("Segoe UI",14,"bold"), fg_color=CARD2,
                       hover_color=PURPLE, corner_radius=14,
                       command=self._sw_reset).pack(side="left", padx=10)

        self.lap_frame = ctk.CTkScrollableFrame(parent, fg_color=CARD, corner_radius=14,
                                                  height=160)
        self.lap_frame.pack(padx=40, pady=20, fill="x")
        ctk.CTkLabel(self.lap_frame, text="Qo'ng'iroqlar / Laplar:",
                     font=("Segoe UI",11), text_color=SUBTEXT).pack(anchor="w", padx=10, pady=4)
        self.lap_count = 0

        ctk.CTkButton(parent, text="+ Lap qo'shish", height=38,
                       font=("Segoe UI",12), fg_color=CARD2, hover_color=CYAN,
                       corner_radius=10, command=self._sw_lap).pack(padx=40, fill="x")

    def _sw_toggle(self):
        if not self.sw_running:
            self.sw_running = True
            self._sw_stop_evt.clear()
            self.sw_start_time = time.time() - self.sw_elapsed
            self.sw_btn.configure(text="⏸ Pauza", fg_color=GOLD, hover_color="#D97706")
            threading.Thread(target=self._sw_run, daemon=True).start()
        else:
            self.sw_running = False
            self._sw_stop_evt.set()
            self.sw_btn.configure(text="▶ Davom", fg_color=GREEN, hover_color="#059669")

    def _sw_run(self):
        while not self._sw_stop_evt.is_set():
            self.sw_elapsed = time.time() - self.sw_start_time
            self.after(0, self._sw_update)
            time.sleep(0.1)

    def _sw_update(self):
        total = self.sw_elapsed
        h = int(total // 3600)
        m = int((total % 3600) // 60)
        s = int(total % 60)
        ds = int((total * 10) % 10)
        self.sw_display.configure(text=f"{h:02}:{m:02}:{s:02}.{ds}")

    def _sw_reset(self):
        self.sw_running = False
        self._sw_stop_evt.set()
        self.sw_elapsed = 0.0
        self.sw_display.configure(text="00:00:00.0")
        self.sw_btn.configure(text="▶ Boshlash", fg_color=GREEN, hover_color="#059669")
        for w in self.lap_frame.winfo_children()[1:]:
            w.destroy()
        self.lap_count = 0

    def _sw_lap(self):
        if not self.sw_running:
            return
        self.lap_count += 1
        total = self.sw_elapsed
        h = int(total // 3600)
        m = int((total % 3600) // 60)
        s = int(total % 60)
        lap_fr = ctk.CTkFrame(self.lap_frame, fg_color=CARD2, corner_radius=8)
        lap_fr.pack(fill="x", padx=8, pady=3)
        ctk.CTkLabel(lap_fr, text=f"Lap {self.lap_count}",
                     font=("Segoe UI",11,"bold"), text_color=CYAN2,
                     width=60).pack(side="left", padx=8, pady=4)
        ctk.CTkLabel(lap_fr, text=f"{h:02}:{m:02}:{s:02}",
                     font=("Segoe UI",11), text_color=TEXT).pack(side="left")


# ══════════════════════════════════════════════
#  4.  BUDILNIK
# ══════════════════════════════════════════════
class BudilnikFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.alarms  = []
        self._build()
        self._check_loop()

    def _build(self):
        ctk.CTkLabel(self, text="⏰  Budilnik",
                     font=("Segoe UI",24,"bold"), text_color=TEXT).pack(pady=(30,5))
        ctk.CTkLabel(self, text="Uyg'otuvchi soatlarni boshqaring",
                     font=("Segoe UI",12), text_color=SUBTEXT).pack()

        # Current time display
        self.now_lbl = ctk.CTkLabel(self, text="",
                                     font=("Segoe UI",48,"bold"), text_color=CYAN2)
        self.now_lbl.pack(pady=16)
        self.date_lbl = ctk.CTkLabel(self, text="",
                                      font=("Segoe UI",14), text_color=SUBTEXT)
        self.date_lbl.pack()
        self._update_clock()

        # Add alarm card
        add_card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=18)
        add_card.pack(padx=40, pady=20, fill="x")
        ctk.CTkLabel(add_card, text="➕  Yangi budilnik qo'shish",
                     font=("Segoe UI",13,"bold"), text_color=CYAN2).pack(pady=(16,10))

        row = ctk.CTkFrame(add_card, fg_color="transparent")
        row.pack(padx=20, pady=4)

        # Hour / Minute selectors
        for attr, vals, lbl in [
            ("alarm_h", [f"{i:02}" for i in range(24)], "Soat"),
            ("alarm_m", [f"{i:02}" for i in range(60)], "Daqiqa"),
        ]:
            col = ctk.CTkFrame(row, fg_color="transparent")
            col.pack(side="left", padx=10)
            ctk.CTkLabel(col, text=lbl, font=("Segoe UI",10),
                         text_color=SUBTEXT).pack()
            cb = ctk.CTkComboBox(col, values=vals, width=90, height=40,
                                  font=("Segoe UI",16,"bold"),
                                  fg_color=CARD2, border_color=PURPLE,
                                  button_color=PURPLE)
            cb.set("07" if attr == "alarm_h" else "00")
            cb.pack()
            setattr(self, attr, cb)

        # Label entry
        lbl_col = ctk.CTkFrame(row, fg_color="transparent")
        lbl_col.pack(side="left", padx=10)
        ctk.CTkLabel(lbl_col, text="Izoh", font=("Segoe UI",10),
                     text_color=SUBTEXT).pack()
        self.alarm_label = ctk.CTkEntry(lbl_col, width=150, height=40,
                                         font=("Segoe UI",13), fg_color=CARD2,
                                         border_color=PURPLE, placeholder_text="Uyg'onish vaqti")
        self.alarm_label.pack()

        # Sound selector
        row2 = ctk.CTkFrame(add_card, fg_color="transparent")
        row2.pack(padx=20, pady=8)
        ctk.CTkLabel(row2, text="Ovoz:", font=("Segoe UI",11),
                     text_color=SUBTEXT).pack(side="left", padx=(0,8))
        self.sound_var = ctk.StringVar(value="Nokia")
        for s in ["Nokia 🎵", "Happy 🎶", "Pop 🎸"]:
            ctk.CTkRadioButton(row2, text=s, variable=self.sound_var, value=s,
                               font=("Segoe UI",11), text_color=TEXT,
                               fg_color=PURPLE).pack(side="left", padx=8)

        ctk.CTkButton(add_card, text="✅ Budilnik qo'shish", height=44,
                       font=("Segoe UI",14,"bold"), fg_color=PURPLE,
                       hover_color=PURPLE2, corner_radius=12,
                       command=self._add_alarm).pack(padx=20, pady=(8,20), fill="x")

        # Alarms list
        ctk.CTkLabel(self, text="📋  Faol budilniklar",
                     font=("Segoe UI",13,"bold"), text_color=TEXT).pack(anchor="w",
                     padx=44, pady=(8,4))
        self.list_frame = ctk.CTkScrollableFrame(self, fg_color=CARD, corner_radius=16,
                                                   height=160)
        self.list_frame.pack(padx=40, fill="x", pady=(0,16))
        self._empty_lbl = ctk.CTkLabel(self.list_frame, text="Hech qanday budilnik yo'q",
                                        font=("Segoe UI",12), text_color=SUBTEXT)
        self._empty_lbl.pack(pady=20)

    def _update_clock(self):
        now = datetime.datetime.now()
        self.now_lbl.configure(text=now.strftime("%H:%M:%S"))
        days = ["Dushanba","Seshanba","Chorshanba","Payshanba","Juma","Shanba","Yakshanba"]
        months = ["Yanvar","Fevral","Mart","Aprel","May","Iyun",
                  "Iyul","Avgust","Sentyabr","Oktyabr","Noyabr","Dekabr"]
        day_name = days[now.weekday()]
        month_name = months[now.month - 1]
        self.date_lbl.configure(
            text=f"{day_name}, {now.day} {month_name} {now.year}")
        self.after(1000, self._update_clock)

    def _add_alarm(self):
        h  = self.alarm_h.get()
        m  = self.alarm_m.get()
        lb = self.alarm_label.get() or "Budilnik"
        snd = self.sound_var.get()
        alarm = {"time": f"{h}:{m}", "label": lb, "sound": snd,
                 "active": True, "fired": False}
        self.alarms.append(alarm)
        self._refresh_list()

    def _refresh_list(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        if not self.alarms:
            self._empty_lbl = ctk.CTkLabel(self.list_frame,
                                            text="Hech qanday budilnik yo'q",
                                            font=("Segoe UI",12), text_color=SUBTEXT)
            self._empty_lbl.pack(pady=20)
            return
        for i, alarm in enumerate(self.alarms):
            self._alarm_row(i, alarm)

    def _alarm_row(self, idx, alarm):
        row = ctk.CTkFrame(self.list_frame, fg_color=CARD2, corner_radius=12)
        row.pack(fill="x", padx=8, pady=5)
        color = GOLD2 if alarm["active"] else SUBTEXT
        ctk.CTkLabel(row, text=f"⏰ {alarm['time']}",
                     font=("Segoe UI",20,"bold"), text_color=color).pack(side="left",
                     padx=16, pady=10)
        ctk.CTkLabel(row, text=alarm["label"],
                     font=("Segoe UI",12), text_color=TEXT).pack(side="left", padx=4)
        ctk.CTkLabel(row, text=f"🔔 {alarm['sound']}",
                     font=("Segoe UI",10), text_color=SUBTEXT).pack(side="left", padx=8)

        sw = ctk.CTkSwitch(row, text="", width=44,
                            fg_color=CARD, progress_color=GREEN,
                            command=lambda i=idx: self._toggle(i))
        sw.pack(side="right", padx=8)
        if alarm["active"]:
            sw.select()
        else:
            sw.deselect()

        ctk.CTkButton(row, text="🗑", width=36, height=36, fg_color="transparent",
                       hover_color=RED, font=("Segoe UI",16),
                       command=lambda i=idx: self._delete(i)).pack(side="right", padx=4)

    def _toggle(self, idx):
        self.alarms[idx]["active"] = not self.alarms[idx]["active"]
        self.alarms[idx]["fired"]  = False
        self._refresh_list()

    def _delete(self, idx):
        self.alarms.pop(idx)
        self._refresh_list()

    def _check_loop(self):
        now = datetime.datetime.now().strftime("%H:%M")
        for alarm in self.alarms:
            if alarm["active"] and not alarm["fired"] and alarm["time"] == now:
                alarm["fired"] = True
                self._ring(alarm)
        self.after(1000, self._check_loop)

    def _ring(self, alarm):
        C4,D4,E4,F4,G4,A4,B4 = 262,294,330,349,392,440,494
        C5,D5,E5,F5,G5,A5    = 523,587,659,698,784,880
        P = 0

        SONGS = {
            "Nokia": [
                (E5,125),(D5,125),(F4,250),(G4,250),(P,80),
                (D5,125),(C5,125),(E4,250),(G4,250),(P,80),
                (D5,125),(C5,125),(A4,250),(C5,250),(P,80),
                (G4,500),(P,120),
                (E5,125),(D5,125),(F4,250),(G4,250),(P,80),
                (D5,125),(C5,125),(E4,250),(G4,250),(P,80),
                (D5,125),(C5,125),(A4,500),(P,300),
            ],
            "Happy": [
                (C4,200),(C4,80),(D4,260),(C4,260),(F4,260),(E4,520),(P,80),
                (C4,200),(C4,80),(D4,260),(C4,260),(G4,260),(F4,520),(P,80),
                (C4,200),(C4,80),(C5,260),(A4,260),(F4,260),(E4,260),(D4,260),(P,80),
                (A5,200),(A5,80),(A4,260),(F4,260),(G4,260),(F4,520),(P,300),
            ],
            "Pop": [
                (E5,160),(E5,160),(P,80),(E5,160),(P,80),(C5,160),(E5,160),(P,80),
                (G5,320),(P,200),(G4,320),(P,200),
                (C5,240),(G4,160),(P,80),(E4,240),(A4,160),(B4,160),
                (A5,160),(A5,160),(G5,160),(P,80),
                (E5,240),(G5,240),(A5,320),(F5,160),(G5,160),(P,80),
                (E5,320),(C5,160),(D5,160),(B4,320),(P,120),
                (C5,240),(G4,160),(P,80),(E4,240),(A4,160),(B4,160),
                (A5,160),(A5,160),(G5,320),(P,400),
            ],
        }

        label    = alarm["label"]
        t        = alarm["time"]
        key      = alarm["sound"].split()[0]
        notes    = SONGS.get(key, SONGS["Nokia"])

        # ── 1. Dinamik ravishda kompyuter kolonkalari uchun BALAND ovozli WAV fayl yasaymiz
        wav_file = os.path.join(os.getcwd(), "alarm_sound.wav")
        sample_rate = 44100
        
        try:
            with wave.open(wav_file, 'w') as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(sample_rate)
                for freq, dur in notes:
                    num_samples = int((dur / 1000.0) * sample_rate)
                    if freq == 0:
                        f.writeframesraw(b'\x00\x00' * num_samples)
                    else:
                        for i in range(num_samples):
                            # Maksimal balandlikdagi (32767) to'lqin hosil qilamiz
                            value = int(32767.0 * math.sin(2.0 * math.pi * freq * (i / float(sample_rate))))
                            f.writeframesraw(struct.pack('<h', value))
                            
            # ── 2. PlaySound bilan asosiy kolonkadan BALAND ovozda qo'yamiz (Loop bilan)
            winsound.PlaySound(wav_file, winsound.SND_FILENAME | winsound.SND_LOOP | winsound.SND_ASYNC)
        except Exception:
            # Fayl yasashda xato bo'lsa, kompyuterning eng baland default xato ovozini qo'yamiz
            winsound.PlaySound("SystemHand", winsound.SND_ALIAS | winsound.SND_LOOP | winsound.SND_ASYNC)

        # ── 3. To'xtatish oynasini ko'rsatamiz
        def show_dialog():
            dlg = ctk.CTkToplevel(self)
            dlg.title("⏰ Budilnik")
            dlg.geometry("420x280")
            dlg.resizable(False, False)
            dlg.configure(fg_color=BG)
            dlg.grab_set()          # modal
            dlg.lift()
            dlg.attributes("-topmost", True)

            ctk.CTkLabel(dlg, text="⏰  Vaqt bo'ldi!",
                         font=("Segoe UI", 28, "bold"), text_color=GOLD2).pack(pady=(30, 6))
            ctk.CTkLabel(dlg, text=f"{t} — {label}",
                         font=("Segoe UI", 16), text_color=TEXT).pack(pady=(0, 6))
            ctk.CTkLabel(dlg, text="🔔 Melodiya chalinyapti...",
                         font=("Segoe UI", 12), text_color=CYAN2).pack()

            def stop_alarm():
                winsound.PlaySound(None, winsound.SND_PURGE) # Ovozi qirqib tashlash
                dlg.destroy()

            ctk.CTkButton(
                dlg, text="⏹  To'xtatish", height=56,
                font=("Segoe UI", 18, "bold"),
                fg_color=RED, hover_color="#B91C1C",
                corner_radius=16,
                command=stop_alarm
            ).pack(padx=40, pady=24, fill="x")

        self.after(0, show_dialog)


# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.mainloop()