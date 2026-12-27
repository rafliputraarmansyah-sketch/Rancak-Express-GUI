class _QueueNode:
    """Node Linked List mandiri untuk struktur data Queue."""

    def __init__(self, data):
        self.data = data
        self.next: "_QueueNode | None" = None


class Queue:
    """Implementasi Queue (FIFO) mandiri berbasis Singly Linked List untuk BFS."""

    def __init__(self):
        self.head: _QueueNode | None = None
        self.tail: _QueueNode | None = None
        self._size = 0

    def is_empty(self):
        return self.head is None

    def enqueue(self, item):
        node_baru = _QueueNode(item)
        if self.tail is None:
            self.head = node_baru
            self.tail = node_baru
        else:
            self.tail.next = node_baru
            self.tail = node_baru
        self._size += 1

    def dequeue(self):
        if self.head is None:
            raise IndexError("Queue kosong.")
        nilai = self.head.data
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return nilai

    def __len__(self):
        return self._size


class BFSTraversal:
    """
    Kelas algoritma Breadth-First Search (BFS) yang beroperasi pada objek CampusGraph
    untuk pencarian rute transit minimum tunggal maupun multi-paket (multi-drop).
    """

    def __init__(self, graph):
        self.graph = graph

    def bfs_rute(self, awal, tujuan):
        """
        Mencari rute pengiriman dengan jumlah transit paling sedikit dari `awal` ke `tujuan`
        menggunakan struktur Queue mandiri.
        """
        idx_awal = self.graph.get_indeks(awal)
        idx_tujuan = self.graph.get_indeks(tujuan)
        if idx_awal == -1 or idx_tujuan == -1:
            raise ValueError("Nama atau indeks gedung tidak valid.")

        n = self.graph.jumlah_vertex
        visited = [False] * n
        parent = [-1] * n
        urutan_kunjungan = []

        antrean = Queue()
        antrean.enqueue(idx_awal)
        visited[idx_awal] = True

        while not antrean.is_empty():
            curr = antrean.dequeue()
            urutan_kunjungan.append(self.graph.nama_gedung[curr])

            if curr == idx_tujuan:
                break

            for tetangga in range(n):
                if self.graph.adj_matrix[curr][tetangga] > 0 and not visited[tetangga]:
                    visited[tetangga] = True
                    parent[tetangga] = curr
                    antrean.enqueue(tetangga)

        jalur_akhir, total_jarak = self.graph.rekonstruksi_jalur_dan_jarak(
            parent, idx_awal, idx_tujuan
        )
        jumlah_transit = max(0, len(jalur_akhir) - 1)
        gedung_perantara = max(0, len(jalur_akhir) - 2)

        return {
            "ditemukan": len(jalur_akhir) > 0,
            "urutan_kunjungan": urutan_kunjungan,
            "jalur_akhir": jalur_akhir,
            "jumlah_transit": jumlah_transit,
            "gedung_perantara": gedung_perantara,
            "total_jarak": total_jarak,
        }

    def bfs_multi_drop(self, awal, daftar_tujuan):
        """
        Menghitung rute pengantaran banyak paket dalam 1 kali jalan secara berantai
        menggunakan BFS (memilih titik pemberhentian terdekat berikutnya berdasarkan
        jumlah transit paling sedikit dan jarak terpendek).
        """
        idx_awal = self.graph.get_indeks(awal)
        if idx_awal == -1:
            raise ValueError("Nama atau indeks gedung awal tidak valid.")

        nama_awal = self.graph.nama_gedung[idx_awal]
        tujuan_tersisa = []
        sudah_terdaftar = set()

        for item in daftar_tujuan:
            idx = self.graph.get_indeks(item)
            if idx == -1:
                raise ValueError(f"Gedung tujuan tidak valid: {item}")
            nama_gedung = self.graph.nama_gedung[idx]
            if nama_gedung != nama_awal and nama_gedung not in sudah_terdaftar:
                sudah_terdaftar.add(nama_gedung)
                tujuan_tersisa.append(nama_gedung)

        posisi_sekarang = nama_awal
        urutan_tujuan = []
        daftar_segmen = []
        jalur_lengkap = [nama_awal]
        total_transit = 0
        total_jarak = 0

        while tujuan_tersisa:
            kandidat_terbaik = None
            rute_terbaik = None

            for kandidat in tujuan_tersisa:
                rute = self.bfs_rute(posisi_sekarang, kandidat)
                if not rute["ditemukan"]:
                    continue
                if rute_terbaik is None or (
                    rute["jumlah_transit"],
                    rute["total_jarak"],
                ) < (
                    rute_terbaik["jumlah_transit"],
                    rute_terbaik["total_jarak"],
                ):
                    kandidat_terbaik = kandidat
                    rute_terbaik = rute

            if kandidat_terbaik is None or rute_terbaik is None:
                break

            urutan_tujuan.append(kandidat_terbaik)
            daftar_segmen.append(
                {
                    "dari": posisi_sekarang,
                    "ke": kandidat_terbaik,
                    "jalur": rute_terbaik["jalur_akhir"],
                    "jumlah_transit": rute_terbaik["jumlah_transit"],
                    "gedung_perantara": rute_terbaik["gedung_perantara"],
                    "jarak": rute_terbaik["total_jarak"],
                }
            )
            jalur_lengkap.extend(rute_terbaik["jalur_akhir"][1:])
            total_transit += rute_terbaik["jumlah_transit"]
            total_jarak += rute_terbaik["total_jarak"]

            posisi_sekarang = kandidat_terbaik
            tujuan_tersisa.remove(kandidat_terbaik)

        return {
            "awal": nama_awal,
            "urutan_tujuan": urutan_tujuan,
            "segmen": daftar_segmen,
            "jalur_lengkap": jalur_lengkap,
            "total_transit": total_transit,
            "total_jarak": total_jarak,
        }
