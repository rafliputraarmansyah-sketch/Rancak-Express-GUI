class _StackNode:
    """Node Linked List mandiri untuk struktur data Stack."""

    def __init__(self, data):
        self.data = data
        self.next: "_StackNode | None" = None


class Stack:
    """Implementasi Stack (LIFO) mandiri berbasis Singly Linked List untuk DFS."""

    def __init__(self):
        self.top: _StackNode | None = None
        self._size = 0

    def is_empty(self):
        return self.top is None

    def push(self, item):
        node_baru = _StackNode(item)
        node_baru.next = self.top
        self.top = node_baru
        self._size += 1

    def pop(self):
        if self.top is None:
            raise IndexError("Stack kosong.")
        nilai = self.top.data
        self.top = self.top.next
        self._size -= 1
        return nilai

    def peek(self):
        if self.top is None:
            return None
        return self.top.data

    def __len__(self):
        return self._size


class DFSTraversal:
    """
    Kelas algoritma Depth-First Search (DFS) yang beroperasi pada objek CampusGraph
    untuk inspeksi keterjangkauan wilayah (reachability) dan penelusuran rute.
    """

    def __init__(self, graph):
        self.graph = graph

    def dfs_inspeksi(self, awal="Pos Utama"):
        """
        Menelusuri seluruh gedung kampus yang dapat dijangkau dari titik `awal`
        (reachability / simulasi inspeksi jalur kurir) menggunakan Stack mandiri.
        """
        idx_awal = self.graph.get_indeks(awal)
        if idx_awal == -1:
            raise ValueError("Nama atau indeks gedung awal tidak valid.")

        n = self.graph.jumlah_vertex
        visited = [False] * n
        urutan_kunjungan = []
        total_jarak_inspeksi = 0

        tumpukan = Stack()
        tumpukan.push((-1, idx_awal))

        while not tumpukan.is_empty():
            dari, curr = tumpukan.pop()
            if visited[curr]:
                continue

            visited[curr] = True
            urutan_kunjungan.append(self.graph.nama_gedung[curr])
            if dari != -1:
                total_jarak_inspeksi += self.graph.adj_matrix[dari][curr]

            for tetangga in range(n - 1, -1, -1):
                if self.graph.adj_matrix[curr][tetangga] > 0 and not visited[tetangga]:
                    tumpukan.push((curr, tetangga))

        terhubung_penuh = len(urutan_kunjungan) == n

        return {
            "gedung_awal": self.graph.nama_gedung[idx_awal],
            "urutan_kunjungan": urutan_kunjungan,
            "jumlah_terjangkau": len(urutan_kunjungan),
            "total_gedung": n,
            "terhubung_penuh": terhubung_penuh,
            "total_jarak_inspeksi": total_jarak_inspeksi,
        }

    def dfs_rute(self, awal, tujuan):
        """Mencari rute dari `awal` ke `tujuan` menggunakan Stack mandiri (DFS)."""
        idx_awal = self.graph.get_indeks(awal)
        idx_tujuan = self.graph.get_indeks(tujuan)
        if idx_awal == -1 or idx_tujuan == -1:
            raise ValueError("Nama atau indeks gedung tidak valid.")

        n = self.graph.jumlah_vertex
        visited = [False] * n
        parent = [-1] * n
        urutan_kunjungan = []

        tumpukan = Stack()
        tumpukan.push((-1, idx_awal))

        while not tumpukan.is_empty():
            dari, curr = tumpukan.pop()
            if visited[curr]:
                continue

            visited[curr] = True
            parent[curr] = dari
            urutan_kunjungan.append(self.graph.nama_gedung[curr])

            if curr == idx_tujuan:
                break

            for tetangga in range(n - 1, -1, -1):
                if self.graph.adj_matrix[curr][tetangga] > 0 and not visited[tetangga]:
                    tumpukan.push((curr, tetangga))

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
