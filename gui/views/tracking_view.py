import customtkinter as ctk

from gui import theme
from gui.components.graph_canvas import CampusGraphCanvas
from gui.service import RancakExpressService


class TrackingView(ctk.CTkFrame):
    """Halaman Menu 1: Lacak Paket & Rute Pengiriman BFS dengan animasi kurir."""

    def __init__(self, master, service: RancakExpressService):
        super().__init__(master, fg_color="transparent")
        self.service = service
        self._detail_labels: dict[str, ctk.CTkLabel] = {}
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=0, minsize=365)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Panel Kiri: Pencarian & Detail Paket
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        # Kartu Pencarian
        search_card = ctk.CTkFrame(
            left,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        search_card.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            search_card,
            text="Cari Paket Aktif (Hash Table O(1))",
            font=theme.ui_font(13, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(12, 6))

        row_in = ctk.CTkFrame(search_card, fg_color="transparent")
        row_in.pack(fill="x", padx=14, pady=(0, 8))

        self.entry_resi = ctk.CTkEntry(
            row_in,
            placeholder_text="Contoh: RAX-2026-0001",
            height=36,
            font=theme.mono_font(12, "normal"),
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER,
            text_color=theme.TEXT_PRIMARY,
        )
        self.entry_resi.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry_resi.bind("<Return>", lambda _e: self._aksi_lacak())

        ctk.CTkButton(
            row_in,
            text="Lacak",
            width=82,
            height=36,
            corner_radius=8,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.ORANGE,
            hover_color=theme.ORANGE_HOVER,
            command=self._aksi_lacak,
        ).pack(side="right")

        row_quick = ctk.CTkFrame(search_card, fg_color="transparent")
        row_quick.pack(fill="x", padx=14, pady=(0, 12))

        ctk.CTkButton(
            row_quick,
            text="Isi Contoh Resi Aktif",
            height=28,
            corner_radius=6,
            font=theme.ui_font(11, "normal"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_CARD_ALT,
            border_width=1,
            border_color=theme.BORDER,
            text_color=theme.ORANGE_SOFT,
            command=self._isi_contoh,
        ).pack(side="left")

        self.lbl_speed = ctk.CTkLabel(
            row_quick,
            text="",
            font=theme.mono_font(10, "bold"),
            text_color=theme.SUCCESS,
        )
        self.lbl_speed.pack(side="right")

        # Kartu Detail Paket
        detail_card = ctk.CTkFrame(
            left,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        detail_card.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            detail_card,
            text="Detail Paket",
            font=theme.ui_font(13, "bold"),
            text_color=theme.ORANGE,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(12, 6))

        fields = (
            ("resi", "Nomor Resi"),
            ("pengirim", "Pengirim"),
            ("penerima", "Penerima"),
            ("gedung", "Gedung Tujuan"),
            ("berat", "Berat Paket"),
            ("status", "Status Saat Ini"),
        )
        for key, label in fields:
            r = ctk.CTkFrame(detail_card, fg_color="transparent")
            r.pack(fill="x", padx=14, pady=3)
            ctk.CTkLabel(
                r,
                text=f"{label}:",
                width=112,
                anchor="w",
                font=theme.ui_font(11, "normal"),
                text_color=theme.TEXT_SECONDARY,
            ).pack(side="left")
            lbl_val = ctk.CTkLabel(
                r,
                text="-",
                anchor="w",
                font=theme.mono_font(11, "bold") if key == "resi" else theme.ui_font(11, "bold"),
                text_color=theme.TEXT_PRIMARY,
                wraplength=205,
                justify="left",
            )
            lbl_val.pack(side="left", fill="x", expand=True)
            self._detail_labels[key] = lbl_val

        ctk.CTkFrame(detail_card, height=6, fg_color="transparent").pack()

        # Kartu Ringkasan Rute BFS
        rute_card = ctk.CTkFrame(
            left,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        rute_card.pack(fill="both", expand=True)

        ctk.CTkLabel(
            rute_card,
            text="Rekomendasi Rute Kurir (BFS)",
            font=theme.ui_font(13, "bold"),
            text_color=theme.ORANGE,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(12, 6))

        self.lbl_rute_jalur = ctk.CTkLabel(
            rute_card,
            text="Masukkan nomor resi untuk melacak rute transit paling sedikit dari Pos Utama.",
            font=theme.ui_font(11, "normal"),
            text_color=theme.TEXT_SECONDARY,
            anchor="nw",
            justify="left",
            wraplength=325,
        )
        self.lbl_rute_jalur.pack(fill="x", padx=14, pady=(0, 8))

        self.lbl_rute_metrik = ctk.CTkLabel(
            rute_card,
            text="",
            font=theme.mono_font(11, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
            justify="left",
        )
        self.lbl_rute_metrik.pack(fill="x", padx=14, pady=(0, 12))

        self.lbl_msg = ctk.CTkLabel(
            rute_card,
            text="",
            font=theme.ui_font(11, "bold"),
            text_color=theme.DANGER,
            anchor="w",
            wraplength=325,
            justify="left",
        )
        self.lbl_msg.pack(fill="x", padx=14, pady=(0, 10))

        # Panel Kanan: Kanvas Graf Interaktif
        self.graph_canvas = CampusGraphCanvas(
            self,
            self.service.campus_graph,
            title="Visualisasi Rute BFS Paket (Pos Utama -> Tujuan)",
        )
        self.graph_canvas.grid(row=0, column=1, sticky="nsew")

    def _isi_contoh(self):
        samples = self.service.get_sample_resi(1)
        if samples:
            self.entry_resi.delete(0, "end")
            self.entry_resi.insert(0, samples[0])
            self._aksi_lacak()

    def _aksi_lacak(self):
        resi = self.entry_resi.get().strip()
        if not resi:
            self.lbl_msg.configure(text="Masukkan nomor resi terlebih dahulu.", text_color=theme.WARNING)
            return

        hasil = self.service.lacak_paket_dan_rute(resi)
        if hasil is None:
            for lbl in self._detail_labels.values():
                lbl.configure(text="-", text_color=theme.TEXT_PRIMARY)
            self.lbl_speed.configure(text="")
            self.lbl_rute_jalur.configure(
                text="Paket tidak ditemukan di inventaris aktif (mungkin sudah selesai/dibatalkan).",
                text_color=theme.TEXT_SECONDARY,
            )
            self.lbl_rute_metrik.configure(text="")
            self.lbl_msg.configure(text=f"[!] Resi '{resi}' tidak ditemukan.", text_color=theme.DANGER)
            self.graph_canvas.reset_graph(clear_scenario=True)
            return

        pkt = hasil["paket"]
        rute = hasil["rute"]
        self.lbl_msg.configure(text="")
        self.lbl_speed.configure(text=f"Ditemukan: {hasil['waktu_us']:.2f} us")

        self._detail_labels["resi"].configure(text=pkt.resi, text_color=theme.ORANGE_SOFT)
        self._detail_labels["pengirim"].configure(text=pkt.pengirim)
        self._detail_labels["penerima"].configure(text=pkt.penerima)
        self._detail_labels["gedung"].configure(text=pkt.gedung_tujuan, text_color=theme.SUCCESS)
        self._detail_labels["berat"].configure(text=f"{pkt.berat:.1f} kg")
        status_col = theme.ORANGE_SOFT if pkt.status == "Dalam Perjalanan" else theme.TEXT_PRIMARY
        self._detail_labels["status"].configure(text=pkt.status, text_color=status_col)

        self.lbl_rute_jalur.configure(
            text=" -> ".join(rute["jalur_akhir"]),
            text_color=theme.TEXT_PRIMARY,
        )
        self.lbl_rute_metrik.configure(
            text=(
                f"Transit : {rute['jumlah_transit']} langkah ({rute['gedung_perantara']} perantara)\n"
                f"Jarak   : {rute['total_jarak']} meter"
            )
        )
        self.graph_canvas.animate_single_bfs(rute["jalur_akhir"], rute["total_jarak"], resi=pkt.resi)

    def on_show(self):
        pass

    def on_hide(self):
        self.graph_canvas.stop_animation()
