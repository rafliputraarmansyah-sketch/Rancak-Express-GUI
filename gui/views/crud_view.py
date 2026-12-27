from tkinter import messagebox
import customtkinter as ctk

from gui import theme
from gui.service import RancakExpressService


class CrudView(ctk.CTkFrame):
    """
    Halaman terpadu untuk Menu 3 (Tambah Paket Baru), Menu 4 (Update Status Paket),
    dan Menu 5 (Selesaikan / Batalkan Paket) dengan panel pemantau kesehatan HashTable.
    """

    TAB_MAP = {
        "crud_add": "3. Tambah Paket",
        "crud_update": "4. Update Status",
        "crud_archive": "5. Selesai / Batalkan",
    }
    REVERSE_TAB_MAP = {v: k for k, v in TAB_MAP.items()}

    def __init__(self, master, service: RancakExpressService, on_data_changed, on_tab_sync):
        super().__init__(master, fg_color="transparent")
        self.service = service
        self.on_data_changed = on_data_changed
        self.on_tab_sync = on_tab_sync
        self._active_archive_resi: str | None = None
        self._active_update_resi: str | None = None
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        # Panel Kiri: Tab Operasi Menu 3, 4, 5
        self.tabview = ctk.CTkTabview(
            self,
            corner_radius=12,
            fg_color=theme.BG_CARD,
            border_width=1,
            border_color=theme.BORDER,
            segmented_button_fg_color=theme.BG_DARK,
            segmented_button_selected_color=theme.ORANGE,
            segmented_button_selected_hover_color=theme.ORANGE_HOVER,
            segmented_button_unselected_color=theme.BG_INPUT,
            segmented_button_unselected_hover_color=theme.BG_CARD_ALT,
            command=self._on_tab_clicked,
        )
        self.tabview.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        tab_add = self.tabview.add(self.TAB_MAP["crud_add"])
        tab_upd = self.tabview.add(self.TAB_MAP["crud_update"])
        tab_arc = self.tabview.add(self.TAB_MAP["crud_archive"])

        self._build_tab_add(tab_add)
        self._build_tab_update(tab_upd)
        self._build_tab_archive(tab_arc)

        # Panel Kanan: Monitor Kesehatan Hash Table & Panduan
        self._build_health_panel()

    def _on_tab_clicked(self):
        tab_name = self.tabview.get()
        key = self.REVERSE_TAB_MAP.get(tab_name)
        if key:
            self.on_tab_sync(key)

    def select_mode(self, mode_key: str):
        tab_name = self.TAB_MAP.get(mode_key)
        if tab_name:
            self.tabview.set(tab_name)
        self._refresh_health()

    # ------------------------------------------------------------------
    # Tab Menu 3: Tambah Paket Baru
    # ------------------------------------------------------------------
    def _build_tab_add(self, parent):
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=6, pady=6)

        ctk.CTkLabel(
            scroll,
            text="Formulir Tambah Paket Baru ke Hash Table",
            font=theme.ui_font(14, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x", pady=(2, 10))

        # Nomor Resi + Saran Otomatis
        ctk.CTkLabel(scroll, text="Nomor Resi", font=theme.ui_font(11, "bold"), text_color=theme.TEXT_SECONDARY, anchor="w").pack(fill="x")
        r_resi = ctk.CTkFrame(scroll, fg_color="transparent")
        r_resi.pack(fill="x", pady=(3, 10))
        self.add_resi = ctk.CTkEntry(
            r_resi,
            placeholder_text="Kosongkan atau klik Saran Otomatis",
            height=34,
            font=theme.mono_font(12, "normal"),
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER,
        )
        self.add_resi.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(
            r_resi,
            text="Saran Otomatis",
            width=125,
            height=34,
            corner_radius=8,
            font=theme.ui_font(11, "bold"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BG_CARD_ALT,
            border_width=1,
            border_color=theme.ORANGE,
            text_color=theme.ORANGE_SOFT,
            command=self._isi_saran_resi,
        ).pack(side="right")

        # Pengirim & Penerima
        ctk.CTkLabel(scroll, text="Nama Pengirim", font=theme.ui_font(11, "bold"), text_color=theme.TEXT_SECONDARY, anchor="w").pack(fill="x")
        self.add_pengirim = ctk.CTkEntry(scroll, placeholder_text="Contoh: Koperasi Mahasiswa", height=34, fg_color=theme.BG_INPUT, border_color=theme.BORDER)
        self.add_pengirim.pack(fill="x", pady=(3, 10))

        ctk.CTkLabel(scroll, text="Nama Penerima", font=theme.ui_font(11, "bold"), text_color=theme.TEXT_SECONDARY, anchor="w").pack(fill="x")
        self.add_penerima = ctk.CTkEntry(scroll, placeholder_text="Contoh: Budi Santoso", height=34, fg_color=theme.BG_INPUT, border_color=theme.BORDER)
        self.add_penerima.pack(fill="x", pady=(3, 10))

        # Gedung Tujuan & Berat
        row_gb = ctk.CTkFrame(scroll, fg_color="transparent")
        row_gb.pack(fill="x", pady=(0, 10))
        row_gb.grid_columnconfigure(0, weight=2)
        row_gb.grid_columnconfigure(1, weight=1)

        f_ged = ctk.CTkFrame(row_gb, fg_color="transparent")
        f_ged.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkLabel(f_ged, text="Gedung Tujuan (13 Gedung)", font=theme.ui_font(11, "bold"), text_color=theme.TEXT_SECONDARY, anchor="w").pack(fill="x")
        daftar_gedung = self.service.get_daftar_gedung(include_pos_utama=False)
        self.add_gedung = ctk.CTkOptionMenu(
            f_ged,
            values=daftar_gedung,
            height=34,
            fg_color=theme.BG_INPUT,
            button_color=theme.ORANGE,
            button_hover_color=theme.ORANGE_HOVER,
            dropdown_fg_color=theme.BG_CARD,
        )
        self.add_gedung.pack(fill="x", pady=(3, 0))

        f_brt = ctk.CTkFrame(row_gb, fg_color="transparent")
        f_brt.grid(row=0, column=1, sticky="ew")
        ctk.CTkLabel(f_brt, text="Berat (kg)", font=theme.ui_font(11, "bold"), text_color=theme.TEXT_SECONDARY, anchor="w").pack(fill="x")
        self.add_berat = ctk.CTkEntry(f_brt, placeholder_text="2.5", height=34, font=theme.mono_font(12, "normal"), fg_color=theme.BG_INPUT, border_color=theme.BORDER)
        self.add_berat.pack(fill="x", pady=(3, 0))

        # Status Awal
        ctk.CTkLabel(scroll, text="Status Awal Paket", font=theme.ui_font(11, "bold"), text_color=theme.TEXT_SECONDARY, anchor="w").pack(fill="x")
        self.add_status_var = ctk.StringVar(value="Diproses")
        r_st = ctk.CTkFrame(scroll, fg_color="transparent")
        r_st.pack(fill="x", pady=(4, 14))
        for st_opt in ("Diproses", "Dalam Perjalanan"):
            ctk.CTkRadioButton(
                r_st,
                text=st_opt,
                variable=self.add_status_var,
                value=st_opt,
                fg_color=theme.ORANGE,
                hover_color=theme.ORANGE_HOVER,
                font=theme.ui_font(11, "normal"),
            ).pack(side="left", padx=(0, 20))

        ctk.CTkButton(
            scroll,
            text="Simpan Paket ke Hash Table",
            height=38,
            corner_radius=8,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.ORANGE,
            hover_color=theme.ORANGE_HOVER,
            command=self._aksi_tambah_paket,
        ).pack(fill="x", pady=(0, 8))

        self.lbl_add_feedback = ctk.CTkLabel(
            scroll,
            text="",
            font=theme.ui_font(11, "bold"),
            anchor="w",
            justify="left",
            wraplength=460,
        )
        self.lbl_add_feedback.pack(fill="x")

    def _isi_saran_resi(self):
        self.add_resi.delete(0, "end")
        self.add_resi.insert(0, self.service.saran_resi_baru())

    def _aksi_tambah_paket(self):
        resi = self.add_resi.get().strip()
        pengirim = self.add_pengirim.get().strip()
        penerima = self.add_penerima.get().strip()
        gedung = self.add_gedung.get()
        berat_raw = self.add_berat.get().strip().replace(",", ".")
        status = self.add_status_var.get()

        if not pengirim or not penerima:
            self.lbl_add_feedback.configure(text="[!] Nama pengirim dan penerima wajib diisi.", text_color=theme.DANGER)
            return

        try:
            berat = float(berat_raw)
            if berat <= 0:
                raise ValueError()
        except ValueError:
            self.lbl_add_feedback.configure(text="[!] Masukkan angka berat paket yang valid (> 0 kg).", text_color=theme.DANGER)
            return

        res = self.service.tambah_paket(resi, pengirim, penerima, gedung, berat, status)
        if not res["ok"]:
            self.lbl_add_feedback.configure(text=f"[!] {res['message']}", text_color=theme.DANGER)
            return

        msg = f"[OK] {res['message']}"
        if res["resized"]:
            msg += (
                f"\n[*] DYNAMIC RESIZING TERPICU: "
                f"{res['kapasitas_sebelum']} -> {res['kapasitas_sesudah']}"
            )
            self.lbl_resize_alert.configure(
                text=f"Resizing otomatis terjadi: {res['kapasitas_sebelum']} -> {res['kapasitas_sesudah']}!",
                text_color=theme.ORANGE_SOFT,
            )

        self.lbl_add_feedback.configure(text=msg, text_color=theme.SUCCESS)
        self.add_resi.delete(0, "end")
        self.add_pengirim.delete(0, "end")
        self.add_penerima.delete(0, "end")
        self.add_berat.delete(0, "end")
        self._refresh_health()
        self.on_data_changed()

    # ------------------------------------------------------------------
    # Tab Menu 4: Update Status Paket
    # ------------------------------------------------------------------
    def _build_tab_update(self, parent):
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(
            wrap,
            text="Perbarui Status Paket Aktif",
            font=theme.ui_font(14, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        r_find = ctk.CTkFrame(wrap, fg_color="transparent")
        r_find.pack(fill="x", pady=(0, 10))
        self.upd_resi = ctk.CTkEntry(
            r_find,
            placeholder_text="Masukkan Nomor Resi (contoh: RAX-2026-0001)",
            height=36,
            font=theme.mono_font(12, "normal"),
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER,
        )
        self.upd_resi.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.upd_resi.bind("<Return>", lambda _e: self._cari_untuk_update())

        ctk.CTkButton(
            r_find,
            text="Cari Paket",
            width=105,
            height=36,
            corner_radius=8,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.ORANGE,
            hover_color=theme.ORANGE_HOVER,
            command=self._cari_untuk_update,
        ).pack(side="right")

        self.lbl_upd_info = ctk.CTkLabel(
            wrap,
            text="Cari nomor resi terlebih dahulu untuk melihat status saat ini.",
            font=theme.mono_font(11, "normal"),
            text_color=theme.TEXT_SECONDARY,
            fg_color=theme.BG_DARK,
            corner_radius=8,
            anchor="w",
            justify="left",
            padx=12,
            pady=10,
            wraplength=450,
        )
        self.lbl_upd_info.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(wrap, text="Pilih Status Baru", font=theme.ui_font(11, "bold"), text_color=theme.TEXT_SECONDARY, anchor="w").pack(fill="x")
        self.upd_status_menu = ctk.CTkOptionMenu(
            wrap,
            values=["Diproses", "Dalam Perjalanan", "Tertunda", "Status Kustom..."],
            height=36,
            fg_color=theme.BG_INPUT,
            button_color=theme.ORANGE,
            button_hover_color=theme.ORANGE_HOVER,
            dropdown_fg_color=theme.BG_CARD,
            command=self._on_upd_status_option,
        )
        self.upd_status_menu.pack(fill="x", pady=(4, 8))

        self.upd_custom_entry = ctk.CTkEntry(
            wrap,
            placeholder_text="Ketik status kustom jika memilih 'Status Kustom...'",
            height=34,
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER,
        )
        self.upd_custom_entry.pack(fill="x", pady=(0, 14))
        self.upd_custom_entry.configure(state="disabled")

        ctk.CTkButton(
            wrap,
            text="Simpan Perubahan Status",
            height=38,
            corner_radius=8,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.ORANGE,
            hover_color=theme.ORANGE_HOVER,
            command=self._aksi_update_status,
        ).pack(fill="x", pady=(0, 10))

        self.lbl_upd_feedback = ctk.CTkLabel(
            wrap,
            text="",
            font=theme.ui_font(11, "bold"),
            anchor="w",
            justify="left",
            wraplength=450,
        )
        self.lbl_upd_feedback.pack(fill="x")

    def _on_upd_status_option(self, val: str):
        if val == "Status Kustom...":
            self.upd_custom_entry.configure(state="normal")
            self.upd_custom_entry.focus()
        else:
            self.upd_custom_entry.delete(0, "end")
            self.upd_custom_entry.configure(state="disabled")

    def _cari_untuk_update(self):
        resi = self.upd_resi.get().strip()
        pkt = self.service.cari_paket(resi)
        if pkt is None:
            self._active_update_resi = None
            self.lbl_upd_info.configure(text=f"[!] Paket '{resi}' tidak ditemukan.", text_color=theme.DANGER)
            return
        self._active_update_resi = pkt.resi
        self.lbl_upd_info.configure(
            text=(
                f"Resi     : {pkt.resi}\n"
                f"Pengirim : {pkt.pengirim}  ->  Penerima: {pkt.penerima}\n"
                f"Tujuan   : {pkt.gedung_tujuan} ({pkt.berat:.1f} kg)\n"
                f"Status   : {pkt.status}"
            ),
            text_color=theme.TEXT_PRIMARY,
        )
        self.lbl_upd_feedback.configure(text="")

    def _aksi_update_status(self):
        resi = self._active_update_resi or self.upd_resi.get().strip()
        if not resi:
            self.lbl_upd_feedback.configure(text="[!] Masukkan nomor resi terlebih dahulu.", text_color=theme.WARNING)
            return

        pil = self.upd_status_menu.get()
        status_baru = self.upd_custom_entry.get().strip() if pil == "Status Kustom..." else pil
        res = self.service.update_status_paket(resi, status_baru)
        if not res["ok"]:
            self.lbl_upd_feedback.configure(text=f"[!] {res['message']}", text_color=theme.DANGER)
            return

        self.lbl_upd_feedback.configure(text=f"[OK] {res['message']}", text_color=theme.SUCCESS)
        self._cari_untuk_update()
        self.on_data_changed()

    # ------------------------------------------------------------------
    # Tab Menu 5: Selesaikan / Batalkan Paket
    # ------------------------------------------------------------------
    def _build_tab_archive(self, parent):
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(
            wrap,
            text="Selesaikan / Batalkan Paket & Arsipkan ke Linked List",
            font=theme.ui_font(14, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        r_find = ctk.CTkFrame(wrap, fg_color="transparent")
        r_find.pack(fill="x", pady=(0, 10))
        self.arc_resi = ctk.CTkEntry(
            r_find,
            placeholder_text="Masukkan Nomor Resi yang akan diselesaikan/dibatalkan",
            height=36,
            font=theme.mono_font(12, "normal"),
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER,
        )
        self.arc_resi.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.arc_resi.bind("<Return>", lambda _e: self._cari_untuk_arsip())

        ctk.CTkButton(
            r_find,
            text="Cari Paket",
            width=105,
            height=36,
            corner_radius=8,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.ORANGE,
            hover_color=theme.ORANGE_HOVER,
            command=self._cari_untuk_arsip,
        ).pack(side="right")

        self.lbl_arc_info = ctk.CTkLabel(
            wrap,
            text="Cari paket aktif untuk meninjau detail sebelum dihapus dari Hash Table.",
            font=theme.mono_font(11, "normal"),
            text_color=theme.TEXT_SECONDARY,
            fg_color=theme.BG_DARK,
            corner_radius=8,
            anchor="w",
            justify="left",
            padx=12,
            pady=10,
            wraplength=450,
        )
        self.lbl_arc_info.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(wrap, text="Tindakan Akhir", font=theme.ui_font(11, "bold"), text_color=theme.TEXT_SECONDARY, anchor="w").pack(fill="x")
        self.arc_action_var = ctk.StringVar(value="Selesai")
        r_act = ctk.CTkFrame(wrap, fg_color="transparent")
        r_act.pack(fill="x", pady=(4, 10))
        ctk.CTkRadioButton(
            r_act,
            text="Selesai Diantar",
            variable=self.arc_action_var,
            value="Selesai",
            fg_color=theme.SUCCESS,
            hover_color=theme.SUCCESS,
            command=self._update_default_ket,
        ).pack(side="left", padx=(0, 20))
        ctk.CTkRadioButton(
            r_act,
            text="Dibatalkan",
            variable=self.arc_action_var,
            value="Dibatalkan",
            fg_color=theme.DANGER,
            hover_color=theme.DANGER_HOVER,
            command=self._update_default_ket,
        ).pack(side="left")

        ctk.CTkLabel(wrap, text="Keterangan Log Arsip", font=theme.ui_font(11, "bold"), text_color=theme.TEXT_SECONDARY, anchor="w").pack(fill="x")
        self.arc_ket = ctk.CTkEntry(
            wrap,
            placeholder_text="Keterangan penerimaan atau alasan pembatalan",
            height=34,
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER,
        )
        self.arc_ket.pack(fill="x", pady=(4, 14))

        self.btn_arc_submit = ctk.CTkButton(
            wrap,
            text="Selesaikan & Arsipkan ke Log",
            height=38,
            corner_radius=8,
            font=theme.ui_font(12, "bold"),
            fg_color=theme.SUCCESS,
            hover_color="#16A34A",
            text_color=theme.BG_DARK,
            command=self._aksi_arsipkan,
        )
        self.btn_arc_submit.pack(fill="x", pady=(0, 10))

        self.lbl_arc_feedback = ctk.CTkLabel(
            wrap,
            text="",
            font=theme.ui_font(11, "bold"),
            anchor="w",
            justify="left",
            wraplength=450,
        )
        self.lbl_arc_feedback.pack(fill="x")

    def _cari_untuk_arsip(self):
        resi = self.arc_resi.get().strip()
        pkt = self.service.cari_paket(resi)
        if pkt is None:
            self._active_archive_resi = None
            self.lbl_arc_info.configure(text=f"[!] Paket '{resi}' tidak ditemukan di inventaris aktif.", text_color=theme.DANGER)
            return
        self._active_archive_resi = pkt.resi
        self.lbl_arc_info.configure(
            text=(
                f"Resi     : {pkt.resi}\n"
                f"Pengirim : {pkt.pengirim}  ->  Penerima: {pkt.penerima}\n"
                f"Tujuan   : {pkt.gedung_tujuan} ({pkt.berat:.1f} kg)\n"
                f"Status   : {pkt.status}"
            ),
            text_color=theme.TEXT_PRIMARY,
        )
        self._update_default_ket()
        self.lbl_arc_feedback.configure(text="")

    def _update_default_ket(self):
        mode = self.arc_action_var.get()
        if mode == "Selesai":
            self.btn_arc_submit.configure(
                text="Selesaikan & Arsipkan ke Log",
                fg_color=theme.SUCCESS,
                hover_color="#16A34A",
                text_color=theme.BG_DARK,
            )
            pkt = self.service.cari_paket(self._active_archive_resi or "")
            default_txt = f"Diterima di {pkt.gedung_tujuan}" if pkt else "Paket diterima di gedung tujuan"
        else:
            self.btn_arc_submit.configure(
                text="Batalkan Paket & Arsipkan ke Log",
                fg_color=theme.DANGER,
                hover_color=theme.DANGER_HOVER,
                text_color=theme.TEXT_PRIMARY,
            )
            default_txt = "Pengiriman dibatalkan atas permintaan pengirim"

        self.arc_ket.delete(0, "end")
        self.arc_ket.insert(0, default_txt)

    def _aksi_arsipkan(self):
        resi = self._active_archive_resi or self.arc_resi.get().strip()
        if not resi:
            self.lbl_arc_feedback.configure(text="[!] Cari nomor resi yang valid terlebih dahulu.", text_color=theme.WARNING)
            return

        status_akhir = self.arc_action_var.get()
        konfirmasi = messagebox.askyesno(
            "Konfirmasi Pengarsipan Paket",
            f"Hapus paket '{resi}' dari Hash Table aktif dan arsipkan dengan status '{status_akhir}' ke Linked List & data/log_selesai.csv?",
        )
        if not konfirmasi:
            return

        res = self.service.arsipkan_paket(resi, status_akhir, self.arc_ket.get())
        if not res["ok"]:
            self.lbl_arc_feedback.configure(text=f"[!] {res['message']}", text_color=theme.DANGER)
            return

        self._active_archive_resi = None
        self.arc_resi.delete(0, "end")
        self.arc_ket.delete(0, "end")
        self.lbl_arc_info.configure(
            text="Paket berhasil diarsipkan. Cari nomor resi lain jika diperlukan.",
            text_color=theme.TEXT_SECONDARY,
        )
        self.lbl_arc_feedback.configure(text=f"[OK] {res['message']}", text_color=theme.SUCCESS)
        self._refresh_health()
        self.on_data_changed()

    # ------------------------------------------------------------------
    # Panel Kanan: Pemantau Kesehatan Hash Table
    # ------------------------------------------------------------------
    def _build_health_panel(self):
        card = ctk.CTkFrame(
            self,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        card.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(
            card,
            text="Status Kesehatan Hash Table",
            font=theme.ui_font(14, "bold"),
            text_color=theme.ORANGE,
            anchor="w",
        ).pack(fill="x", padx=16, pady=(14, 6))

        self.lbl_health_metrics = ctk.CTkLabel(
            card,
            text="",
            font=theme.mono_font(11, "normal"),
            text_color=theme.TEXT_PRIMARY,
            fg_color=theme.BG_DARK,
            corner_radius=10,
            anchor="nw",
            justify="left",
            padx=14,
            pady=12,
        )
        self.lbl_health_metrics.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            card,
            text="Batas Dynamic Resizing (Load Factor <= 0,80)",
            font=theme.ui_font(11, "bold"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
        ).pack(fill="x", padx=16, pady=(0, 4))

        self.health_bar = ctk.CTkProgressBar(
            card,
            height=12,
            corner_radius=6,
            fg_color=theme.BG_DARK,
            progress_color=theme.ORANGE,
        )
        self.health_bar.pack(fill="x", padx=16, pady=(0, 8))

        self.lbl_resize_alert = ctk.CTkLabel(
            card,
            text="Saat load factor > 0,80, tabel otomatis melakukan rehashing ke bilangan prima >= 2x kapasitas.",
            font=theme.ui_font(11, "normal"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
            justify="left",
            wraplength=290,
        )
        self.lbl_resize_alert.pack(fill="x", padx=16, pady=(0, 14))

        info_box = ctk.CTkFrame(
            card,
            fg_color=theme.BG_INPUT,
            corner_radius=10,
            border_width=1,
            border_color=theme.BORDER,
        )
        info_box.pack(fill="x", padx=16, pady=(0, 14))

        ctk.CTkLabel(
            info_box,
            text="Mekanisme Memori Efisien",
            font=theme.ui_font(11, "bold"),
            text_color=theme.ORANGE_SOFT,
            anchor="w",
        ).pack(fill="x", padx=12, pady=(10, 4))

        ctk.CTkLabel(
            info_box,
            text=(
                "• Paket aktif disimpan pada HashTable (Separate Chaining berbasis HashNode).\n"
                "• Paket yang Selesai atau Dibatalkan dihapus dari HashTable (O(1) rata-rata) "
                "lalu dipindahkan ke Linked List DeliveryLog & dicatat ke data/log_selesai.csv."
            ),
            font=theme.ui_font(10, "normal"),
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
            justify="left",
            wraplength=270,
        ).pack(fill="x", padx=12, pady=(0, 10))

    def _refresh_health(self):
        st = self.service.get_inventory_stats()
        riwayat = " -> ".join(str(c) for c in st["resize_history"])
        ambang_n = int(st["capacity"] * st["max_load_factor"])
        self.lbl_health_metrics.configure(
            text=(
                f"Paket Aktif (n)   : {st['size']:,}\n"
                f"Kapasitas (m)     : {st['capacity']:,}\n"
                f"Load Factor (n/m) : {st['load_factor']:.4f}\n"
                f"Ambang Resize     : {ambang_n:,} paket (0.80)\n"
                f"Jumlah Collision  : {st['collisions']:,}\n"
                f"Arsip Log Sesi    : {st['log_count']:,}\n"
                f"Riwayat Kapasitas :\n  {riwayat}"
            )
        )
        self.health_bar.set(min(1.0, st["load_factor"] / max(0.01, st["max_load_factor"])))

    def on_show(self):
        self._refresh_health()

    def on_hide(self):
        pass
