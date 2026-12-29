import csv
import os
import time


class Paket:
    # Representasi entitas paket pada sistem logistik Rancak Express (RAX).

    def __init__(self, resi, pengirim, penerima, gedung_tujuan, berat, status):
        self.resi = str(resi).strip()
        self.pengirim = str(pengirim).strip()
        self.penerima = str(penerima).strip()
        self.gedung_tujuan = str(gedung_tujuan).strip()
        self.berat = float(berat)
        self.status = str(status).strip()

    def __str__(self):
        return (
            f"[{self.resi}] {self.pengirim} -> {self.penerima} | "
            f"Tujuan: {self.gedung_tujuan} | Berat: {self.berat:.1f} kg | "
            f"Status: {self.status}"
        )


class HashNode:
    # Node Linked List mandiri untuk mekanisme Separate Chaining pada HashTable.

    def __init__(self, paket: Paket):
        self.paket: Paket = paket
        self.next: "HashNode | None" = None


class HashTable:
    # Struktur data Hash Table mandiri berbasis Separate Chaining (Linked List)
    # dengan Polynomial Rolling Hash (p = 31) dan Dynamic Resizing.

    PRIME_BASE = 31
    HEADER_CSV = ("resi", "pengirim", "penerima", "gedung_tujuan", "berat", "status")

    def __init__(self, capacity=1009, auto_resize=True, max_load_factor=0.80):
        self.initial_capacity = capacity
        self.capacity = capacity
        self.auto_resize = auto_resize
        self.max_load_factor = max_load_factor
        self.buckets: list[HashNode | None] = [None] * self.capacity
        self.size = 0
        self.collision_count = 0
        self.resize_history = [self.capacity]

    @staticmethod
    def _is_prime(n):
        if n < 2:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False
        d = 3
        while d * d <= n:
            if n % d == 0:
                return False
            d += 2
        return True

    @classmethod
    def _next_prime(cls, minimum):
        kandidat = minimum if minimum % 2 != 0 else minimum + 1
        while not cls._is_prime(kandidat):
            kandidat += 2
        return kandidat

    def _hash(self, resi, mod_capacity=None):
        # Polynomial Rolling Hash kustom (p = 31) untuk string nomor resi.
        m = mod_capacity if mod_capacity is not None else self.capacity
        nilai_hash = 0
        pangkat_p = 1
        for karakter in resi:
            nilai_hash += ord(karakter) * pangkat_p
            pangkat_p *= self.PRIME_BASE
        return nilai_hash % m

    def get_load_factor(self):
        return self.size / self.capacity

    def get_max_chain_length(self):
        panjang_maks = 0
        for head in self.buckets:
            panjang = 0
            curr = head
            while curr is not None:
                panjang += 1
                curr = curr.next
            if panjang > panjang_maks:
                panjang_maks = panjang
        return panjang_maks

    def _insert_into_buckets(self, buckets: list[HashNode | None], capacity: int, paket: Paket):
        # Menyisipkan Paket ke array bucket target; mengembalikan (is_new, is_collision).
        indeks = self._hash(paket.resi, capacity)
        head = buckets[indeks]

        if head is None:
            buckets[indeks] = HashNode(paket)
            return True, False

        curr = head
        while True:
            if curr.paket.resi == paket.resi:
                curr.paket = paket
                return False, False
            if curr.next is None:
                break
            curr = curr.next

        curr.next = HashNode(paket)
        return True, True

    def _rehash(self):
        # Melakukan ekspansi kapasitas ke bilangan prima terdekat >= 2 * kapasitas.
        kapasitas_baru = self._next_prime(self.capacity * 2)
        buckets_baru: list[HashNode | None] = [None] * kapasitas_baru
        collision_baru = 0

        for head in self.buckets:
            curr = head
            while curr is not None:
                _, terjadi_collision = self._insert_into_buckets(
                    buckets_baru, kapasitas_baru, curr.paket
                )
                if terjadi_collision:
                    collision_baru += 1
                curr = curr.next

        self.buckets = buckets_baru
        self.capacity = kapasitas_baru
        self.collision_count = collision_baru
        self.resize_history.append(kapasitas_baru)

    def insert(self, paket):
        # Menambahkan atau memperbarui data paket di dalam Hash Table.
        data_baru, terjadi_collision = self._insert_into_buckets(
            self.buckets, self.capacity, paket
        )
        if data_baru:
            self.size += 1
            if terjadi_collision:
                self.collision_count += 1
            if self.auto_resize and self.get_load_factor() > self.max_load_factor:
                self._rehash()
        return data_baru

    def search(self, resi):
        # Mencari objek Paket berdasarkan nomor resi.
        kunci = str(resi).strip()
        indeks = self._hash(kunci)
        curr = self.buckets[indeks]
        while curr is not None:
            if curr.paket.resi == kunci:
                return curr.paket
            curr = curr.next
        return None

    def update_status(self, resi, status_baru):
        # Memperbarui status pengiriman paket aktif berdasarkan nomor resi.
        paket = self.search(resi)
        if paket is None:
            return False
        paket.status = str(status_baru).strip()
        return True

    def delete(self, resi):
        # Menghapus paket dari Hash Table dan mengembalikan objek Paket yang dihapus.
        kunci = str(resi).strip()
        indeks = self._hash(kunci)
        curr = self.buckets[indeks]
        prev: HashNode | None = None

        while curr is not None:
            if curr.paket.resi == kunci:
                paket_terhapus = curr.paket
                if prev is None:
                    self.buckets[indeks] = curr.next
                else:
                    prev.next = curr.next

                self.size -= 1
                if self.buckets[indeks] is not None and self.collision_count > 0:
                    self.collision_count -= 1
                return paket_terhapus

            prev = curr
            curr = curr.next

        return None

    def muat_dari_csv(self, csv_path):
        # Memuat seluruh baris paket dari file CSV ke dalam Hash Table ini.
        jumlah_dimuat = 0
        with open(csv_path, mode="r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                paket = Paket(
                    resi=row["resi"],
                    pengirim=row["pengirim"],
                    penerima=row["penerima"],
                    gedung_tujuan=row["gedung_tujuan"],
                    berat=float(row["berat"]),
                    status=row["status"],
                )
                if self.insert(paket):
                    jumlah_dimuat += 1
        return jumlah_dimuat

    def simpan_ke_csv(self, csv_path) -> int:
        # Menyimpan seluruh paket aktif pada Hash Table ke file CSV secara atomik terurut menurut resi.
        target_path = os.path.abspath(csv_path)
        parent_dir = os.path.dirname(target_path)
        os.makedirs(parent_dir, exist_ok=True)

        daftar_paket: list[Paket] = []
        for head in self.buckets:
            curr = head
            while curr is not None:
                daftar_paket.append(curr.paket)
                curr = curr.next
        daftar_paket.sort(key=lambda pkt: pkt.resi)

        temp_path = f"{target_path}.tmp"
        try:
            with open(temp_path, mode="w", newline="", encoding="utf-8") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(self.HEADER_CSV)
                for pkt in daftar_paket:
                    writer.writerow(
                        [
                            pkt.resi,
                            pkt.pengirim,
                            pkt.penerima,
                            pkt.gedung_tujuan,
                            f"{pkt.berat:.1f}",
                            pkt.status,
                        ]
                    )
            os.replace(temp_path, target_path)
        except Exception:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise

        return len(daftar_paket)

    def benchmark_resizing(self, csv_path):
        # Menguji 5.000 data CSV yang sama pada kondisi Sebelum Resizing (kapasitas tetap 1009)
        # vs Sesudah Resizing (dinamis hingga 8117), lalu menampilkan tabel perbandingan.
        if not os.path.exists(csv_path):
            print(f"[!] File dataset tidak ditemukan: {csv_path}")
            return None

        daftar_paket = []
        daftar_resi = []
        with open(csv_path, mode="r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                pkt = Paket(
                    resi=row["resi"],
                    pengirim=row["pengirim"],
                    penerima=row["penerima"],
                    gedung_tujuan=row["gedung_tujuan"],
                    berat=float(row["berat"]),
                    status=row["status"],
                )
                daftar_paket.append(pkt)
                daftar_resi.append(pkt.resi)

        # 1. Kondisi Sebelum Resizing (kapasitas tetap 1009)
        ht_sebelum = HashTable(capacity=1009, auto_resize=False)
        t0_ins_before = time.perf_counter()
        for pkt in daftar_paket:
            ht_sebelum.insert(pkt)
        waktu_insert_sebelum = (time.perf_counter() - t0_ins_before) * 1000.0

        t0_src_before = time.perf_counter()
        ditemukan_sebelum = 0
        for r in daftar_resi:
            if ht_sebelum.search(r) is not None:
                ditemukan_sebelum += 1
        waktu_search_sebelum = (time.perf_counter() - t0_src_before) * 1000.0

        # 2. Kondisi Sesudah Resizing (auto_resize=True: 1009 -> 2027 -> 4057 -> 8117)
        ht_sesudah = HashTable(capacity=1009, auto_resize=True)
        t0_ins_after = time.perf_counter()
        for pkt in daftar_paket:
            ht_sesudah.insert(pkt)
        waktu_insert_sesudah = (time.perf_counter() - t0_ins_after) * 1000.0

        t0_src_after = time.perf_counter()
        ditemukan_sesudah = 0
        for r in daftar_resi:
            if ht_sesudah.search(r) is not None:
                ditemukan_sesudah += 1
        waktu_search_sesudah = (time.perf_counter() - t0_src_after) * 1000.0

        riwayat_str = " -> ".join(str(c) for c in ht_sesudah.resize_history)
        garis = "=" * 78
        pemisah = "-" * 78

        print(f"\n{garis}")
        print("   BENCHMARK HASH TABLE (SEBELUM RESIZING vs SESUDAH DYNAMIC RESIZING)")
        print(garis)
        print(f"Dataset Uji        : {len(daftar_paket)} paket ({os.path.basename(csv_path)})")
        print(f"Tahapan Resizing   : {riwayat_str}")
        print(pemisah)
        print(f"{'Metrik Pengujian':<32} | {'Sebelum Resizing':>19} | {'Sesudah Resizing':>19}")
        print(pemisah)
        print(
            f"{'Kapasitas Tabel (m)':<32} | {ht_sebelum.capacity:>19} | {ht_sesudah.capacity:>19}"
        )
        print(
            f"{'Jumlah Data Terverifikasi (n)':<32} | {ditemukan_sebelum:>19} | {ditemukan_sesudah:>19}"
        )
        print(
            f"{'Load Factor (n / m)':<32} | {ht_sebelum.get_load_factor():>19.4f} | {ht_sesudah.get_load_factor():>19.4f}"
        )
        print(
            f"{'Jumlah Collision':<32} | {ht_sebelum.collision_count:>19} | {ht_sesudah.collision_count:>19}"
        )
        print(
            f"{'Panjang Rantai Maksimum':<32} | {ht_sebelum.get_max_chain_length():>19} | {ht_sesudah.get_max_chain_length():>19}"
        )
        print(
            f"{'Waktu Insert Semua Data (ms)':<32} | {waktu_insert_sebelum:>19.3f} | {waktu_insert_sesudah:>19.3f}"
        )
        print(
            f"{'Waktu Search Semua Resi (ms)':<32} | {waktu_search_sebelum:>19.3f} | {waktu_search_sesudah:>19.3f}"
        )
        print(garis)

        if waktu_search_sesudah > 0:
            rasio = waktu_search_sebelum / waktu_search_sesudah
            penurunan_col = ht_sebelum.collision_count - ht_sesudah.collision_count
            print(
                f"Kesimpulan: Collision berkurang sebanyak {penurunan_col} tumbukan dan "
                f"pencarian {rasio:.2f}x lebih cepat setelah resizing."
            )

        return {
            "sebelum": {
                "capacity": ht_sebelum.capacity,
                "load_factor": ht_sebelum.get_load_factor(),
                "collisions": ht_sebelum.collision_count,
                "search_ms": waktu_search_sebelum,
            },
            "sesudah": {
                "capacity": ht_sesudah.capacity,
                "resize_history": ht_sesudah.resize_history,
                "load_factor": ht_sesudah.get_load_factor(),
                "collisions": ht_sesudah.collision_count,
                "search_ms": waktu_search_sesudah,
            },
        }
