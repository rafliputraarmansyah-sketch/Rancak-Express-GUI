import math
import tkinter as tk
import customtkinter as ctk

from core.campus_graph import CampusGraph
from gui import theme


class CampusGraphCanvas(ctk.CTkFrame):
    """
    Kanvas peta wilayah kampus interaktif (14 gedung, 23 jalur berbobot meter)
    dengan mesin animasi pergerakan kurir ~60 FPS untuk:
      - Rute BFS 1 Paket (Menu 1)
      - Rute Multi-Paket / Multi-Drop berantai (Menu 2)
      - Inspeksi DFS Reachability & Perbandingan Overlay BFS vs DFS (Menu 7)
    """

    # Koordinat ternormalisasi (x, y) & posisi label (dy: negatif=atas, positif=bawah)
    NODE_LAYOUT: dict[int, tuple[float, float, int, str]] = {
        0: (0.08, 0.50, 26, "Pos Utama"),
        1: (0.24, 0.34, -24, "Rektorat"),
        2: (0.42, 0.23, -24, "Perpustakaan"),
        3: (0.64, 0.13, -24, "FST"),
        4: (0.25, 0.65, 26, "FEIS"),
        5: (0.43, 0.59, 26, "FSH"),
        6: (0.58, 0.44, -24, "FTK"),
        7: (0.60, 0.67, 26, "FUSH"),
        8: (0.77, 0.52, 26, "FPsi"),
        9: (0.80, 0.25, -24, "Fapertapet"),
        10: (0.41, 0.85, 26, "FDK"),
        11: (0.57, 0.27, -24, "Lab Komputer"),
        12: (0.17, 0.85, 26, "Klinik Kampus"),
        13: (0.92, 0.39, 26, "Asrama Mhs"),
    }

    SPEED_MAP = {"0.5x": 0.5, "1x": 1.0, "2x": 2.0}
    FRAME_MS = 16  # ~60 FPS
    NODE_RADIUS = 14

    def __init__(self, master, campus_graph: CampusGraph, title: str = "Peta Graf Kampus (14 Gedung • 23 Jalur)"):
        super().__init__(
            master,
            fg_color=theme.BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.BORDER,
        )
        self.graph = campus_graph
        self.canvas_w = 720
        self.canvas_h = 460

        # Status animasi & visual
        self._after_id: str | None = None
        self._is_playing = False
        self._is_paused = False
        self._speed_mult = 1.0
        self._show_weights = True
        self._hover_idx: int | None = None

        # Data skenario animasi aktif
        self._mode: str = "idle"  # idle | bfs_single | multi_drop | dfs_inspeksi | compare
        self._last_scenario: tuple | None = None
        self._steps: list[dict] = []  # daftar langkah animasi segmen / pause
        self._step_idx = 0
        self._step_t = 0.0
        self._pause_frames_left = 0

        # State gambar rute
        self._completed_orange_edges: list[tuple[int, int]] = []
        self._completed_cyan_edges: list[tuple[int, int]] = []
        self._active_edge: tuple[int, int, str, float] | None = None  # (u, v, color, progress)
        self._node_states: dict[int, str] = {}  # idx -> idle|orange|cyan|target|arrived
        self._node_badges: dict[int, str] = {}  # idx -> "#1", "1..14", etc.
        self._courier_pos: tuple[float, float, float, str] | None = None  # (nx, ny, angle, color)
        self._pulse_node: tuple[int, float, str] | None = None  # (idx, progress, color)
        self._banner_text = "Siap menampilkan rute pengiriman di peta kampus."
        self._banner_color = theme.TEXT_SECONDARY
        self._legend_mode = "default"

        self._build_ui(title)

    def _build_ui(self, title: str):
        # Header Kanvas
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=12, pady=(10, 6))

        self.lbl_title = ctk.CTkLabel(
            hdr,
            text=title,
            font=theme.ui_font(13, "bold"),
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        )
        self.lbl_title.pack(side="left")

        self.lbl_status_pill = ctk.CTkLabel(
            hdr,
            text="IDLE",
            font=theme.mono_font(10, "bold"),
            text_color=theme.TEXT_SECONDARY,
            fg_color=theme.BG_DARK,
            corner_radius=6,
            padx=8,
            pady=2,
        )
        self.lbl_status_pill.pack(side="right")

        # Container Kanvas
        canvas_wrap = ctk.CTkFrame(
            self,
            fg_color=theme.BG_DARK,
            corner_radius=10,
            border_width=1,
            border_color=theme.BORDER,
        )
        canvas_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        self.canvas = tk.Canvas(
            canvas_wrap,
            bg=theme.BG_DARK,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill="both", expand=True, padx=2, pady=2)
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Leave>", self._on_mouse_leave)

        # Banner Info Live di bawah kanvas
        self.lbl_banner = ctk.CTkLabel(
            self,
            text=self._banner_text,
            font=theme.ui_font(11, "normal"),
            text_color=theme.TEXT_SECONDARY,
            fg_color=theme.BG_INPUT,
            corner_radius=8,
            height=30,
            anchor="w",
            padx=10,
        )
        self.lbl_banner.pack(fill="x", padx=12, pady=(0, 8))

        # Toolbar Kontrol Animasi
        ctrl = ctk.CTkFrame(self, fg_color="transparent")
        ctrl.pack(fill="x", padx=12, pady=(0, 10))

        self.btn_play = ctk.CTkButton(
            ctrl,
            text="Play / Ulangi",
            width=105,
            height=30,
            corner_radius=7,
            font=theme.ui_font(11, "bold"),
            fg_color=theme.ORANGE,
            hover_color=theme.ORANGE_HOVER,
            text_color=theme.TEXT_PRIMARY,
            command=self.replay,
        )
        self.btn_play.pack(side="left", padx=(0, 6))

        self.btn_pause = ctk.CTkButton(
            ctrl,
            text="Pause",
            width=78,
            height=30,
            corner_radius=7,
            font=theme.ui_font(11, "bold"),
            fg_color=theme.BG_CARD_ALT,
            hover_color=theme.BORDER,
            text_color=theme.TEXT_PRIMARY,
            command=self.toggle_pause,
        )
        self.btn_pause.pack(side="left", padx=(0, 6))

        self.btn_reset = ctk.CTkButton(
            ctrl,
            text="Reset Graf",
            width=86,
            height=30,
            corner_radius=7,
            font=theme.ui_font(11, "normal"),
            fg_color=theme.BG_INPUT,
            hover_color=theme.BORDER,
            border_width=1,
            border_color=theme.BORDER,
            text_color=theme.TEXT_SECONDARY,
            command=self.reset_graph,
        )
        self.btn_reset.pack(side="left", padx=(0, 10))

        lbl_spd = ctk.CTkLabel(
            ctrl,
            text="Kecepatan:",
            font=theme.ui_font(11, "normal"),
            text_color=theme.TEXT_SECONDARY,
        )
        lbl_spd.pack(side="left", padx=(4, 4))

        self.seg_speed = ctk.CTkSegmentedButton(
            ctrl,
            values=["0.5x", "1x", "2x"],
            height=28,
            font=theme.mono_font(10, "bold"),
            selected_color=theme.ORANGE,
            selected_hover_color=theme.ORANGE_HOVER,
            unselected_color=theme.BG_INPUT,
            unselected_hover_color=theme.BG_CARD_ALT,
            fg_color=theme.BG_DARK,
            command=self._on_speed_change,
        )
        self.seg_speed.set("1x")
        self.seg_speed.pack(side="left", padx=(0, 10))

        self.sw_weights = ctk.CTkSwitch(
            ctrl,
            text="Label Jarak",
            font=theme.ui_font(11, "normal"),
            text_color=theme.TEXT_SECONDARY,
            progress_color=theme.ORANGE,
            button_color=theme.TEXT_PRIMARY,
            button_hover_color=theme.ORANGE_SOFT,
            command=self._on_toggle_weights,
        )
        self.sw_weights.select()
        self.sw_weights.pack(side="right")

    # ------------------------------------------------------------------
    # Kontrol & Utilitas Koordinat
    # ------------------------------------------------------------------
    def _to_px(self, idx: int) -> tuple[float, float]:
        nx, ny, _, _ = self.NODE_LAYOUT[idx]
        pad_x = 38.0
        pad_y = 34.0
        usable_w = max(120.0, self.canvas_w - 2 * pad_x)
        usable_h = max(120.0, self.canvas_h - 2 * pad_y)
        return pad_x + nx * usable_w, pad_y + ny * usable_h

    def _on_resize(self, event):
        if event.width > 50 and event.height > 50:
            self.canvas_w = event.width
            self.canvas_h = event.height
            self._redraw()

    def _on_speed_change(self, value: str):
        self._speed_mult = self.SPEED_MAP.get(value, 1.0)

    def _on_toggle_weights(self):
        self._show_weights = bool(self.sw_weights.get())
        self._redraw()

    def _on_mouse_move(self, event):
        found: int | None = None
        for idx in range(self.graph.jumlah_vertex):
            px, py = self._to_px(idx)
            if math.hypot(event.x - px, event.y - py) <= self.NODE_RADIUS + 6:
                found = idx
                break
        if found != self._hover_idx:
            self._hover_idx = found
            self._redraw()

    def _on_mouse_leave(self, _event):
        if self._hover_idx is not None:
            self._hover_idx = None
            self._redraw()

    def stop_animation(self):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None
        self._is_playing = False
        self._is_paused = False

    def _set_banner(self, text: str, color: str = theme.TEXT_PRIMARY, pill: str = ""):
        self._banner_text = text
        self._banner_color = color
        try:
            self.lbl_banner.configure(text=text, text_color=color)
            if pill:
                pill_fg = theme.ORANGE if pill in ("ANIMASI", "BFS", "MULTI-DROP") else (
                    theme.DFS_CYAN_DARK if pill == "DFS" else (
                        theme.SUCCESS_DARK if pill == "SELESAI" else theme.BG_DARK
                    )
                )
                pill_txt = theme.TEXT_PRIMARY if pill != "IDLE" else theme.TEXT_SECONDARY
                self.lbl_status_pill.configure(text=pill, fg_color=pill_fg, text_color=pill_txt)
        except tk.TclError:
            pass

    def reset_graph(self, clear_scenario: bool = False):
        self.stop_animation()
        self._mode = "idle"
        if clear_scenario:
            self._last_scenario = None
        self._steps = []
        self._step_idx = 0
        self._step_t = 0.0
        self._pause_frames_left = 0
        self._completed_orange_edges = []
        self._completed_cyan_edges = []
        self._active_edge = None
        self._node_states = {}
        self._node_badges = {}
        self._courier_pos = None
        self._pulse_node = None
        self._legend_mode = "default"
        try:
            self.btn_pause.configure(text="Pause")
        except tk.TclError:
            pass
        self._set_banner(
            "Peta graf dikembalikan ke kondisi awal (14 gedung, 23 jalur).",
            theme.TEXT_SECONDARY,
            "IDLE",
        )
        self._redraw()

    def toggle_pause(self):
        if not self._is_playing:
            return
        self._is_paused = not self._is_paused
        if self._is_paused:
            if self._after_id is not None:
                try:
                    self.after_cancel(self._after_id)
                except tk.TclError:
                    pass
                self._after_id = None
            self.btn_pause.configure(text="Lanjutkan")
            self._set_banner(f"[JEDA] {self._banner_text}", theme.WARNING, "JEDA")
        else:
            self.btn_pause.configure(text="Pause")
            self._schedule_tick()

    def replay(self):
        if self._last_scenario is None:
            self._set_banner("Belum ada rute aktif untuk diputar ulang.", theme.TEXT_SECONDARY, "IDLE")
            return
        kind = self._last_scenario[0]
        args = self._last_scenario[1:]
        if kind == "bfs_single":
            self.animate_single_bfs(*args)
        elif kind == "multi_drop":
            self.animate_multi_drop(*args)
        elif kind == "dfs_inspeksi":
            self.animate_dfs_inspeksi(*args)
        elif kind == "compare":
            self.animate_compare_bfs_dfs(*args)

    # ------------------------------------------------------------------
    # API Publik 4 Mode Animasi
    # ------------------------------------------------------------------
    def animate_single_bfs(self, jalur_nama: list[str], total_jarak: int, resi: str = ""):
        """Mode (a): Animasi rute BFS 1 paket dari Pos Utama ke gedung tujuan."""
        self.reset_graph()
        self._last_scenario = ("bfs_single", list(jalur_nama), total_jarak, resi)
        if not jalur_nama:
            return

        indeks = [self.graph.get_indeks(n) for n in jalur_nama if self.graph.get_indeks(n) != -1]
        if not indeks:
            return

        self._mode = "bfs_single"
        self._legend_mode = "bfs"
        self._node_states[indeks[0]] = "orange"
        self._node_states[indeks[-1]] = "target"

        steps: list[dict] = []
        for i in range(len(indeks) - 1):
            u, v = indeks[i], indeks[i + 1]
            jarak_seg = self.graph.adj_matrix[u][v]
            steps.append(
                {
                    "type": "move",
                    "u": u,
                    "v": v,
                    "color": theme.ORANGE,
                    "track": "orange",
                    "msg": f"Kurir melaju ({resi or 'BFS'}): {self.graph.nama_gedung[u]} -> {self.graph.nama_gedung[v]} ({jarak_seg} m)",
                    "arrive_state": "arrived" if i == len(indeks) - 2 else "orange",
                }
            )

        langkah = max(0, len(indeks) - 1)
        steps.append(
            {
                "type": "finish",
                "node": indeks[-1],
                "color": theme.SUCCESS,
                "msg": f"Tiba di {self.graph.nama_gedung[indeks[-1]]}! Rute BFS: {langkah} langkah transit | Total jarak: {total_jarak} meter.",
            }
        )
        self._start_steps(steps, "BFS")

    def animate_multi_drop(self, hasil_multi: dict, paket_per_gedung: dict):
        """Mode (b): Animasi rute multi-paket berantai dengan pin urutan #1, #2, #3..."""
        self.reset_graph()
        self._last_scenario = ("multi_drop", hasil_multi, paket_per_gedung)

        segmen_list = hasil_multi.get("segmen", [])
        if not segmen_list:
            return

        self._mode = "multi_drop"
        self._legend_mode = "multidrop"
        idx_awal = self.graph.get_indeks(hasil_multi["awal"])
        if idx_awal != -1:
            self._node_states[idx_awal] = "orange"

        # Pasang badge #1, #2, #3 pada semua gedung drop-off
        stop_order_map: dict[int, int] = {}
        for stop_no, gedung in enumerate(hasil_multi.get("urutan_tujuan", []), start=1):
            idx_g = self.graph.get_indeks(gedung)
            if idx_g != -1:
                stop_order_map[idx_g] = stop_no
                self._node_badges[idx_g] = f"#{stop_no}"
                self._node_states[idx_g] = "target"

        steps: list[dict] = []
        for stop_no, seg in enumerate(segmen_list, start=1):
            jalur_seg = [
                self.graph.get_indeks(n)
                for n in seg["jalur"]
                if self.graph.get_indeks(n) != -1
            ]
            tujuan_nama = seg["ke"]
            daftar_pkt = paket_per_gedung.get(tujuan_nama, [])
            resi_str = ", ".join(p.resi for p in daftar_pkt[:3])
            if len(daftar_pkt) > 3:
                resi_str += f" (+{len(daftar_pkt) - 3} lainnya)"

            for i in range(len(jalur_seg) - 1):
                u, v = jalur_seg[i], jalur_seg[i + 1]
                is_drop = i == len(jalur_seg) - 2
                steps.append(
                    {
                        "type": "move",
                        "u": u,
                        "v": v,
                        "color": theme.ORANGE,
                        "track": "orange",
                        "msg": f"Menuju Stop #{stop_no} ({tujuan_nama}): {self.graph.nama_gedung[u]} -> {self.graph.nama_gedung[v]} ({self.graph.adj_matrix[u][v]} m)",
                        "arrive_state": "arrived" if is_drop else "orange",
                    }
                )

            if jalur_seg:
                steps.append(
                    {
                        "type": "pause_drop",
                        "node": jalur_seg[-1],
                        "frames": 32,  # ~0.5 detik jeda drop-off
                        "color": theme.SUCCESS,
                        "msg": f"DROP #{stop_no} di {tujuan_nama}: Menurunkan {len(daftar_pkt)} paket ({resi_str})",
                    }
                )

        last_node = self.graph.get_indeks(hasil_multi["jalur_lengkap"][-1])
        steps.append(
            {
                "type": "finish",
                "node": last_node if last_node != -1 else 0,
                "color": theme.SUCCESS,
                "msg": (
                    f"Pengantaran Multi-Drop Selesai! {len(segmen_list)} gedung dilayani | "
                    f"{hasil_multi['total_transit']} langkah | Total jarak: {hasil_multi['total_jarak']} meter."
                ),
            }
        )
        self._start_steps(steps, "MULTI-DROP")

    def animate_dfs_inspeksi(self, hasil_dfs: dict):
        """Mode (c1): Animasi inspeksi DFS Reachability seluruh 14 gedung kampus."""
        self.reset_graph()
        self._last_scenario = ("dfs_inspeksi", hasil_dfs)

        urutan = hasil_dfs.get("urutan_kunjungan", [])
        indeks = [self.graph.get_indeks(n) for n in urutan if self.graph.get_indeks(n) != -1]
        if not indeks:
            return

        self._mode = "dfs_inspeksi"
        self._legend_mode = "dfs"
        self._node_states[indeks[0]] = "cyan"
        self._node_badges[indeks[0]] = "1"

        # Cari parent edge aktual pada graf untuk animasi DFS yang realistis
        steps: list[dict] = []
        visited_so_far: list[int] = [indeks[0]]

        for order_no in range(1, len(indeks)):
            target_idx = indeks[order_no]
            # Cari node terakhir di visited_so_far yang bertetangga langsung dengan target_idx (karakteristik Stack DFS)
            parent_idx = visited_so_far[-1]
            for prev_idx in reversed(visited_so_far):
                if self.graph.adj_matrix[prev_idx][target_idx] > 0:
                    parent_idx = prev_idx
                    break
            visited_so_far.append(target_idx)

            steps.append(
                {
                    "type": "move",
                    "u": parent_idx,
                    "v": target_idx,
                    "color": theme.DFS_CYAN,
                    "track": "cyan",
                    "badge": str(order_no + 1),
                    "msg": (
                        f"Inspeksi DFS [{order_no + 1}/{len(indeks)}]: "
                        f"{self.graph.nama_gedung[parent_idx]} -> {self.graph.nama_gedung[target_idx]}"
                    ),
                    "arrive_state": "cyan",
                }
            )

        status_conn = "TERHUBUNG PENUH" if hasil_dfs.get("terhubung_penuh") else "TERPUTUS"
        steps.append(
            {
                "type": "finish",
                "node": indeks[-1],
                "color": theme.SUCCESS,
                "msg": (
                    f"Inspeksi DFS Selesai: {hasil_dfs['jumlah_terjangkau']}/{hasil_dfs['total_gedung']} "
                    f"gedung terjangkau ({status_conn}) | Akumulasi jarak: {hasil_dfs['total_jarak_inspeksi']} m."
                ),
            }
        )
        self._start_steps(steps, "DFS")

    def animate_compare_bfs_dfs(self, hasil_banding: dict):
        """Mode (c2): Overlay perbandingan jalur BFS (Oranye) vs DFS (Biru Sian)."""
        self.reset_graph()
        self._last_scenario = ("compare", hasil_banding)

        bfs_jalur = [
            self.graph.get_indeks(n)
            for n in hasil_banding["bfs"]["jalur_akhir"]
            if self.graph.get_indeks(n) != -1
        ]
        dfs_jalur = [
            self.graph.get_indeks(n)
            for n in hasil_banding["dfs"]["jalur_akhir"]
            if self.graph.get_indeks(n) != -1
        ]
        if not bfs_jalur or not dfs_jalur:
            return

        self._mode = "compare"
        self._legend_mode = "compare"
        self._node_states[bfs_jalur[0]] = "orange"
        self._node_states[bfs_jalur[-1]] = "target"

        steps: list[dict] = []
        # Fase 1: Animasi jalur BFS (Oranye)
        for i in range(len(bfs_jalur) - 1):
            u, v = bfs_jalur[i], bfs_jalur[i + 1]
            steps.append(
                {
                    "type": "move",
                    "u": u,
                    "v": v,
                    "color": theme.ORANGE,
                    "track": "orange",
                    "msg": f"[1/2 Jalur BFS - Oranye] {self.graph.nama_gedung[u]} -> {self.graph.nama_gedung[v]}",
                    "arrive_state": "orange",
                }
            )

        # Jeda singkat sebelum memutar jalur DFS
        steps.append(
            {
                "type": "pause_drop",
                "node": bfs_jalur[-1],
                "frames": 24,
                "color": theme.ORANGE,
                "msg": f"BFS selesai ({hasil_banding['bfs']['jumlah_transit']} langkah, {hasil_banding['bfs']['total_jarak']} m). Memutar jalur DFS...",
            }
        )

        # Fase 2: Animasi jalur DFS (Biru Sian)
        for i in range(len(dfs_jalur) - 1):
            u, v = dfs_jalur[i], dfs_jalur[i + 1]
            steps.append(
                {
                    "type": "move",
                    "u": u,
                    "v": v,
                    "color": theme.DFS_CYAN,
                    "track": "cyan",
                    "msg": f"[2/2 Jalur DFS - Biru Sian] {self.graph.nama_gedung[u]} -> {self.graph.nama_gedung[v]}",
                    "arrive_state": "arrived" if i == len(dfs_jalur) - 2 else "cyan",
                }
            )

        steps.append(
            {
                "type": "finish",
                "node": bfs_jalur[-1],
                "color": theme.SUCCESS,
                "msg": (
                    f"Perbandingan Selesai — BFS: {hasil_banding['bfs']['jumlah_transit']} langkah "
                    f"({hasil_banding['bfs']['total_jarak']} m) vs DFS: {hasil_banding['dfs']['jumlah_transit']} langkah "
                    f"({hasil_banding['dfs']['total_jarak']} m)."
                ),
            }
        )
        self._start_steps(steps, "ANIMASI")

    # ------------------------------------------------------------------
    # Mesin Loop Animasi 60 FPS
    # ------------------------------------------------------------------
    def _start_steps(self, steps: list[dict], pill_label: str):
        self._steps = steps
        self._step_idx = 0
        self._step_t = 0.0
        self._pause_frames_left = 0
        self._is_playing = True
        self._is_paused = False
        try:
            self.btn_pause.configure(text="Pause")
        except tk.TclError:
            pass
        if steps:
            self._set_banner(steps[0].get("msg", "Memulai animasi..."), theme.ORANGE_SOFT, pill_label)
        self._schedule_tick()

    def _schedule_tick(self):
        self._after_id = self.after(self.FRAME_MS, self._tick)

    def _tick(self):
        self._after_id = None
        if not self._is_playing or self._is_paused:
            return
        if self._step_idx >= len(self._steps):
            self._is_playing = False
            return

        step = self._steps[self._step_idx]
        stype = step["type"]

        if stype == "move":
            u, v = step["u"], step["v"]
            color = step["color"]
            self._set_banner(step["msg"], theme.TEXT_PRIMARY)

            dt = 0.038 * self._speed_mult
            self._step_t = min(1.0, self._step_t + dt)
            # Smooth ease-in-out cubic
            t = self._step_t
            eased = t * t * (3.0 - 2.0 * t)

            ux, uy, _, _ = self.NODE_LAYOUT[u]
            vx, vy, _, _ = self.NODE_LAYOUT[v]
            cx = ux + (vx - ux) * eased
            cy = uy + (vy - uy) * eased
            angle = math.atan2((vy - uy) * self.canvas_h, (vx - ux) * self.canvas_w)

            self._active_edge = (u, v, color, eased)
            self._courier_pos = (cx, cy, angle, color)

            if self._step_t >= 1.0:
                if step["track"] == "orange":
                    self._completed_orange_edges.append((u, v))
                else:
                    self._completed_cyan_edges.append((u, v))
                self._active_edge = None
                self._node_states[v] = step.get("arrive_state", "orange")
                if "badge" in step:
                    self._node_badges[v] = step["badge"]
                self._pulse_node = (v, 0.0, color)
                self._step_idx += 1
                self._step_t = 0.0

        elif stype == "pause_drop":
            if self._pause_frames_left == 0:
                self._pause_frames_left = max(8, int(step["frames"] / self._speed_mult))
                self._set_banner(step["msg"], theme.SUCCESS if step["color"] == theme.SUCCESS else theme.ORANGE_SOFT)
                self._pulse_node = (step["node"], 0.0, step["color"])
            self._pause_frames_left -= 1
            if self._pause_frames_left <= 0:
                self._step_idx += 1

        elif stype == "finish":
            self._active_edge = None
            self._pulse_node = (step["node"], 0.0, step["color"])
            self._set_banner(step["msg"], theme.SUCCESS, "SELESAI")
            self._is_playing = False
            self._redraw()
            return

        # Update efek pulse ring bila ada
        if self._pulse_node is not None:
            p_idx, p_prog, p_col = self._pulse_node
            p_prog += 0.07 * self._speed_mult
            if p_prog >= 1.0:
                self._pulse_node = None
            else:
                self._pulse_node = (p_idx, p_prog, p_col)

        self._redraw()
        if self._is_playing and not self._is_paused:
            self._schedule_tick()

    # ------------------------------------------------------------------
    # Rendering Layer Kanvas
    # ------------------------------------------------------------------
    def _redraw(self):
        c = self.canvas
        c.delete("all")

        # 1. Background dot grid halus
        step_grid = 28
        for gx in range(step_grid, int(self.canvas_w), step_grid):
            for gy in range(step_grid, int(self.canvas_h), step_grid):
                c.create_oval(gx - 1, gy - 1, gx + 1, gy + 1, fill=theme.GRID_DOT_COLOR, outline="")

        # 2. Gambar 23 sisi (edge) idle & label jarak meter
        for u, v, jarak in self.graph.JALUR_DEFAULT:
            x1, y1 = self._to_px(u)
            x2, y2 = self._to_px(v)
            c.create_line(x1, y1, x2, y2, fill=theme.EDGE_IDLE_COLOR, width=2)

            if self._show_weights:
                mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
                c.create_rectangle(
                    mx - 17,
                    my - 7,
                    mx + 17,
                    my + 7,
                    fill=theme.BG_DARK,
                    outline="",
                )
                c.create_text(
                    mx,
                    my,
                    text=f"{jarak}m",
                    fill=theme.TEXT_DIM,
                    font=(theme.FONT_MONO, 8),
                )

        # 3. Gambar sisi selesai untuk Cyan (DFS) — sedikit offset jika mode compare agar tidak tertutup BFS
        cyan_offset = 3.5 if self._mode == "compare" else 0.0
        for u, v in self._completed_cyan_edges:
            self._draw_highlighted_edge(u, v, theme.DFS_CYAN, theme.DFS_CYAN_DARK, 1.0, offset=cyan_offset)

        # 4. Gambar sisi selesai untuk Oranye (BFS / Multi-Drop)
        orange_offset = -3.5 if self._mode == "compare" else 0.0
        for u, v in self._completed_orange_edges:
            self._draw_highlighted_edge(u, v, theme.ORANGE, theme.ORANGE_GLOW, 1.0, offset=orange_offset)

        # 5. Gambar sisi progresif yang sedang dilalui kurir saat ini
        if self._active_edge is not None:
            u, v, col, prog = self._active_edge
            glow = theme.ORANGE_GLOW if col == theme.ORANGE else theme.DFS_CYAN_DARK
            off = orange_offset if col == theme.ORANGE else cyan_offset
            self._draw_highlighted_edge(u, v, col, glow, prog, offset=off)

        # 6. Efek pulse ring pada simpul
        if self._pulse_node is not None:
            p_idx, p_prog, p_col = self._pulse_node
            px, py = self._to_px(p_idx)
            r_pulse = self.NODE_RADIUS + 4 + p_prog * 18
            c.create_oval(
                px - r_pulse,
                py - r_pulse,
                px + r_pulse,
                py + r_pulse,
                outline=p_col,
                width=max(1, int(3 * (1.0 - p_prog))),
            )

        # 7. Gambar 14 simpul gedung kampus
        for idx in range(self.graph.jumlah_vertex):
            px, py = self._to_px(idx)
            _, _, dy, short_name = self.NODE_LAYOUT[idx]
            state = self._node_states.get(idx, "idle")
            is_hover = self._hover_idx == idx

            if state == "arrived":
                fill_c, out_c, out_w = "#0D2D1A", theme.SUCCESS, 3.5
            elif state == "target":
                fill_c, out_c, out_w = "#361804", theme.ORANGE_HOVER, 3.0
            elif state == "orange":
                fill_c, out_c, out_w = "#2E1504", theme.ORANGE, 3.0
            elif state == "cyan":
                fill_c, out_c, out_w = "#092536", theme.DFS_CYAN, 3.0
            elif idx == 0:
                fill_c, out_c, out_w = "#22150B", theme.ORANGE_SOFT, 2.2
            else:
                fill_c, out_c, out_w = theme.NODE_IDLE_FILL, theme.NODE_IDLE_OUTLINE, 2.0

            if is_hover:
                out_c = theme.TEXT_PRIMARY
                out_w = 3.0

            r = self.NODE_RADIUS + (2 if is_hover else 0)
            c.create_oval(px - r, py - r, px + r, py + r, fill=fill_c, outline=out_c, width=out_w)

            # Teks di dalam simpul (badge urutan atau indeks 0..13)
            badge = self._node_badges.get(idx, str(idx))
            c.create_text(
                px,
                py,
                text=badge,
                fill=theme.TEXT_PRIMARY,
                font=(theme.FONT_MONO, 9, "bold"),
            )

            # Label nama gedung
            lbl_color = theme.TEXT_PRIMARY if state != "idle" or idx == 0 or is_hover else theme.TEXT_SECONDARY
            lbl_weight = "bold" if state != "idle" or idx == 0 or is_hover else "normal"
            c.create_text(
                px,
                py + dy,
                text=short_name,
                fill=lbl_color,
                font=(theme.FONT_UI, 9, lbl_weight),
            )

        # 8. Gambar marker kurir yang sedang bergerak
        if self._courier_pos is not None:
            nx, ny, angle, col = self._courier_pos
            pad_x, pad_y = 38.0, 34.0
            px = pad_x + nx * max(120.0, self.canvas_w - 2 * pad_x)
            py = pad_y + ny * max(120.0, self.canvas_h - 2 * pad_y)

            # Outer glowing halo + body + arrow arah
            c.create_oval(px - 13, py - 13, px + 13, py + 13, fill="", outline=col, width=2)
            c.create_oval(px - 8, py - 8, px + 8, py + 8, fill=col, outline=theme.TEXT_PRIMARY, width=2)
            tip_x = px + math.cos(angle) * 6.5
            tip_y = py + math.sin(angle) * 6.5
            c.create_oval(tip_x - 2.5, tip_y - 2.5, tip_x + 2.5, tip_y + 2.5, fill=theme.TEXT_PRIMARY, outline="")

        # 9. Legenda ringkas di sudut kanan atas
        self._draw_legend()

        # 10. Tooltip hover gedung
        if self._hover_idx is not None:
            self._draw_tooltip(self._hover_idx)

    def _draw_highlighted_edge(
        self,
        u: int,
        v: int,
        color: str,
        glow_color: str,
        progress: float,
        offset: float = 0.0,
    ):
        x1, y1 = self._to_px(u)
        x2, y2 = self._to_px(v)
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1.0
        ox = (-dy / dist) * offset
        oy = (dx / dist) * offset

        sx, sy = x1 + ox, y1 + oy
        ex, ey = sx + dx * progress, sy + dy * progress

        self.canvas.create_line(sx, sy, ex, ey, fill=glow_color, width=8, capstyle=tk.ROUND)
        self.canvas.create_line(sx, sy, ex, ey, fill=color, width=3.5, capstyle=tk.ROUND)

    def _draw_legend(self):
        c = self.canvas
        x_right = self.canvas_w - 12
        y_top = 12
        if self._legend_mode == "compare":
            items = [("Jalur BFS (Transit Min)", theme.ORANGE), ("Jalur DFS (Stack)", theme.DFS_CYAN)]
        elif self._legend_mode == "dfs":
            items = [("Kunjungan DFS (1–14)", theme.DFS_CYAN), ("Selesai / Terjangkau", theme.SUCCESS)]
        elif self._legend_mode == "multidrop":
            items = [("Rute Multi-Drop", theme.ORANGE), ("Drop-off Selesai", theme.SUCCESS)]
        else:
            items = [("Rute Aktif BFS", theme.ORANGE), ("Tujuan Tiba", theme.SUCCESS)]

        box_w = 164
        box_h = 16 + len(items) * 18
        c.create_rectangle(
            x_right - box_w,
            y_top,
            x_right,
            y_top + box_h,
            fill="#141419",
            outline=theme.BORDER,
        )
        for i, (label, col) in enumerate(items):
            yy = y_top + 14 + i * 18
            c.create_oval(x_right - box_w + 10, yy - 4, x_right - box_w + 18, yy + 4, fill=col, outline="")
            c.create_text(
                x_right - box_w + 24,
                yy,
                text=label,
                fill=theme.TEXT_SECONDARY,
                font=(theme.FONT_UI, 8),
                anchor="w",
            )

    def _draw_tooltip(self, idx: int):
        c = self.canvas
        nama = self.graph.nama_gedung[idx]
        tetangga = [
            f"{self.graph.nama_gedung[j]} ({self.graph.adj_matrix[idx][j]}m)"
            for j in range(self.graph.jumlah_vertex)
            if self.graph.adj_matrix[idx][j] > 0
        ]
        baris_info = f"[{idx}] {nama}\nJalur ({len(tetangga)}): " + ", ".join(tetangga)

        px, py = self._to_px(idx)
        tw = min(290, max(180, len(baris_info) * 4))
        th = 46
        tx = min(max(10, px + 18), self.canvas_w - tw - 10)
        ty = min(max(10, py - th - 10), self.canvas_h - th - 10)

        c.create_rectangle(tx, ty, tx + tw, ty + th, fill="#1E1E26", outline=theme.ORANGE, width=1.5)
        c.create_text(
            tx + 8,
            ty + 8,
            text=baris_info,
            fill=theme.TEXT_PRIMARY,
            font=(theme.FONT_UI, 8),
            anchor="nw",
            width=tw - 16,
        )
