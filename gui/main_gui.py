import os
import sys
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image

# Pastikan root proyek Rancak_Express ada di sys.path saat dijalankan langsung (py gui/main_gui.py)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from gui import theme
from gui.components.sidebar import Sidebar
from gui.service import RancakExpressService
from gui.views.benchmark_view import BenchmarkView
from gui.views.crud_view import CrudView
from gui.views.inventory_view import InventoryView
from gui.views.log_view import LogView
from gui.views.multidrop_view import MultiDropView
from gui.views.sim_graph_view import SimGraphView
from gui.views.tracking_view import TrackingView


class RancakExpressGUI(ctk.CTk):
    # Jendela utama aplikasi desktop Rancak Express (RAX) bertema Dark-Orange.

    PAGE_TITLES = {
        "tracking": "Menu 1 — Lacak Paket & Rute Pengiriman BFS",
        "multidrop": "Menu 2 — Rute Multi-Paket (1 Kali Jalan / Multi-Drop)",
        "crud_add": "Menu 3 — Tambah Paket Baru ke Hash Table",
        "crud_update": "Menu 4 — Update Status Paket Aktif",
        "crud_archive": "Menu 5 — Selesaikan / Batalkan Paket & Arsip Log",
        "log": "Menu 6 — Riwayat Log Pengiriman (Linked List DeliveryLog)",
        "sim_graph": "Menu 7 — Simulasi Graf Wilayah Kampus (DFS & BFS vs DFS)",
        "benchmark": "Menu 8 — Benchmark Hash Table (5.000 Data)",
        "inventory": "Menu 9 — Daftar Inventaris Paket Aktif (Hash Table)",
    }

    def __init__(self, skip_splash: bool = False):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.title(theme.APP_TITLE)
        self.geometry("1280x760")
        self.minsize(1100, 680)
        self.configure(fg_color=theme.BG_DARK)
        self.protocol("WM_DELETE_WINDOW", self._konfirmasi_keluar)

        self.service = RancakExpressService()
        self._views: dict[str, ctk.CTkFrame] = {}
        self._current_view_frame: ctk.CTkFrame | None = None
        self._splash_frame: ctk.CTkFrame | None = None
        self._splash_logo: ctk.CTkImage | None = None
        self._startup_after_id: str | None = None

        if skip_splash:
            self.service.inisialisasi()
            self._build_main_shell()
        else:
            self._show_splash_and_load()

    # ------------------------------------------------------------------
    # Splash Screen Startup (Logo + Tagline + Progress Muat 5.000 Data)
    # ------------------------------------------------------------------
    def _show_splash_and_load(self):
        splash = ctk.CTkFrame(self, fg_color=theme.BG_DARK, corner_radius=0)
        splash.pack(fill="both", expand=True)
        self._splash_frame = splash

        center = ctk.CTkFrame(
            splash,
            fg_color=theme.BG_SIDEBAR,
            corner_radius=16,
            border_width=2,
            border_color=theme.ORANGE,
        )
        center.place(relx=0.5, rely=0.5, anchor="center")

        if os.path.exists(theme.LOGO_PATH):
            img = Image.open(theme.LOGO_PATH)
            w, h = img.size
            target_w = 300
            target_h = max(140, int(target_w * (h / w)))
            self._splash_logo = ctk.CTkImage(light_image=img, dark_image=img, size=(target_w, target_h))
            ctk.CTkLabel(center, text="", image=self._splash_logo).pack(padx=34, pady=(26, 8))

        ctk.CTkLabel(
            center,
            text=theme.TAGLINE,
            font=theme.ui_font(13, "bold"),
            text_color=theme.ORANGE,
        ).pack(padx=24, pady=(0, 14))

        self._splash_status = ctk.CTkLabel(
            center,
            text="Memuat 5.000 data paket & membangun peta kampus...",
            font=theme.ui_font(11, "normal"),
            text_color=theme.TEXT_SECONDARY,
        )
        self._splash_status.pack(padx=24, pady=(0, 8))

        self._splash_bar = ctk.CTkProgressBar(
            center,
            width=300,
            height=8,
            corner_radius=4,
            fg_color=theme.BG_DARK,
            progress_color=theme.ORANGE,
        )
        self._splash_bar.set(0.25)
        self._splash_bar.pack(padx=34, pady=(0, 26))

        self._startup_after_id = self.after(120, self._finish_startup)

    def _finish_startup(self):
        self._startup_after_id = None
        info = self.service.inisialisasi()
        if self._splash_frame is not None:
            self._splash_bar.set(1.0)
            self._splash_status.configure(
                text=f"Siap! {info['jumlah_paket']:,} paket dimuat dalam {info['durasi_ms']:.1f} ms.",
                text_color=theme.SUCCESS,
            )
            self._startup_after_id = self.after(450, self._enter_main_shell)

    def _enter_main_shell(self):
        self._startup_after_id = None
        if self._splash_frame is not None:
            self._splash_frame.destroy()
            self._splash_frame = None
        self._build_main_shell()

    # ------------------------------------------------------------------
    # Kerangka Utama: Sidebar Kiri + Top Bar + Container View Dinamis
    # ------------------------------------------------------------------
    def _build_main_shell(self):
        self.sidebar = Sidebar(
            self,
            on_select=self.show_menu,
            on_exit=self._konfirmasi_keluar,
        )
        self.sidebar.pack(side="left", fill="y")

        # Garis pemisah tipis antara sidebar dan konten utama
        ctk.CTkFrame(self, width=1, fg_color=theme.BORDER, corner_radius=0).pack(
            side="left", fill="y"
        )

        right_area = ctk.CTkFrame(self, fg_color=theme.BG_DARK, corner_radius=0)
        right_area.pack(side="right", fill="both", expand=True)

        # Top Bar Judul Halaman
        top_bar = ctk.CTkFrame(
            right_area,
            height=54,
            corner_radius=0,
            fg_color=theme.BG_SIDEBAR,
        )
        top_bar.pack(fill="x")
        top_bar.pack_propagate(False)

        self.lbl_page_title = ctk.CTkLabel(
            top_bar,
            text="",
            font=theme.ui_font(15, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        )
        self.lbl_page_title.pack(side="left", padx=20)

        self.lbl_top_badge = ctk.CTkLabel(
            top_bar,
            text="Peta: 14 Gedung • 23 Jalur  |  Mode GUI Terisolasi",
            font=theme.mono_font(10, "bold"),
            text_color=theme.ORANGE_SOFT,
            fg_color=theme.BG_CARD,
            corner_radius=8,
            padx=12,
            pady=5,
        )
        self.lbl_top_badge.pack(side="right", padx=18)

        ctk.CTkFrame(right_area, height=1, fg_color=theme.BORDER, corner_radius=0).pack(fill="x")

        # Area Konten View
        self.content_container = ctk.CTkFrame(right_area, fg_color="transparent")
        self.content_container.pack(fill="both", expand=True, padx=16, pady=14)

        # Inisialisasi seluruh View
        self.tracking_view = TrackingView(self.content_container, self.service)
        self.multidrop_view = MultiDropView(self.content_container, self.service)
        self.crud_view = CrudView(
            self.content_container,
            self.service,
            on_data_changed=self.refresh_sidebar_stats,
            on_tab_sync=self._sync_crud_sidebar,
        )
        self.log_view = LogView(self.content_container, self.service)
        self.sim_graph_view = SimGraphView(self.content_container, self.service)
        self.benchmark_view = BenchmarkView(self.content_container, self.service)
        self.inventory_view = InventoryView(
            self.content_container,
            self.service,
            on_track_resi=self._lacak_dari_inventaris,
        )

        self._views = {
            "tracking": self.tracking_view,
            "multidrop": self.multidrop_view,
            "crud_add": self.crud_view,
            "crud_update": self.crud_view,
            "crud_archive": self.crud_view,
            "log": self.log_view,
            "sim_graph": self.sim_graph_view,
            "benchmark": self.benchmark_view,
            "inventory": self.inventory_view,
        }

        self.refresh_sidebar_stats()
        self.show_menu("tracking")

    def _lacak_dari_inventaris(self, resi: str):
        # Pindah ke Menu 1 lalu langsung melacak nomor resi yang dipilih dari Menu 9.
        self.show_menu("tracking")
        self.tracking_view.entry_resi.delete(0, "end")
        self.tracking_view.entry_resi.insert(0, resi)
        self.tracking_view._aksi_lacak()

    def _sync_crud_sidebar(self, mode_key: str):
        self.sidebar.set_active(mode_key)
        self.lbl_page_title.configure(text=self.PAGE_TITLES.get(mode_key, theme.APP_SHORT_NAME))

    def refresh_sidebar_stats(self):
        stats = self.service.get_inventory_stats()
        self.sidebar.update_stats(stats)

    def show_menu(self, key: str):
        target_frame = self._views.get(key)
        if target_frame is None:
            return

        if self._current_view_frame is not None and self._current_view_frame is not target_frame:
            if hasattr(self._current_view_frame, "on_hide"):
                self._current_view_frame.on_hide()  # type: ignore[attr-defined]
            self._current_view_frame.pack_forget()

        if self._current_view_frame is not target_frame:
            target_frame.pack(fill="both", expand=True)
            self._current_view_frame = target_frame

        if key in ("crud_add", "crud_update", "crud_archive"):
            self.crud_view.select_mode(key)

        if hasattr(target_frame, "on_show"):
            target_frame.on_show()  # type: ignore[attr-defined]

        self.sidebar.set_active(key)
        self.lbl_page_title.configure(text=self.PAGE_TITLES.get(key, theme.APP_SHORT_NAME))

    def stop_all_timers(self):
        if self._startup_after_id is not None:
            try:
                self.after_cancel(self._startup_after_id)
            except tk.TclError:
                pass
            self._startup_after_id = None

        for frame in set(self._views.values()):
            if hasattr(frame, "on_hide"):
                try:
                    frame.on_hide()  # type: ignore[attr-defined]
                except tk.TclError:
                    pass

    def _konfirmasi_keluar(self):
        if messagebox.askyesno(
            "Keluar Rancak Express (RAX)",
            "Apakah Anda yakin ingin menutup aplikasi GUI Rancak Express (RAX)?",
        ):
            self.stop_all_timers()
            self.destroy()


def launch_gui():
    app = RancakExpressGUI(skip_splash=False)
    app.mainloop()


if __name__ == "__main__":
    launch_gui()
