import customtkinter as ctk

from gui import theme
from gui.components.graph_canvas import CampusGraphCanvas
from gui.service import RancakExpressService


class SimGraphView(ctk.CTkFrame):
    """
    Halaman Menu 7: Simulasi Graf Wilayah Kampus
    - Mode 1: Inspeksi Jalur Kurir (DFS Reachability 14/14 Gedung)
    - Mode 2: Uji Banding Rute BFS (Oranye) vs DFS (Biru Sian)
    """

    def __init__(self, master, service: RancakExpressService):
        super().__init__(master, fg_color="transparent")
        self.service = service
        self._build_ui()

    def _build_ui(self):
        # Bar Kontrol Simulasi Atas
        top = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        top.pack(fill="x", pady=(0, 10))

        row = ctk.CTkFrame(top, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=10)

        self.seg_mode = ctk.CTkSegmentedButton(
            row,
            values=["Inspeksi DFS Reachability", "Uji Banding BFS vs DFS"],
            height=34,
            font=theme.ui_font(11, "bold"),
            selected_color=theme.ORANGE,
            selected_hover_color=theme.ORANGE_HOVER,
            unselected_color=theme.BG_INPUT,
            unselected_hover_color=theme.BG_CARD_ALT,
            fg_color=theme.BG_DARK,
            command=self._on_mode_change,
        )
        self.seg_mode.set("Uji Banding BFS vs DFS")
        self.seg_mode.pack(side="left", padx=(0, 14))

        self.lbl_param = ctk.CTkLabel(
            row,
            text="Gedung Tujuan (dari Pos Utama):",
            font=theme.ui_font(11, "normal"),
            text_color=theme.TEXT_SECONDARY,
        )
        self.lbl_param.pack(side="left", padx=(0, 6))

        self.opt_gedung = ctk.CTkOptionMenu(
            row,
            values=self.service.get_daftar_gedung(include_pos_utama=False),
            width=190,
            height=34,
            fg_color=theme.BG_INPUT,
            button_color=theme.ORANGE,
            button_hover_color=theme.ORANGE_HOVER,
            dropdown_fg_color=theme.BG_CARD,
        )
        self.opt_gedung.set("Asrama Mahasiswa")
        self.opt_gedung.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            row,
            text="Mulai Simulasi",
            width=128,
            height=34,
            corner_radius=8,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.ORANGE,
            hover_color=theme.ORANGE_HOVER,
            command=self._jalankan_simulasi,
        ).pack(side="right")

        # Kanvas Graf Besar
        self.graph_canvas = CampusGraphCanvas(
            self,
            self.service.campus_graph,
            title="Simulasi Traversal Graf Kampus (BFS Oranye vs DFS Biru Sian)",
        )
        self.graph_canvas.pack(fill="both", expand=True, pady=(0, 10))

        # Panel Ringkasan Hasil Bawah
        res_card = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
            height=132,
        )
        res_card.pack(fill="x")
        res_card.pack_propagate(False)

        self.txt_result = ctk.CTkTextbox(
            res_card,
            corner_radius=8,
            font=theme.mono_font(10, "normal"),
            fg_color=theme.BG_DARK,
            text_color=theme.TEXT_PRIMARY,
            border_width=0,
        )
        self.txt_result.pack(fill="both", expand=True, padx=10, pady=10)
        self._set_result_text(
            "Pilih mode simulasi di atas lalu klik 'Mulai Simulasi' untuk melihat animasi "
            "Inspeksi DFS Reachability atau perbandingan jalur BFS vs DFS."
        )

    def _on_mode_change(self, mode: str):
        if mode == "Inspeksi DFS Reachability":
            self.lbl_param.configure(text="Gedung Awal Inspeksi:")
            semua = self.service.get_daftar_gedung(include_pos_utama=True)
            self.opt_gedung.configure(values=semua)
            self.opt_gedung.set("Pos Utama")
        else:
            self.lbl_param.configure(text="Gedung Tujuan (dari Pos Utama):")
            tujuan = self.service.get_daftar_gedung(include_pos_utama=False)
            self.opt_gedung.configure(values=tujuan)
            self.opt_gedung.set("Asrama Mahasiswa")

    def _set_result_text(self, text: str):
        self.txt_result.configure(state="normal")
        self.txt_result.delete("1.0", "end")
        self.txt_result.insert("1.0", text)
        self.txt_result.configure(state="disabled")

    def _jalankan_simulasi(self):
        mode = self.seg_mode.get()
        gedung = self.opt_gedung.get()

        if mode == "Inspeksi DFS Reachability":
            hasil = self.service.simulasi_dfs_inspeksi(gedung)
            status = "TERHUBUNG PENUH" if hasil["terhubung_penuh"] else "TIDAK TERHUBUNG PENUH"
            teks = (
                f"[INSPEKSI DFS REACHABILITY — AWAL: {hasil['gedung_awal'].upper()}]\n"
                f"Keterjangkauan  : {hasil['jumlah_terjangkau']} / {hasil['total_gedung']} gedung ({status})\n"
                f"Akumulasi Jarak : {hasil['total_jarak_inspeksi']} meter\n"
                f"Urutan Kunjungan: {' -> '.join(hasil['urutan_kunjungan'])}"
            )
            self._set_result_text(teks)
            self.graph_canvas.animate_dfs_inspeksi(hasil)
        else:
            hasil = self.service.bandingkan_bfs_dfs("Pos Utama", gedung)
            b = hasil["bfs"]
            d = hasil["dfs"]
            teks = (
                f"[UJI BANDING BFS vs DFS — Pos Utama -> {gedung}]\n"
                f"BFS (Oranye)    : {b['jumlah_transit']} langkah ({b['total_jarak']} m) | Jalur: {' -> '.join(b['jalur_akhir'])}\n"
                f"DFS (Biru Sian) : {d['jumlah_transit']} langkah ({d['total_jarak']} m) | Jalur: {' -> '.join(d['jalur_akhir'])}\n"
                f"Selisih         : BFS {hasil['selisih_transit']} langkah lebih sedikit, selisih jarak {hasil['selisih_jarak']} m | "
                f"Node dikunjungi: BFS={len(b['urutan_kunjungan'])} vs DFS={len(d['urutan_kunjungan'])}"
            )
            self._set_result_text(teks)
            self.graph_canvas.animate_compare_bfs_dfs(hasil)

    def on_show(self):
        pass

    def on_hide(self):
        self.graph_canvas.stop_animation()
