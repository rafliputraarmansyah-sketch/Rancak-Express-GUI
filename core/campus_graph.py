class CampusGraph:
    """
    Representasi peta wilayah kampus menggunakan Adjacency Matrix 14 x 14
    yang menyimpan 14 gedung kampus (vertex) dan 23 jalur penghubung tak berarah (edge).
    """

    DAFTAR_GEDUNG = (
        "Pos Utama",
        "Rektorat",
        "Perpustakaan",
        "FST",
        "FEIS",
        "FSH",
        "FTK",
        "FUSH",
        "FPsi",
        "Fapertapet",
        "FDK",
        "Lab Komputer Terpadu",
        "Klinik Kampus",
        "Asrama Mahasiswa",
    )

    # 23 edge tak berarah berbobot jarak (meter) yang menghubungkan seluruh 14 gedung
    JALUR_DEFAULT = (
        (0, 1, 150),    # 1. Pos Utama - Rektorat
        (0, 4, 220),    # 2. Pos Utama - FEIS
        (0, 12, 180),   # 3. Pos Utama - Klinik Kampus
        (1, 2, 120),    # 4. Rektorat - Perpustakaan
        (1, 4, 160),    # 5. Rektorat - FEIS
        (1, 5, 190),    # 6. Rektorat - FSH
        (2, 3, 200),    # 7. Perpustakaan - FST
        (2, 6, 170),    # 8. Perpustakaan - FTK
        (2, 11, 140),   # 9. Perpustakaan - Lab Komputer Terpadu
        (3, 9, 260),    # 10. FST - Fapertapet
        (3, 11, 110),   # 11. FST - Lab Komputer Terpadu
        (4, 5, 150),    # 12. FEIS - FSH
        (4, 10, 210),   # 13. FEIS - FDK
        (5, 7, 180),    # 14. FSH - FUSH
        (5, 10, 160),   # 15. FSH - FDK
        (6, 7, 140),    # 16. FTK - FUSH
        (6, 8, 190),    # 17. FTK - FPsi
        (6, 11, 175),   # 18. FTK - Lab Komputer Terpadu
        (7, 8, 150),    # 19. FUSH - FPsi
        (8, 9, 230),    # 20. FPsi - Fapertapet
        (8, 13, 240),   # 21. FPsi - Asrama Mahasiswa
        (9, 13, 280),   # 22. Fapertapet - Asrama Mahasiswa
        (10, 12, 195),  # 23. FDK - Klinik Kampus
    )

    def __init__(self):
        self.jumlah_vertex = len(self.DAFTAR_GEDUNG)
        self.nama_gedung = list(self.DAFTAR_GEDUNG)
        self.peta_indeks = {
            nama.lower(): idx for idx, nama in enumerate(self.nama_gedung)
        }
        self.adj_matrix = [
            [0] * self.jumlah_vertex for _ in range(self.jumlah_vertex)
        ]
        self.jumlah_edge = 0
        self._inisialisasi_jalur_kampus()

    def _inisialisasi_jalur_kampus(self):
        for u, v, jarak in self.JALUR_DEFAULT:
            self.tambah_jalur(u, v, jarak)

    def tambah_jalur(self, u, v, jarak_meter):
        if self.adj_matrix[u][v] == 0 and u != v:
            self.jumlah_edge += 1
        self.adj_matrix[u][v] = int(jarak_meter)
        self.adj_matrix[v][u] = int(jarak_meter)

    def get_indeks(self, gedung):
        """Mengonversi nama gedung atau nomor indeks menjadi indeks vertex (0..13)."""
        if isinstance(gedung, int):
            if 0 <= gedung < self.jumlah_vertex:
                return gedung
            return -1
        teks = str(gedung).strip()
        if teks.isdigit():
            idx = int(teks)
            if 0 <= idx < self.jumlah_vertex:
                return idx
        return self.peta_indeks.get(teks.lower(), -1)

    def cek_jalur_langsung(self, awal, tujuan):
        """Mengecek bobot jarak langsung antar dua gedung pada Adjacency Matrix O(1)."""
        u = self.get_indeks(awal)
        v = self.get_indeks(tujuan)
        if u == -1 or v == -1:
            return 0
        return self.adj_matrix[u][v]

    def rekonstruksi_jalur_dan_jarak(self, parent, idx_awal, idx_tujuan):
        """Merekonstruksi daftar nama gedung beserta total jarak meter dari array parent."""
        indeks_jalur = []
        curr = idx_tujuan
        while curr != -1:
            indeks_jalur.append(curr)
            if curr == idx_awal:
                break
            curr = parent[curr]
        indeks_jalur.reverse()

        if not indeks_jalur or indeks_jalur[0] != idx_awal:
            return [], 0

        total_jarak = 0
        for i in range(len(indeks_jalur) - 1):
            u = indeks_jalur[i]
            v = indeks_jalur[i + 1]
            total_jarak += self.adj_matrix[u][v]

        jalur_nama = [self.nama_gedung[i] for i in indeks_jalur]
        return jalur_nama, total_jarak
