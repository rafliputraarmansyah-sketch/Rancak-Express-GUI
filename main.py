import os
import time

from algoritma.bfs import BFSTraversal
from algoritma.dfs import DFSTraversal
from core.campus_graph import CampusGraph
from core.hash_table import HashTable, Paket
from core.log_history import DeliveryLog
from utils.generate_csv import DatasetGenerator


class RancakExpressApp:
    # Aplikasi CLI utama sistem logistik kampus Rancak Express (RAX).

    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(self.base_dir, "data")
        self.csv_paket_path = os.path.join(self.data_dir, "paket_rax.csv")
        self.csv_log_path = os.path.join(self.data_dir, "log_selesai.csv")

        self.hash_table = HashTable(capacity=1009, auto_resize=True, max_load_factor=0.80)
        self.campus_graph = CampusGraph()
        self.bfs_traversal = BFSTraversal(self.campus_graph)
        self.dfs_traversal = DFSTraversal(self.campus_graph)
        self.delivery_log = DeliveryLog(csv_path=self.csv_log_path)

    def inisialisasi_sistem(self):
        # Memastikan data/paket_rax.csv tersedia lalu memuat seluruh paket ke HashTable.
        os.makedirs(self.data_dir, exist_ok=True)
        if not os.path.exists(self.csv_paket_path):
            print("[*] File data/paket_rax.csv belum ditemukan. Membuat 5.000 data simulasi...")
            generator = DatasetGenerator(output_path=self.csv_paket_path, jumlah_data=5000)
            generator.generate()

        t0 = time.perf_counter()
        self.hash_table.muat_dari_csv(self.csv_paket_path)
        self.delivery_log.muat_dari_csv(self.csv_log_path)

        # Pengaman arsip lama: pastikan resi Selesai/Dibatalkan tidak tersisa di inventaris aktif
        ada_disinkronkan = False
        curr_log = self.delivery_log.head
        while curr_log is not None:
            if curr_log.paket.status in ("Selesai", "Dibatalkan"):
                if self.hash_table.delete(curr_log.paket.resi) is not None:
                    ada_disinkronkan = True
            curr_log = curr_log.next
        if ada_disinkronkan:
            self.hash_table.simpan_ke_csv(self.csv_paket_path)

        jumlah = self.hash_table.size
        durasi_ms = (time.perf_counter() - t0) * 1000.0

        riwayat_kapasitas = " -> ".join(str(c) for c in self.hash_table.resize_history)
        print("=" * 72)
        print("   RANCAK EXPRESS (RAX) — SISTEM LOGISTIK & RUTE PENGIRIMAN KAMPUS")
        print("=" * 72)
        print(f"Paket Aktif Dimuat : {jumlah} paket ({durasi_ms:.2f} ms)")
        print(f"Kapasitas HashTable: {self.hash_table.capacity} ({riwayat_kapasitas})")
        print(f"Load Factor Saat Ini: {self.hash_table.get_load_factor():.4f}")
        print(
            f"Peta Wilayah Kampus : {self.campus_graph.jumlah_vertex} gedung, "
            f"{self.campus_graph.jumlah_edge} jalur penghubung"
        )
        print("=" * 72)

    def _pilih_gedung_kampus(self, izinkan_pos_utama=False, prompt_teks="Pilih Gedung"):
        print("\nDaftar Gedung Kampus:")
        mulai = 0 if izinkan_pos_utama else 1
        for idx in range(mulai, len(self.campus_graph.nama_gedung)):
            print(f"  {idx:>2}. {self.campus_graph.nama_gedung[idx]}")

        while True:
            masukan = input(f"{prompt_teks} (nomor/nama): ").strip()
            if not masukan:
                print("[!] Input gedung tidak boleh kosong.")
                continue

            idx = self.campus_graph.get_indeks(masukan)
            if idx == -1 or (not izinkan_pos_utama and idx == 0):
                batas = f"{mulai}..{len(self.campus_graph.nama_gedung) - 1}"
                print(f"[!] Gedung tidak valid. Masukkan nomor ({batas}) atau nama gedung.")
                continue
            return self.campus_graph.nama_gedung[idx]

    def bandingkan_bfs_dfs(self, awal, tujuan):
        # Menampilkan perbandingan rute, urutan kunjungan, transit, dan jarak BFS vs DFS.
        hasil_bfs = self.bfs_traversal.bfs_rute(awal, tujuan)
        hasil_dfs = self.dfs_traversal.dfs_rute(awal, tujuan)

        nama_awal = self.campus_graph.nama_gedung[self.campus_graph.get_indeks(awal)]
        nama_tujuan = self.campus_graph.nama_gedung[self.campus_graph.get_indeks(tujuan)]
        garis = "=" * 78
        pemisah = "-" * 78

        print(f"\n{garis}")
        print(f"   PERBANDINGAN TRAVERSAL GRAF BFS vs DFS ({nama_awal} -> {nama_tujuan})")
        print(garis)

        print("[1] Algoritma BFS (Breadth-First Search — Queue Mandiri)")
        print(
            f"    Urutan Kunjungan ({len(hasil_bfs['urutan_kunjungan'])} node) : "
            f"{' -> '.join(hasil_bfs['urutan_kunjungan'])}"
        )
        print(f"    Rute Akhir       : {' -> '.join(hasil_bfs['jalur_akhir'])}")
        print(
            f"    Jumlah Transit   : {hasil_bfs['jumlah_transit']} langkah "
            f"({hasil_bfs['gedung_perantara']} gedung perantara)"
        )
        print(f"    Total Jarak      : {hasil_bfs['total_jarak']} meter")

        print(pemisah)

        print("[2] Algoritma DFS (Depth-First Search — Stack Mandiri)")
        print(
            f"    Urutan Kunjungan ({len(hasil_dfs['urutan_kunjungan'])} node) : "
            f"{' -> '.join(hasil_dfs['urutan_kunjungan'])}"
        )
        print(f"    Rute Akhir       : {' -> '.join(hasil_dfs['jalur_akhir'])}")
        print(
            f"    Jumlah Transit   : {hasil_dfs['jumlah_transit']} langkah "
            f"({hasil_dfs['gedung_perantara']} gedung perantara)"
        )
        print(f"    Total Jarak      : {hasil_dfs['total_jarak']} meter")

        print(pemisah)
        selisih_transit = hasil_dfs["jumlah_transit"] - hasil_bfs["jumlah_transit"]
        selisih_jarak = hasil_dfs["total_jarak"] - hasil_bfs["total_jarak"]
        print(
            f"Ringkasan: BFS menghasilkan {selisih_transit} langkah transit lebih sedikit "
            f"dan selisih jarak {selisih_jarak} meter dibanding jalur DFS."
        )
        print(garis)

        return {"bfs": hasil_bfs, "dfs": hasil_dfs}

    def menu_1_lacak_paket(self):
        print("\n--- [1] LACAK PAKET & RUTE PENGIRIMAN BFS ---")
        resi = input("Masukkan Nomor Resi (contoh: RAX-2026-0001): ").strip()
        if not resi:
            print("[!] Nomor resi tidak boleh kosong.")
            return

        t0 = time.perf_counter()
        paket = self.hash_table.search(resi)
        waktu_us = (time.perf_counter() - t0) * 1_000_000.0

        if paket is None:
            print(f"[!] Paket dengan resi '{resi}' tidak ditemukan di inventaris aktif.")
            return

        rute = self.bfs_traversal.bfs_rute("Pos Utama", paket.gedung_tujuan)

        print("-" * 68)
        print(f"Nomor Resi     : {paket.resi} (ditemukan dalam {waktu_us:.2f} us)")
        print(f"Pengirim       : {paket.pengirim}")
        print(f"Penerima       : {paket.penerima}")
        print(f"Gedung Tujuan  : {paket.gedung_tujuan}")
        print(f"Berat Paket    : {paket.berat:.1f} kg")
        print(f"Status Saat Ini: {paket.status}")
        print("-" * 68)
        print("Rekomendasi Rute Kurir (BFS — Transit Paling Sedikit):")
        print(f"  Jalur Rute     : {' -> '.join(rute['jalur_akhir'])}")
        print(
            f"  Jumlah Transit : {rute['jumlah_transit']} langkah "
            f"({rute['gedung_perantara']} gedung perantara)"
        )
        print(f"  Estimasi Jarak : {rute['total_jarak']} meter")
        print("-" * 68)

    def menu_2_rute_multi_paket(self):
        print("\n--- [2] RUTE MULTI-PAKET (1 KALI JALAN DARI POS UTAMA) ---")
        masukan = input(
            "Masukkan beberapa Nomor Resi pisahkan koma\n"
            "(contoh: RAX-2026-0001, RAX-2026-0010, RAX-2026-0025): "
        ).strip()
        if not masukan:
            print("[!] Daftar nomor resi tidak boleh kosong.")
            return

        daftar_input = [
            item.strip()
            for item in masukan.replace(";", ",").split(",")
            if item.strip()
        ]

        paket_valid = []
        resi_tercatat = set()
        resi_tidak_ada = []

        for kode_resi in daftar_input:
            if kode_resi in resi_tercatat:
                continue
            pkt = self.hash_table.search(kode_resi)
            if pkt is None:
                resi_tidak_ada.append(kode_resi)
            else:
                resi_tercatat.add(kode_resi)
                paket_valid.append(pkt)

        if resi_tidak_ada:
            print(f"[!] Resi tidak ditemukan (diabaikan): {', '.join(resi_tidak_ada)}")

        if not paket_valid:
            print("[!] Tidak ada paket aktif yang valid untuk dijadwalkan.")
            return

        paket_per_gedung = {}
        daftar_tujuan = []
        total_berat = 0.0
        for pkt in paket_valid:
            daftar_tujuan.append(pkt.gedung_tujuan)
            total_berat += pkt.berat
            if pkt.gedung_tujuan not in paket_per_gedung:
                paket_per_gedung[pkt.gedung_tujuan] = []
            paket_per_gedung[pkt.gedung_tujuan].append(pkt)

        hasil = self.bfs_traversal.bfs_multi_drop("Pos Utama", daftar_tujuan)

        garis = "=" * 78
        pemisah = "-" * 78
        print(f"\n{garis}")
        print("   RENCANA RUTE PENGANTARAN MULTI-PAKET (BFS BERANTAI — 1 KALI JALAN)")
        print(garis)
        print(
            f"Total Muatan Kurir : {len(paket_valid)} paket ({total_berat:.1f} kg) "
            f"menuju {len(hasil['urutan_tujuan'])} gedung tujuan"
        )
        print(pemisah)

        for idx, seg in enumerate(hasil["segmen"], start=1):
            gedung = seg["ke"]
            daftar_resi_gedung = ", ".join(p.resi for p in paket_per_gedung.get(gedung, []))
            print(f"Pemberhentian #{idx}: {seg['dari']} -> {gedung}")
            print(f"  Jalur Segmen  : {' -> '.join(seg['jalur'])}")
            print(
                f"  Transit & Jarak: {seg['jumlah_transit']} langkah | {seg['jarak']} meter"
            )
            print(f"  Paket Diantar : {daftar_resi_gedung}")

        print(pemisah)
        print(f"Rute Lengkap Kurir : {' -> '.join(hasil['jalur_lengkap'])}")
        print(f"Total Langkah      : {hasil['total_transit']} langkah perpindahan gedung")
        print(f"Total Jarak Tempuh : {hasil['total_jarak']} meter")
        print(garis)

    def menu_3_tambah_paket(self):
        print("\n--- [3] TAMBAH PAKET BARU ---")
        saran_nomor = self.hash_table.size + self.delivery_log.size + 1
        resi = input(
            f"Masukkan Nomor Resi [Enter untuk RAX-2026-{saran_nomor:04d}]: "
        ).strip()
        if not resi:
            resi = f"RAX-2026-{saran_nomor:04d}"
            while self.hash_table.search(resi) is not None:
                saran_nomor += 1
                resi = f"RAX-2026-{saran_nomor:04d}"
        elif self.hash_table.search(resi) is not None:
            print(f"[!] Nomor resi '{resi}' sudah terdaftar di Hash Table.")
            return

        pengirim = input("Nama Pengirim : ").strip()
        penerima = input("Nama Penerima : ").strip()
        if not pengirim or not penerima:
            print("[!] Nama pengirim dan penerima wajib diisi.")
            return

        gedung_tujuan = self._pilih_gedung_kampus(
            izinkan_pos_utama=False, prompt_teks="Gedung Tujuan"
        )

        while True:
            berat_str = input("Berat Paket (kg, contoh 2.5): ").strip().replace(",", ".")
            try:
                berat = float(berat_str)
                if berat <= 0:
                    print("[!] Berat paket harus lebih dari 0 kg.")
                    continue
                break
            except ValueError:
                print("[!] Masukkan angka berat yang valid.")

        print("Status Awal Paket: 1. Diproses | 2. Dalam Perjalanan")
        pil_status = input("Pilih status [1/2, default 1]: ").strip()
        status = "Dalam Perjalanan" if pil_status == "2" else "Diproses"

        kapasitas_awal = self.hash_table.capacity
        paket_baru = Paket(resi, pengirim, penerima, gedung_tujuan, berat, status)
        if self.hash_table.insert(paket_baru):
            self.hash_table.simpan_ke_csv(self.csv_paket_path)

        print(f"[OK] Paket {paket_baru.resi} berhasil ditambahkan ke Hash Table.")
        if self.hash_table.capacity != kapasitas_awal:
            print(
                f"[*] Dynamic Resizing terpicu otomatis: "
                f"{kapasitas_awal} -> {self.hash_table.capacity}"
            )
        print(
            f"     Total Paket Aktif: {self.hash_table.size} | "
            f"Load Factor: {self.hash_table.get_load_factor():.4f}"
        )

    def menu_4_update_status(self):
        print("\n--- [4] UPDATE STATUS PAKET AKTIF ---")
        resi = input("Masukkan Nomor Resi: ").strip()
        paket = self.hash_table.search(resi)
        if paket is None:
            print(f"[!] Paket dengan resi '{resi}' tidak ditemukan.")
            return

        print(f"Paket Ditemukan: {paket}")
        print("Pilihan Status Baru:")
        print("  1. Diproses")
        print("  2. Dalam Perjalanan")
        print("  3. Tertunda / Menunggu Konfirmasi Penerima")
        pilihan = input("Pilih nomor status (atau ketik status kustom): ").strip()

        peta_status = {
            "1": "Diproses",
            "2": "Dalam Perjalanan",
            "3": "Tertunda",
        }
        status_baru = peta_status.get(pilihan, pilihan)
        if not status_baru:
            print("[!] Status baru tidak boleh kosong.")
            return

        status_lama = paket.status
        if self.hash_table.update_status(resi, status_baru):
            self.hash_table.simpan_ke_csv(self.csv_paket_path)
        print(f"[OK] Status paket {paket.resi} diperbarui: '{status_lama}' -> '{paket.status}'.")

    def menu_5_selesaikan_atau_batalkan(self):
        print("\n--- [5] SELESAIKAN / BATALKAN PAKET ---")
        resi = input("Masukkan Nomor Resi: ").strip()
        paket = self.hash_table.search(resi)
        if paket is None:
            print(f"[!] Paket dengan resi '{resi}' tidak ditemukan di inventaris aktif.")
            return

        print(f"Detail Paket: {paket}")
        print("Pilih Tindakan Akhir:")
        print("  1. Selesai Diantar")
        print("  2. Dibatalkan")
        pilihan = input("Masukkan pilihan [1/2]: ").strip()

        if pilihan == "1":
            status_akhir = "Selesai"
            default_ket = f"Diterima di {paket.gedung_tujuan}"
        elif pilihan == "2":
            status_akhir = "Dibatalkan"
            default_ket = "Pengiriman dibatalkan atas permintaan pengirim"
        else:
            print("[!] Pilihan tidak valid. Operasi dibatalkan.")
            return

        keterangan = input(f"Keterangan log [Enter: '{default_ket}']: ").strip()
        if not keterangan:
            keterangan = default_ket

        paket_terhapus = self.hash_table.delete(resi)
        if paket_terhapus is None:
            print(f"[!] Paket dengan resi '{resi}' sudah tidak ada di Hash Table.")
            return
        paket_terhapus.status = status_akhir
        self.delivery_log.tambah_log(paket_terhapus, keterangan)
        self.hash_table.simpan_ke_csv(self.csv_paket_path)

        print(
            f"[OK] Paket {paket_terhapus.resi} dihapus dari Hash Table ({self.hash_table.size} aktif) "
            f"dan diarsipkan ke Linked List & data/log_selesai.csv."
        )

    def menu_6_lihat_log(self):
        self.delivery_log.tampilkan_log()

    def menu_7_simulasi_graf(self):
        print("\n--- [7] SIMULASI GRAF WILAYAH KAMPUS ---")
        print("  1. Inspeksi Jalur Kurir (DFS Reachability)")
        print("  2. Uji Banding Rute BFS vs DFS")
        print("  3. Jalankan Keduanya")
        pilihan = input("Pilih simulasi [1/2/3]: ").strip()

        if pilihan in ("1", "3"):
            gedung_awal_in = input(
                "Gedung awal inspeksi DFS [Enter untuk 'Pos Utama']: "
            ).strip()
            if not gedung_awal_in:
                gedung_awal = "Pos Utama"
            else:
                idx = self.campus_graph.get_indeks(gedung_awal_in)
                if idx == -1:
                    print("[!] Gedung tidak dikenali, menggunakan 'Pos Utama'.")
                    gedung_awal = "Pos Utama"
                else:
                    gedung_awal = self.campus_graph.nama_gedung[idx]

            hasil = self.dfs_traversal.dfs_inspeksi(gedung_awal)
            garis = "=" * 78
            print(f"\n{garis}")
            print(
                f"   HASIL INSPEKSI JALUR KURIR (DFS REACHABILITY DARI {hasil['gedung_awal'].upper()})"
            )
            print(garis)
            print(f"Urutan Kunjungan : {' -> '.join(hasil['urutan_kunjungan'])}")
            print(
                f"Keterjangkauan   : {hasil['jumlah_terjangkau']} / {hasil['total_gedung']} gedung "
                f"({'TERHUBUNG PENUH' if hasil['terhubung_penuh'] else 'TIDAK TERHUBUNG PENUH'})"
            )
            print(f"Akumulasi Jarak  : {hasil['total_jarak_inspeksi']} meter")
            print(garis)

        if pilihan in ("2", "3"):
            tujuan = self._pilih_gedung_kampus(
                izinkan_pos_utama=False,
                prompt_teks="Pilih Gedung Tujuan Uji Banding dari Pos Utama",
            )
            self.bandingkan_bfs_dfs("Pos Utama", tujuan)

        if pilihan not in ("1", "2", "3"):
            print("[!] Pilihan simulasi tidak valid.")

    def menu_8_benchmark(self):
        self.hash_table.benchmark_resizing(self.csv_paket_path)

    def tampilkan_menu(self):
        print("\n================ MENU UTAMA RANCAK EXPRESS (RAX) ================")
        print("1. Lacak Paket & Rute BFS")
        print("2. Rute Multi-Paket (1 Kali Jalan)")
        print("3. Tambah Paket Baru")
        print("4. Update Status Paket")
        print("5. Selesaikan / Batalkan Paket")
        print("6. Lihat Riwayat Log Pengiriman")
        print("7. Simulasi Graf (Inspeksi DFS & Bandingkan BFS vs DFS)")
        print("8. Benchmark Hash Table (5.000 Data: Sebelum vs Sesudah Resizing)")
        print("0. Keluar")
        print("=================================================================")

    def jalankan(self):
        self.inisialisasi_sistem()
        aksi_menu = {
            "1": self.menu_1_lacak_paket,
            "2": self.menu_2_rute_multi_paket,
            "3": self.menu_3_tambah_paket,
            "4": self.menu_4_update_status,
            "5": self.menu_5_selesaikan_atau_batalkan,
            "6": self.menu_6_lihat_log,
            "7": self.menu_7_simulasi_graf,
            "8": self.menu_8_benchmark,
        }

        while True:
            self.tampilkan_menu()
            try:
                pilihan = input("Pilih menu [0-8]: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nTerima kasih telah menggunakan Rancak Express (RAX).")
                break

            if pilihan == "0":
                print("Terima kasih telah menggunakan Rancak Express (RAX).")
                break

            fungsi = aksi_menu.get(pilihan)
            if fungsi is not None:
                fungsi()
            else:
                print("[!] Pilihan menu tidak tersedia. Silakan pilih angka 0 s.d. 8.")


if __name__ == "__main__":
    app = RancakExpressApp()
    app.jalankan()
