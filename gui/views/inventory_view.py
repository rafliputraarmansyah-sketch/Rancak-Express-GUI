import tkinter as tk
from tkinter import ttk
import customtkinter as ctk

from gui import theme
from gui.service import RancakExpressService


class InventoryView(ctk.CTkFrame):
    # Halaman Menu 9: Tabel seluruh paket aktif dari HashTable dengan filter, pagination, dan pintasan lacak.

    PAGE_SIZE = 100

    def __init__(self, master, service: RancakExpressService, on_track_resi=None):
        super().__init__(master, fg_color="transparent")
        self.service = service
        self.on_track_resi = on_track_resi

        self._all_items: list[dict] = []
        self._filtered_items: list[dict] = []
        self._current_page = 1
        self._total_pages = 1

        self._build_ui()

    def _build_ui(self):
        # Bar Pencarian, Filter & Pintasan Lacak
        top = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        top.pack(fill="x", pady=(0, 10))

        row = ctk.CTkFrame(top, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=12)

        self.entry_search = ctk.CTkEntry(
            row,
            placeholder_text="Cari nomor resi, pengirim, atau penerima...",
            height=34,
            font=theme.ui_font(11, "normal"),
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER,
        )
        self.entry_search.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry_search.bind("<KeyRelease>", lambda _e: self._apply_filters(reset_page=True))

        gedung_opts = ["Semua"] + self.service.get_daftar_gedung()
        self.opt_gedung = ctk.CTkOptionMenu(
            row,
            values=gedung_opts,
            width=155,
            height=34,
            font=theme.ui_font(11, "normal"),
            fg_color=theme.BG_INPUT,
            button_color=theme.ORANGE,
            button_hover_color=theme.ORANGE_HOVER,
            dropdown_fg_color=theme.BG_CARD,
            command=lambda _v: self._apply_filters(reset_page=True),
        )
        self.opt_gedung.set("Semua")
        self.opt_gedung.pack(side="left", padx=(0, 8))

        self.opt_status = ctk.CTkOptionMenu(
            row,
            values=["Semua"],
            width=135,
            height=34,
            font=theme.ui_font(11, "normal"),
            fg_color=theme.BG_INPUT,
            button_color=theme.ORANGE,
            button_hover_color=theme.ORANGE_HOVER,
            dropdown_fg_color=theme.BG_CARD,
            command=lambda _v: self._apply_filters(reset_page=True),
        )
        self.opt_status.set("Semua")
        self.opt_status.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            row,
            text="Refresh",
            width=82,
            height=34,
            corner_radius=8,
            font=theme.ui_font(11, "bold"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_CARD_ALT,
            border_width=1,
            border_color=theme.ORANGE,
            text_color=theme.ORANGE_SOFT,
            command=self.refresh_data,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            row,
            text="Lacak di Menu 1",
            width=126,
            height=34,
            corner_radius=8,
            font=theme.ui_font(11, "bold"),
            fg_color=theme.ORANGE,
            hover_color=theme.ORANGE_HOVER,
            text_color=theme.TEXT_PRIMARY,
            command=self._lacak_baris_terpilih,
        ).pack(side="right")

        # Tabel Dark Treeview (selaras dengan LogView)
        table_card = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        table_card.pack(fill="both", expand=True, pady=(0, 10))

        self._configure_treeview_style()

        tree_wrap = tk.Frame(table_card, bg=theme.BG_DARK)
        tree_wrap.pack(fill="both", expand=True, padx=12, pady=12)

        cols = ("no", "bucket", "resi", "pengirim", "penerima", "gedung", "berat", "status")
        self.tree = ttk.Treeview(
            tree_wrap,
            columns=cols,
            show="headings",
            style="DarkRax.Treeview",
        )

        specs = [
            ("no", "No", 52, "center"),
            ("bucket", "Bucket", 72, "center"),
            ("resi", "Nomor Resi", 130, "center"),
            ("pengirim", "Pengirim", 175, "w"),
            ("penerima", "Penerima", 155, "w"),
            ("gedung", "Gedung Tujuan", 155, "w"),
            ("berat", "Berat", 72, "center"),
            ("status", "Status", 130, "center"),
        ]
        for cid, text, width, anchor in specs:
            self.tree.heading(cid, text=text, anchor=anchor)
            self.tree.column(cid, width=width, minwidth=50, anchor=anchor)

        self.tree.tag_configure("perjalanan", foreground=theme.ORANGE_SOFT)
        self.tree.tag_configure("diproses", foreground=theme.TEXT_PRIMARY)
        self.tree.tag_configure("lainnya", foreground=theme.WARNING)
        self.tree.bind("<Double-1>", lambda _e: self._lacak_baris_terpilih())

        vsb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        tree_wrap.grid_rowconfigure(0, weight=1)
        tree_wrap.grid_columnconfigure(0, weight=1)

        # Bar Bawah: Pagination & Ringkasan Data Aktif
        footer = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=10,
            border_width=1,
            border_color=theme.BORDER,
        )
        footer.pack(fill="x")

        f_row = ctk.CTkFrame(footer, fg_color="transparent")
        f_row.pack(fill="x", padx=14, pady=8)

        self.lbl_summary = ctk.CTkLabel(
            f_row,
            text="Menampilkan 0 dari 0 paket aktif",
            font=theme.mono_font(10, "normal"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
        )
        self.lbl_summary.pack(side="left")

        nav = ctk.CTkFrame(f_row, fg_color="transparent")
        nav.pack(side="right")

        self.btn_prev = ctk.CTkButton(
            nav,
            text="Prev",
            width=72,
            height=28,
            corner_radius=6,
            font=theme.ui_font(11, "bold"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_CARD_ALT,
            border_width=1,
            border_color=theme.BORDER,
            text_color=theme.TEXT_PRIMARY,
            command=self._prev_page,
        )
        self.btn_prev.pack(side="left", padx=(0, 8))

        self.lbl_page = ctk.CTkLabel(
            nav,
            text="Hal 1 / 1",
            font=theme.mono_font(11, "bold"),
            text_color=theme.ORANGE_SOFT,
            width=92,
        )
        self.lbl_page.pack(side="left", padx=(0, 8))

        self.btn_next = ctk.CTkButton(
            nav,
            text="Next",
            width=72,
            height=28,
            corner_radius=6,
            font=theme.ui_font(11, "bold"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_CARD_ALT,
            border_width=1,
            border_color=theme.BORDER,
            text_color=theme.TEXT_PRIMARY,
            command=self._next_page,
        )
        self.btn_next.pack(side="left")

    def _configure_treeview_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "DarkRax.Treeview",
            background=theme.BG_DARK,
            foreground=theme.TEXT_PRIMARY,
            fieldbackground=theme.BG_DARK,
            rowheight=28,
            borderwidth=0,
            font=(theme.FONT_UI, 9),
        )
        style.configure(
            "DarkRax.Treeview.Heading",
            background=theme.BG_CARD_ALT,
            foreground=theme.ORANGE_SOFT,
            relief="flat",
            font=(theme.FONT_UI, 9, "bold"),
        )
        style.map(
            "DarkRax.Treeview",
            background=[("selected", theme.ORANGE_GLOW)],
            foreground=[("selected", theme.TEXT_PRIMARY)],
        )

    def refresh_data(self):
        # Ambil ulang seluruh data paket aktif dari HashTable dan perbarui opsi filter status.
        self._all_items = self.service.ambil_semua_paket_aktif()

        status_unik = sorted({item["status"] for item in self._all_items if item["status"]})
        status_opts = ["Semua"] + status_unik
        pilihan_lama = self.opt_status.get()
        self.opt_status.configure(values=status_opts)
        if pilihan_lama in status_opts:
            self.opt_status.set(pilihan_lama)
        else:
            self.opt_status.set("Semua")

        self._apply_filters(reset_page=False)

    def _apply_filters(self, reset_page: bool = True):
        query = self.entry_search.get().strip().lower()
        gedung_sel = self.opt_gedung.get()
        status_sel = self.opt_status.get()

        hasil: list[dict] = []
        for item in self._all_items:
            if gedung_sel != "Semua" and item["gedung_tujuan"] != gedung_sel:
                continue
            if status_sel != "Semua" and item["status"] != status_sel:
                continue
            if query:
                teks = f"{item['resi']} {item['pengirim']} {item['penerima']}".lower()
                if query not in teks:
                    continue
            hasil.append(item)

        self._filtered_items = hasil
        total = len(self._filtered_items)
        self._total_pages = max(1, (total + self.PAGE_SIZE - 1) // self.PAGE_SIZE)

        if reset_page or self._current_page > self._total_pages:
            self._current_page = 1
        elif self._current_page < 1:
            self._current_page = 1

        self._render_page()

    def _render_page(self):
        for row_id in self.tree.get_children():
            self.tree.delete(row_id)

        total = len(self._filtered_items)
        start_idx = (self._current_page - 1) * self.PAGE_SIZE
        end_idx = min(total, start_idx + self.PAGE_SIZE)

        for offset, item in enumerate(self._filtered_items[start_idx:end_idx], start=1):
            nomor = start_idx + offset
            st = item["status"]
            if st == "Dalam Perjalanan":
                tag = "perjalanan"
            elif st == "Diproses":
                tag = "diproses"
            else:
                tag = "lainnya"

            self.tree.insert(
                "",
                "end",
                values=(
                    nomor,
                    item["bucket_idx"],
                    item["resi"],
                    item["pengirim"],
                    item["penerima"],
                    item["gedung_tujuan"],
                    f"{item['berat']:.1f} kg",
                    st,
                ),
                tags=(tag,),
            )

        if total == 0:
            self.lbl_summary.configure(text="Menampilkan 0 dari 0 paket aktif")
        else:
            self.lbl_summary.configure(
                text=f"Menampilkan {start_idx + 1:,}–{end_idx:,} dari {total:,} paket aktif"
            )

        self.lbl_page.configure(text=f"Hal {self._current_page} / {self._total_pages}")
        self.btn_prev.configure(state="normal" if self._current_page > 1 else "disabled")
        self.btn_next.configure(
            state="normal" if self._current_page < self._total_pages else "disabled"
        )

    def _prev_page(self):
        if self._current_page > 1:
            self._current_page -= 1
            self._render_page()

    def _next_page(self):
        if self._current_page < self._total_pages:
            self._current_page += 1
            self._render_page()

    def _lacak_baris_terpilih(self):
        if self.on_track_resi is None:
            return
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        if values and len(values) >= 3:
            self.on_track_resi(str(values[2]))

    def on_show(self):
        self.refresh_data()

    def on_hide(self):
        pass
