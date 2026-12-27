import threading
import customtkinter as ctk

from gui import theme
from gui.components.metric_charts import BenchmarkChartCanvas
from gui.service import RancakExpressService


class BenchmarkView(ctk.CTkFrame):
    """
    Halaman Menu 8: Benchmark Hash Table (5.000 Data: Sebelum vs Sesudah Dynamic Resizing)
    dengan tabel metrik perbandingan lengkap dan grafik batang kustom.
    """

    def __init__(self, master, service: RancakExpressService):
        super().__init__(master, fg_color="transparent")
        self.service = service
        self._running = False
        self._metric_cells: dict[str, tuple[ctk.CTkLabel, ctk.CTkLabel]] = {}
        self._build_ui()

    def _build_ui(self):
        # Header Aksi Benchmark
        top = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        top.pack(fill="x", pady=(0, 12))

        row = ctk.CTkFrame(top, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=14)

        left_info = ctk.CTkFrame(row, fg_color="transparent")
        left_info.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            left_info,
            text="Uji Performa 5.000 Data: Sebelum Resizing vs Sesudah Dynamic Resizing",
            font=theme.ui_font(14, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x")

        self.lbl_prog = ctk.CTkLabel(
            left_info,
            text="Dataset: data/paket_rax.csv  |  Tahapan Kapasitas: 1.009 -> 2.027 -> 4.057 -> 8.117",
            font=theme.mono_font(10, "normal"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
        )
        self.lbl_prog.pack(fill="x", pady=(3, 0))

        self.btn_run = ctk.CTkButton(
            row,
            text="Jalankan Benchmark 5.000 Data",
            width=230,
            height=40,
            corner_radius=8,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.ORANGE,
            hover_color=theme.ORANGE_HOVER,
            command=self.start_benchmark,
        )
        self.btn_run.pack(side="right")

        # Grid Tengah: Kiri Tabel Metrik, Kanan Bar Chart
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, pady=(0, 12))
        body.grid_columnconfigure(0, weight=5)
        body.grid_columnconfigure(1, weight=6)
        body.grid_rowconfigure(0, weight=1)

        # Tabel Perbandingan Metrik
        tbl_card = ctk.CTkFrame(
            body,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        tbl_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        ctk.CTkLabel(
            tbl_card,
            text="Tabel Metrik Perbandingan",
            font=theme.ui_font(13, "bold"),
            text_color=theme.ORANGE,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(12, 8))

        grid_box = ctk.CTkFrame(tbl_card, fg_color=theme.BG_DARK, corner_radius=10)
        grid_box.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        grid_box.grid_columnconfigure(0, weight=3)
        grid_box.grid_columnconfigure(1, weight=2)
        grid_box.grid_columnconfigure(2, weight=2)

        headers = ("Metrik Pengujian", "Sebelum\n(1.009)", "Sesudah\n(8.117)")
        for col_i, htxt in enumerate(headers):
            ctk.CTkLabel(
                grid_box,
                text=htxt,
                font=theme.ui_font(11, "bold"),
                text_color=theme.ORANGE_SOFT if col_i == 2 else theme.TEXT_PRIMARY,
                fg_color=theme.BG_CARD_ALT,
                corner_radius=6,
                height=36,
                anchor="w" if col_i == 0 else "center",
                padx=8,
            ).grid(row=0, column=col_i, sticky="ew", padx=3, pady=(6, 6))

        rows = [
            ("capacity", "Kapasitas Tabel (m)"),
            ("verified", "Data Terverifikasi (n)"),
            ("load_factor", "Load Factor (n / m)"),
            ("collisions", "Jumlah Collision"),
            ("max_chain", "Panjang Rantai Maks."),
            ("insert_ms", "Waktu Insert (ms)"),
            ("search_ms", "Waktu Search 5.000 (ms)"),
        ]
        for r_idx, (key, title) in enumerate(rows, start=1):
            bg_r = theme.BG_INPUT if r_idx % 2 == 1 else theme.BG_DARK
            ctk.CTkLabel(
                grid_box,
                text=title,
                font=theme.ui_font(11, "normal"),
                text_color=theme.TEXT_SECONDARY,
                fg_color=bg_r,
                height=34,
                anchor="w",
                padx=8,
            ).grid(row=r_idx, column=0, sticky="ew", padx=3, pady=2)

            lbl_old = ctk.CTkLabel(
                grid_box,
                text="-",
                font=theme.mono_font(11, "normal"),
                text_color=theme.TEXT_PRIMARY,
                fg_color=bg_r,
                height=34,
            )
            lbl_old.grid(row=r_idx, column=1, sticky="ew", padx=3, pady=2)

            lbl_new = ctk.CTkLabel(
                grid_box,
                text="-",
                font=theme.mono_font(11, "bold"),
                text_color=theme.ORANGE_SOFT,
                fg_color=bg_r,
                height=34,
            )
            lbl_new.grid(row=r_idx, column=2, sticky="ew", padx=3, pady=2)
            self._metric_cells[key] = (lbl_old, lbl_new)

        # Grafik Batang Kanan
        self.chart = BenchmarkChartCanvas(body)
        self.chart.grid(row=0, column=1, sticky="nsew")

        # Kartu Kesimpulan Bawah
        conc = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.ORANGE,
        )
        conc.pack(fill="x")

        self.lbl_conclusion = ctk.CTkLabel(
            conc,
            text="Klik tombol 'Jalankan Benchmark 5.000 Data' di atas untuk memulai pengujian performa real-time.",
            font=theme.ui_font(12, "bold"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
            wraplength=920,
            justify="left",
        )
        self.lbl_conclusion.pack(fill="x", padx=16, pady=12)

    def start_benchmark(self):
        if self._running:
            return
        self._running = True
        self.btn_run.configure(state="disabled", text="Menjalankan Benchmark...")
        self.lbl_conclusion.configure(
            text="Sedang menguji 5.000 paket pada dua konfigurasi HashTable (kapasitas tetap 1.009 vs dinamis 8.117)...",
            text_color=theme.ORANGE_SOFT,
        )

        worker = threading.Thread(target=self._run_worker, daemon=True)
        worker.start()

    def _run_worker(self):
        try:
            result = self.service.jalankan_benchmark()
            self.after(0, lambda: self._apply_result(result))
        except Exception as exc:
            err_msg = str(exc)
            self.after(0, lambda: self._apply_error(err_msg))

    def _apply_result(self, res: dict):
        self._running = False
        self.btn_run.configure(state="normal", text="Jalankan Ulang Benchmark")

        s = res["sebelum"]
        d = res["sesudah"]
        riwayat = " -> ".join(f"{c:,}" for c in res["resize_history"])
        self.lbl_prog.configure(
            text=f"Dataset: {res['dataset_count']:,} paket ({res['csv_name']})  |  Ekspansi: {riwayat}"
        )

        formatted = {
            "capacity": (f"{s['capacity']:,}", f"{d['capacity']:,}"),
            "verified": (f"{s['verified']:,}", f"{d['verified']:,}"),
            "load_factor": (f"{s['load_factor']:.4f}", f"{d['load_factor']:.4f}"),
            "collisions": (f"{s['collisions']:,}", f"{d['collisions']:,}"),
            "max_chain": (f"{s['max_chain']} node", f"{d['max_chain']} node"),
            "insert_ms": (f"{s['insert_ms']:.3f}", f"{d['insert_ms']:.3f}"),
            "search_ms": (f"{s['search_ms']:.3f}", f"{d['search_ms']:.3f}"),
        }
        for key, (v_old, v_new) in formatted.items():
            lbl_old, lbl_new = self._metric_cells[key]
            lbl_old.configure(text=v_old)
            lbl_new.configure(text=v_new)

        self.chart.update_data(res)
        self.lbl_conclusion.configure(
            text=(
                f"KESIMPULAN: Dynamic Resizing memangkas {res['penurunan_collision']:,} tumbukan "
                f"(-{res['persen_penurunan_collision']:.1f}%), menurunkan panjang rantai maks dari "
                f"{s['max_chain']} ke {d['max_chain']} node, dan mempercepat pencarian "
                f"~{res['rasio_kecepatan']:.2f}x."
            ),
            text_color=theme.SUCCESS,
        )

    def _apply_error(self, message: str):
        self._running = False
        self.btn_run.configure(state="normal", text="Jalankan Benchmark 5.000 Data")
        self.lbl_conclusion.configure(text=f"[!] Gagal menjalankan benchmark: {message}", text_color=theme.DANGER)

    def on_show(self):
        pass

    def on_hide(self):
        pass
