import customtkinter as ctk

from gui import theme
from gui.components.graph_canvas import CampusGraphCanvas
from gui.service import RancakExpressService


class MultiDropView(ctk.CTkFrame):
    """Halaman Menu 2: Rute Multi-Paket (1 Kali Jalan / BFS Multi-Drop Berantai)."""

    def __init__(self, master, service: RancakExpressService):
        super().__init__(master, fg_color="transparent")
        self.service = service
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=0, minsize=385)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        # Kartu Input Multi-Resi
        in_card = ctk.CTkFrame(
            left,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        in_card.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            in_card,
            text="Input Beberapa Nomor Resi (Pisah Koma / Baris)",
            font=theme.ui_font(12, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(12, 6))

        self.txt_resi = ctk.CTkTextbox(
            in_card,
            height=74,
            corner_radius=8,
            font=theme.mono_font(11, "normal"),
            fg_color=theme.BG_INPUT,
            border_width=1,
            border_color=theme.BORDER,
            text_color=theme.TEXT_PRIMARY,
        )
        self.txt_resi.pack(fill="x", padx=14, pady=(0, 8))

        btn_row = ctk.CTkFrame(in_card, fg_color="transparent")
        btn_row.pack(fill="x", padx=14, pady=(0, 10))

        ctk.CTkButton(
            btn_row,
            text="Hitung & Animasi Rute",
            height=34,
            corner_radius=8,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.ORANGE,
            hover_color=theme.ORANGE_HOVER,
            command=self._aksi_hitung,
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        ctk.CTkButton(
            btn_row,
            text="4 Contoh",
            width=86,
            height=34,
            corner_radius=8,
            font=theme.ui_font(11, "normal"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_CARD_ALT,
            border_width=1,
            border_color=theme.BORDER,
            text_color=theme.ORANGE_SOFT,
            command=self._isi_contoh_multi,
        ).pack(side="right")

        self.lbl_warn = ctk.CTkLabel(
            in_card,
            text="",
            font=theme.ui_font(10, "normal"),
            text_color=theme.WARNING,
            anchor="w",
            wraplength=345,
            justify="left",
        )
        self.lbl_warn.pack(fill="x", padx=14, pady=(0, 8))

        # Kartu Ringkasan Muatan
        sum_card = ctk.CTkFrame(
            left,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        sum_card.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            sum_card,
            text="Ringkasan Muatan & Total Rute",
            font=theme.ui_font(12, "bold"),
            text_color=theme.ORANGE,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(10, 4))

        self.lbl_summary = ctk.CTkLabel(
            sum_card,
            text="Belum ada rute multi-paket dihitung.",
            font=theme.mono_font(11, "normal"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
            justify="left",
            wraplength=345,
        )
        self.lbl_summary.pack(fill="x", padx=14, pady=(0, 10))

        # Daftar Pemberhentian Scrollable
        stop_card = ctk.CTkFrame(
            left,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        stop_card.pack(fill="both", expand=True)

        ctk.CTkLabel(
            stop_card,
            text="Urutan Pemberhentian Drop-Off",
            font=theme.ui_font(12, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(10, 4))

        self.scroll_stops = ctk.CTkScrollableFrame(
            stop_card,
            fg_color=theme.BG_DARK,
            corner_radius=8,
        )
        self.scroll_stops.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Kanvas Graf Kanan
        self.graph_canvas = CampusGraphCanvas(
            self,
            self.service.campus_graph,
            title="Peta Rute Multi-Paket Berantai (Pos Utama -> #1 -> #2 -> ...)",
        )
        self.graph_canvas.grid(row=0, column=1, sticky="nsew")

    def _isi_contoh_multi(self):
        samples = self.service.get_sample_resi(4)
        if samples:
            self.txt_resi.delete("1.0", "end")
            self.txt_resi.insert("1.0", ", ".join(samples))
            self._aksi_hitung()

    def _clear_stops(self):
        for widget in self.scroll_stops.winfo_children():
            widget.destroy()

    def _aksi_hitung(self):
        teks = self.txt_resi.get("1.0", "end").strip()
        self._clear_stops()
        if not teks:
            self.lbl_warn.configure(text="[!] Masukkan minimal 1 nomor resi.", text_color=theme.WARNING)
            return

        res = self.service.hitung_rute_multi_paket(teks)
        if res["resi_tidak_ada"]:
            self.lbl_warn.configure(
                text=f"[!] Diabaikan (tidak ditemukan): {', '.join(res['resi_tidak_ada'])}",
                text_color=theme.WARNING,
            )
        else:
            self.lbl_warn.configure(text="")

        if not res["ok"] or res["hasil_rute"] is None:
            self.lbl_summary.configure(
                text="Tidak ada paket aktif yang valid untuk dijadwalkan.",
                text_color=theme.DANGER,
            )
            self.graph_canvas.reset_graph(clear_scenario=True)
            return

        hasil = res["hasil_rute"]
        paket_per_gedung = res["paket_per_gedung"]
        self.lbl_summary.configure(
            text=(
                f"Muatan : {len(res['paket_valid'])} paket ({res['total_berat']:.1f} kg)\n"
                f"Tujuan : {len(hasil['urutan_tujuan'])} gedung unik\n"
                f"Total  : {hasil['total_transit']} langkah | {hasil['total_jarak']} meter"
            ),
            text_color=theme.TEXT_PRIMARY,
        )

        for idx, seg in enumerate(hasil["segmen"], start=1):
            gedung = seg["ke"]
            daftar_pkt = paket_per_gedung.get(gedung, [])
            resi_str = ", ".join(p.resi for p in daftar_pkt)

            item = ctk.CTkFrame(
                self.scroll_stops,
                fg_color=theme.BG_CARD,
                corner_radius=8,
                border_width=1,
                border_color=theme.BORDER,
            )
            item.pack(fill="x", pady=4, padx=2)

            lbl_head = ctk.CTkLabel(
                item,
                text=f"Stop #{idx}: {seg['dari']} -> {gedung}",
                font=theme.ui_font(11, "bold"),
                text_color=theme.ORANGE_SOFT,
                anchor="w",
                wraplength=240,
                justify="left",
            )
            lbl_head.pack(fill="x", padx=10, pady=(6, 1))

            lbl_jalur = ctk.CTkLabel(
                item,
                text=f"Jalur: {' -> '.join(seg['jalur'])} ({seg['jarak']} m)",
                font=theme.ui_font(10, "normal"),
                text_color=theme.TEXT_SECONDARY,
                anchor="w",
                wraplength=240,
                justify="left",
            )
            lbl_jalur.pack(fill="x", padx=10, pady=1)

            lbl_paket = ctk.CTkLabel(
                item,
                text=f"Paket ({len(daftar_pkt)}): {resi_str}",
                font=theme.mono_font(10, "bold"),
                text_color=theme.SUCCESS,
                anchor="w",
                wraplength=240,
                justify="left",
            )
            lbl_paket.pack(fill="x", padx=10, pady=(1, 6))

            def _sync_wrap(event, frame=item, labels=(lbl_head, lbl_jalur, lbl_paket)):
                scaling = frame._get_widget_scaling() if hasattr(frame, "_get_widget_scaling") else 1.0
                lebar_aman = max(180, int((event.width - 28) / max(0.5, scaling)))
                for lbl in labels:
                    lbl.configure(wraplength=lebar_aman)

            item.bind("<Configure>", _sync_wrap)

        self.graph_canvas.animate_multi_drop(hasil, paket_per_gedung)

    def on_show(self):
        pass

    def on_hide(self):
        self.graph_canvas.stop_animation()
