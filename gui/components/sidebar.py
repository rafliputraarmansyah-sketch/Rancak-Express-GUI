import os
import customtkinter as ctk
from PIL import Image

from gui import theme


class Sidebar(ctk.CTkFrame):
    # Sidebar navigasi kiri bertema Dark-Orange dengan logo resmi, tagline, dan live status.

    MENU_ITEMS = (
        ("tracking", "1.  Lacak Paket & Rute BFS"),
        ("multidrop", "2.  Rute Multi-Paket"),
        ("crud_add", "3.  Tambah Paket Baru"),
        ("crud_update", "4.  Update Status Paket"),
        ("crud_archive", "5.  Selesai / Batalkan"),
        ("log", "6.  Riwayat Log"),
        ("sim_graph", "7.  Simulasi Graf"),
        ("benchmark", "8.  Benchmark 5.000 Data"),
        ("inventory", "9.  Daftar Paket Aktif"),
    )

    def __init__(self, master, on_select, on_exit):
        super().__init__(
            master,
            width=255,
            corner_radius=0,
            fg_color=theme.BG_SIDEBAR,
        )
        self.pack_propagate(False)
        self.on_select = on_select
        self.on_exit = on_exit
        self.buttons: dict[str, ctk.CTkButton] = {}
        self.active_key: str = "tracking"
        self._logo_image: ctk.CTkImage | None = None

        self._build_branding()
        self._build_live_status()
        self._build_navigation()
        self._build_footer()

    def _build_branding(self):
        brand_card = ctk.CTkFrame(
            self,
            fg_color=theme.BG_DARK,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        brand_card.pack(fill="x", padx=14, pady=(14, 10))

        if os.path.exists(theme.LOGO_PATH):
            img = Image.open(theme.LOGO_PATH)
            w, h = img.size
            target_w = 196
            target_h = max(90, int(target_w * (h / w)))
            self._logo_image = ctk.CTkImage(
                light_image=img,
                dark_image=img,
                size=(target_w, target_h),
            )
            lbl_logo = ctk.CTkLabel(brand_card, text="", image=self._logo_image)
            lbl_logo.pack(padx=8, pady=(8, 4))
        else:
            lbl_text = ctk.CTkLabel(
                brand_card,
                text=theme.APP_SHORT_NAME,
                font=theme.ui_font(18, "bold"),
                text_color=theme.ORANGE,
            )
            lbl_text.pack(padx=10, pady=(12, 2))

        lbl_tag = ctk.CTkLabel(
            brand_card,
            text=theme.TAGLINE,
            font=theme.ui_font(10, "bold"),
            text_color=theme.ORANGE_SOFT,
        )
        lbl_tag.pack(padx=8, pady=(0, 8))

    def _build_live_status(self):
        stat_card = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=10,
            border_width=1,
            border_color=theme.BORDER,
        )
        stat_card.pack(fill="x", padx=14, pady=(0, 10))

        hdr = ctk.CTkLabel(
            stat_card,
            text="INVENTARIS HASH TABLE LIVE",
            font=theme.ui_font(10, "bold"),
            text_color=theme.ORANGE,
            anchor="w",
        )
        hdr.pack(fill="x", padx=10, pady=(8, 2))

        self.lbl_count = ctk.CTkLabel(
            stat_card,
            text="Aktif: -  |  Cap: -",
            font=theme.mono_font(11, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        )
        self.lbl_count.pack(fill="x", padx=10, pady=0)

        self.lbl_lf = ctk.CTkLabel(
            stat_card,
            text="Load Factor: -  |  Log: 0",
            font=theme.mono_font(10, "normal"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
        )
        self.lbl_lf.pack(fill="x", padx=10, pady=(1, 4))

        self.lf_bar = ctk.CTkProgressBar(
            stat_card,
            height=6,
            corner_radius=3,
            fg_color=theme.BG_DARK,
            progress_color=theme.ORANGE,
        )
        self.lf_bar.set(0.0)
        self.lf_bar.pack(fill="x", padx=10, pady=(0, 9))

    def _build_navigation(self):
        lbl_nav = ctk.CTkLabel(
            self,
            text="MENU OPERASIONAL (1–9)",
            font=theme.ui_font(10, "bold"),
            text_color=theme.TEXT_DIM,
            anchor="w",
        )
        lbl_nav.pack(fill="x", padx=18, pady=(2, 4))

        nav_container = ctk.CTkFrame(self, fg_color="transparent")
        nav_container.pack(fill="both", expand=True, padx=12, pady=0)

        for key, label in self.MENU_ITEMS:
            btn = ctk.CTkButton(
                nav_container,
                text=label,
                anchor="w",
                height=32,
                corner_radius=8,
                font=theme.ui_font(12, "normal"),
                fg_color="transparent",
                hover_color=theme.BG_CARD_ALT,
                text_color=theme.TEXT_SECONDARY,
                command=lambda k=key: self.on_select(k),
            )
            btn.pack(fill="x", pady=1)
            self.buttons[key] = btn

    def _build_footer(self):
        sep = ctk.CTkFrame(self, height=1, fg_color=theme.BORDER)
        sep.pack(fill="x", padx=14, pady=(6, 8))

        btn_exit = ctk.CTkButton(
            self,
            text="0.  Keluar Aplikasi",
            anchor="w",
            height=36,
            corner_radius=8,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.DANGER_DARK,
            hover_color=theme.DANGER,
            text_color=theme.TEXT_PRIMARY,
            command=self.on_exit,
        )
        btn_exit.pack(fill="x", padx=12, pady=(0, 14))

    def set_active(self, key: str):
        self.active_key = key
        for k, btn in self.buttons.items():
            if k == key:
                btn.configure(
                    fg_color=theme.ORANGE,
                    hover_color=theme.ORANGE_HOVER,
                    text_color=theme.TEXT_PRIMARY,
                    font=theme.ui_font(12, "bold"),
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    hover_color=theme.BG_CARD_ALT,
                    text_color=theme.TEXT_SECONDARY,
                    font=theme.ui_font(12, "normal"),
                )

    def update_stats(self, stats: dict):
        self.lbl_count.configure(
            text=f"Aktif: {stats['size']:,}  |  Cap: {stats['capacity']:,}"
        )
        self.lbl_lf.configure(
            text=f"LF: {stats['load_factor']:.4f}  |  Log: {stats['log_count']}"
        )
        ratio = min(1.0, stats["load_factor"] / max(0.01, stats["max_load_factor"]))
        self.lf_bar.set(ratio)
        if stats["load_factor"] >= 0.72:
            self.lf_bar.configure(progress_color=theme.WARNING)
        else:
            self.lf_bar.configure(progress_color=theme.ORANGE)
