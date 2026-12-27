import tkinter as tk
import customtkinter as ctk

from gui import theme


class BenchmarkChartCanvas(ctk.CTkFrame):
    """
    Komponen grafik batang (Bar Chart) ringan berbasis tk.Canvas
    untuk memvisualisasikan hasil Benchmark Hash Table (Sebelum vs Sesudah Resizing)
    tanpa memerlukan dependensi matplotlib.
    """

    def __init__(self, master):
        super().__init__(
            master,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        self._data: dict | None = None
        self.chart_w = 460
        self.chart_h = 310

        hdr = ctk.CTkLabel(
            self,
            text="Visualisasi Grafik Perbandingan Metrik",
            font=theme.ui_font(13, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        )
        hdr.pack(fill="x", padx=14, pady=(12, 4))

        sub = ctk.CTkLabel(
            self,
            text="Merah: Sebelum Resizing (m = 1.009)   •   Oranye: Sesudah Dynamic Resizing (m = 8.117)",
            font=theme.ui_font(10, "normal"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
        )
        sub.pack(fill="x", padx=14, pady=(0, 8))

        wrap = ctk.CTkFrame(
            self,
            fg_color=theme.BG_DARK,
            corner_radius=10,
            border_width=1,
            border_color=theme.BORDER,
        )
        wrap.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        self.canvas = tk.Canvas(wrap, bg=theme.BG_DARK, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True, padx=4, pady=4)
        self.canvas.bind("<Configure>", self._on_resize)

    def _on_resize(self, event):
        if event.width > 50 and event.height > 50:
            self.chart_w = event.width
            self.chart_h = event.height
            self._render_chart()

    def update_data(self, benchmark_result: dict):
        self._data = benchmark_result
        self._render_chart()

    def _render_chart(self):
        c = self.canvas
        c.delete("all")

        if self._data is None:
            c.create_text(
                self.chart_w / 2,
                self.chart_h / 2,
                text="Klik tombol 'Jalankan Benchmark 5.000 Data'\nuntuk menampilkan grafik perbandingan.",
                fill=theme.TEXT_DIM,
                font=(theme.FONT_UI, 11),
                justify="center",
            )
            return

        sblm = self._data["sebelum"]
        ssdh = self._data["sesudah"]

        groups = [
            (
                "Jumlah Collision (Tumbukan)",
                float(sblm["collisions"]),
                float(ssdh["collisions"]),
                f"{sblm['collisions']:,}",
                f"{ssdh['collisions']:,}",
                f"-{self._data['persen_penurunan_collision']:.1f}%",
            ),
            (
                "Load Factor (n / m)",
                float(sblm["load_factor"]),
                float(ssdh["load_factor"]),
                f"{sblm['load_factor']:.4f}",
                f"{ssdh['load_factor']:.4f}",
                "Optimal <= 0.80",
            ),
            (
                "Panjang Rantai Maksimum (Node)",
                float(sblm["max_chain"]),
                float(ssdh["max_chain"]),
                f"{sblm['max_chain']} node",
                f"{ssdh['max_chain']} node",
                "Rantai pendek",
            ),
            (
                "Waktu Pencarian 5.000 Resi (ms)",
                float(sblm["search_ms"]),
                float(ssdh["search_ms"]),
                f"{sblm['search_ms']:.2f} ms",
                f"{ssdh['search_ms']:.2f} ms",
                f"{self._data['rasio_kecepatan']:.2f}x cepat",
            ),
        ]

        pad_x = 18
        top_y = 14
        slot_h = max(62.0, (self.chart_h - 24) / len(groups))
        bar_left = pad_x + 68
        bar_max_w = max(80.0, self.chart_w - bar_left - 96)

        for idx, (title, v_old, v_new, lbl_old, lbl_new, badge) in enumerate(groups):
            y0 = top_y + idx * slot_h
            max_val = max(v_old, v_new, 0.0001)

            # Judul grup & badge hasil
            c.create_text(
                pad_x,
                y0 + 6,
                text=title,
                fill=theme.TEXT_PRIMARY,
                font=(theme.FONT_UI, 10, "bold"),
                anchor="w",
            )
            c.create_text(
                self.chart_w - pad_x,
                y0 + 6,
                text=badge,
                fill=theme.SUCCESS,
                font=(theme.FONT_MONO, 9, "bold"),
                anchor="e",
            )

            # Bar 1: Sebelum Resizing
            y_b1 = y0 + 21
            w1 = max(6.0, (v_old / max_val) * bar_max_w)
            c.create_text(
                pad_x,
                y_b1 + 7,
                text="Sebelum",
                fill=theme.TEXT_SECONDARY,
                font=(theme.FONT_UI, 9),
                anchor="w",
            )
            c.create_rectangle(
                bar_left,
                y_b1,
                bar_left + bar_max_w,
                y_b1 + 14,
                fill="#191920",
                outline="",
            )
            c.create_rectangle(
                bar_left,
                y_b1,
                bar_left + w1,
                y_b1 + 14,
                fill=theme.DANGER,
                outline="",
            )
            c.create_text(
                bar_left + w1 + 8,
                y_b1 + 7,
                text=lbl_old,
                fill=theme.TEXT_SECONDARY,
                font=(theme.FONT_MONO, 9),
                anchor="w",
            )

            # Bar 2: Sesudah Resizing
            y_b2 = y0 + 40
            w2 = max(6.0, (v_new / max_val) * bar_max_w)
            c.create_text(
                pad_x,
                y_b2 + 7,
                text="Sesudah",
                fill=theme.ORANGE_SOFT,
                font=(theme.FONT_UI, 9, "bold"),
                anchor="w",
            )
            c.create_rectangle(
                bar_left,
                y_b2,
                bar_left + bar_max_w,
                y_b2 + 14,
                fill="#191920",
                outline="",
            )
            c.create_rectangle(
                bar_left,
                y_b2,
                bar_left + w2,
                y_b2 + 14,
                fill=theme.ORANGE,
                outline="",
            )
            c.create_text(
                bar_left + w2 + 8,
                y_b2 + 7,
                text=lbl_new,
                fill=theme.TEXT_PRIMARY,
                font=(theme.FONT_MONO, 9, "bold"),
                anchor="w",
            )
