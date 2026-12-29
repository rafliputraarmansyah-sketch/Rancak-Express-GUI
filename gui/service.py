import csv
import os
import sys
import time

# Pastikan root proyek Rancak_Express terdaftar di sys.path agar modul inti selalu bisa diimpor
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from algoritma.bfs import BFSTraversal
from algoritma.dfs import DFSTraversal
from core.campus_graph import CampusGraph
from core.hash_table import HashTable, Paket
from core.log_history import DeliveryLog, LogNode
from utils.generate_csv import DatasetGenerator


class RancakExpressService:
    # Controller / Adapter penghubung lapisan GUI dengan struktur data inti
    # (core/, algoritma/, utils/, data/) tanpa mengubah logika kode CLI.

    def __init__(self):
        self.project_root = PROJECT_ROOT
        self.data_dir = os.path.join(self.project_root, "data")
        self.csv_paket_path = os.path.join(self.data_dir, "paket_rax.csv")
        self.csv_log_path = os.path.join(self.data_dir, "log_selesai.csv")

        self.hash_table = HashTable(capacity=1009, auto_resize=True, max_load_factor=0.80)
        self.campus_graph = CampusGraph()
        self.bfs_traversal = BFSTraversal(self.campus_graph)
        self.dfs_traversal = DFSTraversal(self.campus_graph)
        self.delivery_log = DeliveryLog(csv_path=self.csv_log_path)
        self.is_initialized = False

    def inisialisasi(self) -> dict:
        # Memastikan data/paket_rax.csv tersedia lalu memuat seluruh paket ke HashTable.
        os.makedirs(self.data_dir, exist_ok=True)
        generated_new = False
        if not os.path.exists(self.csv_paket_path):
            generator = DatasetGenerator(output_path=self.csv_paket_path, jumlah_data=5000)
            generator.generate()
            generated_new = True

        t0 = time.perf_counter()
        self.hash_table.muat_dari_csv(self.csv_paket_path)
        self._muat_log_dari_csv()
        jumlah = self.hash_table.size
        durasi_ms = (time.perf_counter() - t0) * 1000.0
        self.is_initialized = True

        return {
            "jumlah_paket": jumlah,
            "durasi_ms": durasi_ms,
            "generated_new": generated_new,
            "capacity": self.hash_table.capacity,
            "resize_history": list(self.hash_table.resize_history),
            "load_factor": self.hash_table.get_load_factor(),
        }

    def _muat_log_dari_csv(self):
        # Muat riwayat dari data/log_selesai.csv ke Linked List DeliveryLog tanpa menulis ulang CSV.
        if not os.path.exists(self.csv_log_path) or os.path.getsize(self.csv_log_path) == 0:
            return

        with open(self.csv_log_path, mode="r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                resi = (row.get("resi") or "").strip()
                if not resi:
                    continue
                status_akhir = (row.get("status_akhir") or "").strip()
                paket = Paket(
                    resi=resi,
                    pengirim=row.get("pengirim") or "",
                    penerima=row.get("penerima") or "",
                    gedung_tujuan=row.get("gedung_tujuan") or "",
                    berat=float(row.get("berat") or 0.0),
                    status=status_akhir,
                )
                node_baru = LogNode(
                    waktu=(row.get("waktu") or "").strip(),
                    paket=paket,
                    keterangan=(row.get("keterangan") or "-").strip(),
                )
                if self.delivery_log.tail is None:
                    self.delivery_log.head = node_baru
                    self.delivery_log.tail = node_baru
                else:
                    self.delivery_log.tail.next = node_baru
                    self.delivery_log.tail = node_baru
                self.delivery_log.size += 1

                if status_akhir in ("Selesai", "Dibatalkan"):
                    self.hash_table.delete(resi)

    def get_inventory_stats(self) -> dict:
        return {
            "size": self.hash_table.size,
            "capacity": self.hash_table.capacity,
            "load_factor": self.hash_table.get_load_factor(),
            "max_load_factor": self.hash_table.max_load_factor,
            "collisions": self.hash_table.collision_count,
            "resize_history": list(self.hash_table.resize_history),
            "log_count": self.delivery_log.size,
            "vertex_count": self.campus_graph.jumlah_vertex,
            "edge_count": self.campus_graph.jumlah_edge,
        }

    def get_daftar_gedung(self, include_pos_utama: bool = False) -> list[str]:
        if include_pos_utama:
            return list(self.campus_graph.nama_gedung)
        return [g for g in self.campus_graph.nama_gedung if g != "Pos Utama"]

    def get_sample_resi(self, count: int = 1) -> list[str]:
        # Mengambil beberapa nomor resi aktif langsung dari rantai HashTable (berbeda tujuan jika mungkin).
        hasil: list[str] = []
        gedung_terpakai: set[str] = set()
        cadangan: list[str] = []

        for head in self.hash_table.buckets:
            curr = head
            while curr is not None:
                pkt = curr.paket
                if pkt.gedung_tujuan not in gedung_terpakai:
                    gedung_terpakai.add(pkt.gedung_tujuan)
                    hasil.append(pkt.resi)
                    if len(hasil) >= count:
                        return hasil
                elif len(cadangan) < count:
                    cadangan.append(pkt.resi)
                curr = curr.next

        for r in cadangan:
            if len(hasil) >= count:
                break
            if r not in hasil:
                hasil.append(r)
        return hasil

    def saran_resi_baru(self) -> str:
        nomor = self.hash_table.size + self.delivery_log.size + 1
        kandidat = f"RAX-2026-{nomor:04d}"
        while self.hash_table.search(kandidat) is not None:
            nomor += 1
            kandidat = f"RAX-2026-{nomor:04d}"
        return kandidat

    # --- Menu 1: Lacak Paket & Rute BFS ---
    def lacak_paket_dan_rute(self, resi: str) -> dict | None:
        kode = resi.strip()
        if not kode:
            return None
        t0 = time.perf_counter()
        paket = self.hash_table.search(kode)
        waktu_us = (time.perf_counter() - t0) * 1_000_000.0
        if paket is None:
            return None

        rute = self.bfs_traversal.bfs_rute("Pos Utama", paket.gedung_tujuan)
        return {
            "paket": paket,
            "waktu_us": waktu_us,
            "rute": rute,
        }

    # --- Menu 2: Rute Multi-Paket (1 Kali Jalan) ---
    def hitung_rute_multi_paket(self, teks_resi: str) -> dict:
        token_raw = teks_resi.replace(";", ",").replace("\n", ",").split(",")
        daftar_input = [t.strip() for t in token_raw if t.strip()]

        paket_valid: list[Paket] = []
        resi_tercatat: set[str] = set()
        resi_tidak_ada: list[str] = []

        for kode in daftar_input:
            if kode in resi_tercatat:
                continue
            pkt = self.hash_table.search(kode)
            if pkt is None:
                resi_tidak_ada.append(kode)
            else:
                resi_tercatat.add(kode)
                paket_valid.append(pkt)

        if not paket_valid:
            return {
                "ok": False,
                "paket_valid": [],
                "resi_tidak_ada": resi_tidak_ada,
                "paket_per_gedung": {},
                "total_berat": 0.0,
                "hasil_rute": None,
            }

        paket_per_gedung: dict[str, list[Paket]] = {}
        daftar_tujuan: list[str] = []
        total_berat = 0.0

        for pkt in paket_valid:
            daftar_tujuan.append(pkt.gedung_tujuan)
            total_berat += pkt.berat
            if pkt.gedung_tujuan not in paket_per_gedung:
                paket_per_gedung[pkt.gedung_tujuan] = []
            paket_per_gedung[pkt.gedung_tujuan].append(pkt)

        hasil_rute = self.bfs_traversal.bfs_multi_drop("Pos Utama", daftar_tujuan)
        return {
            "ok": True,
            "paket_valid": paket_valid,
            "resi_tidak_ada": resi_tidak_ada,
            "paket_per_gedung": paket_per_gedung,
            "total_berat": total_berat,
            "hasil_rute": hasil_rute,
        }

    # --- Menu 3: Tambah Paket Baru ---
    def tambah_paket(
        self,
        resi: str,
        pengirim: str,
        penerima: str,
        gedung_tujuan: str,
        berat: float,
        status: str,
    ) -> dict:
        kode = resi.strip() or self.saran_resi_baru()
        if self.hash_table.search(kode) is not None:
            return {
                "ok": False,
                "message": f"Nomor resi '{kode}' sudah terdaftar di Hash Table.",
                "paket": None,
                "resized": False,
                "kapasitas_sebelum": self.hash_table.capacity,
                "kapasitas_sesudah": self.hash_table.capacity,
            }

        kap_awal = self.hash_table.capacity
        paket_baru = Paket(kode, pengirim, penerima, gedung_tujuan, berat, status)
        self.hash_table.insert(paket_baru)
        kap_akhir = self.hash_table.capacity

        return {
            "ok": True,
            "message": f"Paket {paket_baru.resi} berhasil ditambahkan ke Hash Table.",
            "paket": paket_baru,
            "resized": kap_akhir != kap_awal,
            "kapasitas_sebelum": kap_awal,
            "kapasitas_sesudah": kap_akhir,
        }

    # --- Menu 4: Update Status Paket ---
    def cari_paket(self, resi: str) -> Paket | None:
        kode = resi.strip()
        if not kode:
            return None
        return self.hash_table.search(kode)

    def update_status_paket(self, resi: str, status_baru: str) -> dict:
        kode = resi.strip()
        paket = self.hash_table.search(kode)
        if paket is None:
            return {"ok": False, "message": f"Paket '{kode}' tidak ditemukan."}

        status_lama = paket.status
        baru = status_baru.strip()
        if not baru:
            return {"ok": False, "message": "Status baru tidak boleh kosong."}

        self.hash_table.update_status(kode, baru)
        return {
            "ok": True,
            "message": f"Status paket {paket.resi} diperbarui: '{status_lama}' -> '{paket.status}'.",
            "status_lama": status_lama,
            "status_baru": paket.status,
            "paket": paket,
        }

    # --- Menu 5: Selesaikan / Batalkan Paket ---
    def arsipkan_paket(self, resi: str, status_akhir: str, keterangan: str) -> dict:
        kode = resi.strip()
        paket_terhapus = self.hash_table.delete(kode)
        if paket_terhapus is None:
            return {
                "ok": False,
                "message": f"Paket '{kode}' tidak ditemukan di inventaris aktif.",
            }

        paket_terhapus.status = status_akhir
        ket_final = keterangan.strip() or (
            f"Diterima di {paket_terhapus.gedung_tujuan}"
            if status_akhir == "Selesai"
            else "Pengiriman dibatalkan atas permintaan pengirim"
        )
        self.delivery_log.tambah_log(paket_terhapus, ket_final)

        return {
            "ok": True,
            "message": (
                f"Paket {paket_terhapus.resi} ({status_akhir}) dihapus dari Hash Table "
                f"dan diarsipkan ke Linked List & data/log_selesai.csv."
            ),
            "paket": paket_terhapus,
        }

    # --- Menu 6: Lihat Riwayat Log Pengiriman ---
    def ambil_semua_log(self) -> list[dict]:
        daftar: list[dict] = []
        nomor = 1
        curr = self.delivery_log.head
        while curr is not None:
            pkt = curr.paket
            daftar.append(
                {
                    "no": nomor,
                    "waktu": curr.waktu,
                    "resi": pkt.resi,
                    "pengirim": pkt.pengirim,
                    "penerima": pkt.penerima,
                    "gedung_tujuan": pkt.gedung_tujuan,
                    "berat": pkt.berat,
                    "status": pkt.status,
                    "keterangan": curr.keterangan,
                }
            )
            curr = curr.next
            nomor += 1
        return daftar

    # --- Menu 9: Daftar Paket Aktif (Hash Table) ---
    def ambil_semua_paket_aktif(self) -> list[dict]:
        # Telusuri seluruh bucket HashTable beserta rantai Linked List dan urutkan berdasarkan resi.
        daftar: list[dict] = []
        for bucket_idx, head in enumerate(self.hash_table.buckets):
            curr = head
            while curr is not None:
                pkt = curr.paket
                daftar.append(
                    {
                        "bucket_idx": bucket_idx,
                        "resi": pkt.resi,
                        "pengirim": pkt.pengirim,
                        "penerima": pkt.penerima,
                        "gedung_tujuan": pkt.gedung_tujuan,
                        "berat": pkt.berat,
                        "status": pkt.status,
                    }
                )
                curr = curr.next
        daftar.sort(key=lambda item: item["resi"])
        return daftar

    # --- Menu 7: Simulasi Graf ---
    def simulasi_dfs_inspeksi(self, gedung_awal: str = "Pos Utama") -> dict:
        return self.dfs_traversal.dfs_inspeksi(gedung_awal)

    def bandingkan_bfs_dfs(self, awal: str, tujuan: str) -> dict:
        hasil_bfs = self.bfs_traversal.bfs_rute(awal, tujuan)
        hasil_dfs = self.dfs_traversal.dfs_rute(awal, tujuan)
        return {
            "awal": awal,
            "tujuan": tujuan,
            "bfs": hasil_bfs,
            "dfs": hasil_dfs,
            "selisih_transit": hasil_dfs["jumlah_transit"] - hasil_bfs["jumlah_transit"],
            "selisih_jarak": hasil_dfs["total_jarak"] - hasil_bfs["total_jarak"],
        }

    # --- Menu 8: Benchmark Hash Table 5.000 Data ---
    def jalankan_benchmark(self) -> dict:
        if not os.path.exists(self.csv_paket_path):
            raise FileNotFoundError(f"Dataset tidak ditemukan: {self.csv_paket_path}")

        daftar_paket: list[Paket] = []
        daftar_resi: list[str] = []
        with open(self.csv_paket_path, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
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

        # Kondisi 1: Sebelum Resizing (kapasitas tetap 1009)
        ht_sblm = HashTable(capacity=1009, auto_resize=False)
        t0 = time.perf_counter()
        for pkt in daftar_paket:
            ht_sblm.insert(pkt)
        ins_sblm_ms = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        ver_sblm = 0
        for kode in daftar_resi:
            if ht_sblm.search(kode) is not None:
                ver_sblm += 1
        src_sblm_ms = (time.perf_counter() - t0) * 1000.0

        # Kondisi 2: Sesudah Dynamic Resizing (1009 -> 2027 -> 4057 -> 8117)
        ht_ssdh = HashTable(capacity=1009, auto_resize=True)
        t0 = time.perf_counter()
        for pkt in daftar_paket:
            ht_ssdh.insert(pkt)
        ins_ssdh_ms = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        ver_ssdh = 0
        for kode in daftar_resi:
            if ht_ssdh.search(kode) is not None:
                ver_ssdh += 1
        src_ssdh_ms = (time.perf_counter() - t0) * 1000.0

        penurunan_col = ht_sblm.collision_count - ht_ssdh.collision_count
        persen_col = (
            (penurunan_col / ht_sblm.collision_count) * 100.0
            if ht_sblm.collision_count > 0
            else 0.0
        )
        rasio_kecepatan = src_sblm_ms / src_ssdh_ms if src_ssdh_ms > 0 else 1.0

        return {
            "dataset_count": len(daftar_paket),
            "csv_name": os.path.basename(self.csv_paket_path),
            "resize_history": list(ht_ssdh.resize_history),
            "sebelum": {
                "capacity": ht_sblm.capacity,
                "verified": ver_sblm,
                "load_factor": ht_sblm.get_load_factor(),
                "collisions": ht_sblm.collision_count,
                "max_chain": ht_sblm.get_max_chain_length(),
                "insert_ms": ins_sblm_ms,
                "search_ms": src_sblm_ms,
            },
            "sesudah": {
                "capacity": ht_ssdh.capacity,
                "verified": ver_ssdh,
                "load_factor": ht_ssdh.get_load_factor(),
                "collisions": ht_ssdh.collision_count,
                "max_chain": ht_ssdh.get_max_chain_length(),
                "insert_ms": ins_ssdh_ms,
                "search_ms": src_ssdh_ms,
            },
            "penurunan_collision": penurunan_col,
            "persen_penurunan_collision": persen_col,
            "rasio_kecepatan": rasio_kecepatan,
        }
