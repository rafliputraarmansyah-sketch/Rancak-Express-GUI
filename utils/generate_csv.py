import csv
import os
import random


class DatasetGenerator:
    """Generator dataset simulasi paket logistik kampus Rancak Express (RAX)."""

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

    NAMA_DEPAN = (
        "Ahmad", "Budi", "Citra", "Dewi", "Eko", "Fajar", "Gita", "Hadi",
        "Indah", "Joko", "Kartika", "Lukman", "Maya", "Nadia", "Oki",
        "Putri", "Qori", "Rizky", "Siti", "Taufik", "Ulfa", "Vina",
        "Wahyu", "Yuni", "Zaki", "Arif", "Bella", "Dimas", "Farhan", "Nabila",
    )

    NAMA_BELAKANG = (
        "Santoso", "Rahmawati", "Pratama", "Lestari", "Nugroho", "Putra",
        "Ramadhan", "Saputra", "Wijaya", "Hidayat", "Kusuma", "Permata",
        "Sari", "Hakim", "Firmansyah", "Ananda", "Maulana", "Utami",
        "Setiawan", "Gunawan",
    )

    UNIT_PENGIRIM = (
        "Koperasi Mahasiswa",
        "Toko Buku Kampus",
        "Pusat Administrasi Akademik",
        "Unit Percetakan Kampus",
        "Sekretariat BEM",
        "Gudang Perlengkapan Lab",
        "Layanan Dokumen Alumni",
        "Vendor Alat Tulis Kampus",
    )

    STATUS_AWAL = ("Diproses", "Dalam Perjalanan")

    def __init__(self, output_path=None, jumlah_data=5000):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.output_path = output_path or os.path.join(
            project_root, "data", "paket_rax.csv"
        )
        self.jumlah_data = jumlah_data
        self.gedung_tujuan_valid = tuple(
            g for g in self.DAFTAR_GEDUNG if g != "Pos Utama"
        )

    def _buat_nama_acak(self):
        depan = random.choice(self.NAMA_DEPAN).capitalize()
        belakang = random.choice(self.NAMA_BELAKANG).capitalize()
        return f"{depan} {belakang}"

    def _buat_pengirim_acak(self):
        if random.random() < 0.35:
            return random.choice(self.UNIT_PENGIRIM)
        return self._buat_nama_acak()

    def generate(self):
        """Membuat file CSV berisi data simulasi paket RAX di folder data/."""
        os.makedirs(os.path.dirname(os.path.abspath(self.output_path)), exist_ok=True)

        with open(self.output_path, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(
                ["resi", "pengirim", "penerima", "gedung_tujuan", "berat", "status"]
            )

            for nomor in range(1, self.jumlah_data + 1):
                resi = f"RAX-2026-{nomor:04d}"
                pengirim = self._buat_pengirim_acak()
                penerima = self._buat_nama_acak()
                while penerima == pengirim:
                    penerima = self._buat_nama_acak()
                gedung_tujuan = random.choice(self.gedung_tujuan_valid)
                berat = round(random.uniform(0.5, 10.0), 1)
                status = random.choice(self.STATUS_AWAL)

                writer.writerow(
                    [resi, pengirim, penerima, gedung_tujuan, f"{berat:.1f}", status]
                )

        return self.output_path


if __name__ == "__main__":
    generator = DatasetGenerator()
    lokasi = generator.generate()
    print(f"[OK] Dataset {generator.jumlah_data} paket berhasil dibuat: {lokasi}")
