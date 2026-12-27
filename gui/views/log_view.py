import tkinter as tk
from tkinter import ttk
import customtkinter as ctk

from gui import theme
from gui.service import RancakExpressService


class LogView(ctk.CTkFrame):
    """Halaman Menu 6: Tabel Riwayat Log Pengiriman dari Linked List DeliveryLog."""

    def __init__(self, master, service: RancakExpressService):
        super().__init__(master, fg_color="transparent")
        self.service = service
        self._build_ui()

    def _build_ui(self):
        # Bar Pencarian & Filter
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
            placeholder_text="Cari nomor resi, penerima, atau gedung...",
            height=34,
            font=theme.ui_font(11, "normal"),
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER,
        )
        self.entry_search.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_search.bind("<KeyRelease>", lambda _e: self.refresh_table())

        self.seg_filter = ctk.CTkSegmentedButton(
            row,
            values=["Semua", "Selesai", "Dibatalkan"],
            height=32,
            font=theme.ui_font(11, "bold"),
            selected_color=theme.ORANGE,
            selected_hover_color=theme.ORANGE_HOVER,
            unselected_color=theme.BG_INPUT,
            unselected_hover_color=theme.BG_CARD_ALT,
            fg_color=theme.BG_DARK,
            command=lambda _v: self.refresh_table(),
        )
        self.seg_filter.set("Semua")
        self.seg_filter.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            row,
            text="Refresh",
            width=88,
            height=34,
            corner_radius=8,
            font=theme.ui_font(11, "bold"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_CARD_ALT,
            border_width=1,
            border_color=theme.ORANGE,
            text_color=theme.ORANGE_SOFT,
            command=self.refresh_table,
        ).pack(side="right")

        # Tabel Dark Treeview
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

        cols = ("no", "waktu", "resi", "pengirim", "penerima", "gedung", "berat", "status", "keterangan")
        self.tree = ttk.Treeview(
            tree_wrap,
            columns=cols,
            show="headings",
            style="DarkRax.Treeview",
        )

        specs = [
            ("no", "No", 44, "center"),
            ("waktu", "Waktu Arsip", 142, "center"),
            ("resi", "Nomor Resi", 122, "center"),
            ("pengirim", "Pengirim", 130, "w"),
            ("penerima", "Penerima", 122, "w"),
            ("gedung", "Gedung Tujuan", 125, "w"),
            ("berat", "Berat", 62, "center"),
            ("status", "Status", 90, "center"),
            ("keterangan", "Keterangan", 220, "w"),
        ]
        for cid, text, width, anchor in specs:
            self.tree.heading(cid, text=text, anchor=anchor)
            self.tree.column(cid, width=width, minwidth=44, anchor=anchor)

        self.tree.tag_configure("selesai", foreground=theme.SUCCESS)
        self.tree.tag_configure("dibatalkan", foreground=theme.DANGER)

        vsb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        tree_wrap.grid_rowconfigure(0, weight=1)
        tree_wrap.grid_columnconfigure(0, weight=1)

        # Footer Status Log
        footer = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=10,
            border_width=1,
            border_color=theme.BORDER,
        )
        footer.pack(fill="x")

        self.lbl_footer = ctk.CTkLabel(
            footer,
            text="",
            font=theme.mono_font(10, "normal"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
        )
        self.lbl_footer.pack(fill="x", padx=14, pady=8)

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

    def refresh_table(self):
        for row_id in self.tree.get_children():
            self.tree.delete(row_id)

        semua_log = self.service.ambil_semua_log()
        query = self.entry_search.get().strip().lower()
        mode_filter = self.seg_filter.get()

        tampil = 0
        for item in semua_log:
            if mode_filter != "Semua" and item["status"] != mode_filter:
                continue
            if query:
                gabungan = (
                    f"{item['resi']} {item['pengirim']} {item['penerima']} "
                    f"{item['gedung_tujuan']} {item['keterangan']}"
                ).lower()
                if query not in gabungan:
                    continue

            tag = "selesai" if item["status"] == "Selesai" else "dibatalkan"
            self.tree.insert(
                "",
                "end",
                values=(
                    item["no"],
                    item["waktu"],
                    item["resi"],
                    item["pengirim"],
                    item["penerima"],
                    item["gedung_tujuan"],
                    f"{item['berat']:.1f} kg",
                    item["status"],
                    item["keterangan"],
                ),
                tags=(tag,),
            )
            tampil += 1

        if len(semua_log) == 0:
            self.lbl_footer.configure(
                text=(
                    f"Linked List DeliveryLog kosong (0 data pada sesi ini). "
                    f"Gunakan Menu 5 untuk mengarsipkan paket.  |  CSV: {self.service.csv_log_path}"
                )
            )
        else:
            self.lbl_footer.configure(
                text=(
                    f"Menampilkan {tampil} dari {len(semua_log)} node pada Linked List DeliveryLog  "
                    f"|  Arsip CSV: {self.service.csv_log_path}"
                )
            )

    def on_show(self):
        self.refresh_table()

    def on_hide(self):
        pass
