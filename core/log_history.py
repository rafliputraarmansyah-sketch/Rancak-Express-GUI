import csv
import os
import time


class LogNode:
    # Node Linked List mandiri untuk menyimpan satu entri riwayat pengiriman.

    def __init__(self, waktu, paket, keterangan):
        self.waktu = waktu
        self.paket = paket
        self.keterangan = keterangan
        self.next: "LogNode | None" = None


class DeliveryLog:
    # Linked List mandiri untuk menyimpan riwayat paket yang selesai diantar
    # atau dibatalkan, sekaligus mencatatnya secara persisten ke data/log_selesai.csv.

    HEADER_CSV = (
        "waktu",
        "resi",
        "pengirim",
        "penerima",
        "gedung_tujuan",
        "berat",
        "status_akhir",
        "keterangan",
    )

    def __init__(self, csv_path=None):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.csv_path = csv_path or os.path.join(
            project_root, "data", "log_selesai.csv"
        )
        self.head: LogNode | None = None
        self.tail: LogNode | None = None
        self.size = 0

    def _append_node(self, node_baru: LogNode):
        # Menyambungkan node riwayat baru di ekor (tail) Linked List dalam waktu O(1).
        if self.tail is None:
            self.head = node_baru
            self.tail = node_baru
        else:
            self.tail.next = node_baru
            self.tail = node_baru
        self.size += 1

    def tambah_log(self, paket, keterangan):
        # Menambahkan node riwayat ke Linked List dalam waktu O(1)
        # dan mencatat entri tersebut ke file data/log_selesai.csv.
        waktu_catat = time.strftime("%Y-%m-%d %H:%M:%S")
        ket_bersih = str(keterangan).strip() or "-"
        node_baru = LogNode(waktu_catat, paket, ket_bersih)

        self._append_node(node_baru)
        self._tulis_ke_csv(node_baru)
        return node_baru

    def muat_dari_csv(self, csv_path=None) -> int:
        # Membangun ulang Linked List riwayat dari file CSV tanpa menulis ulang ke file CSV.
        target_path = csv_path or self.csv_path
        self.head = None
        self.tail = None
        self.size = 0

        if not os.path.exists(target_path) or os.path.getsize(target_path) == 0:
            return 0

        from core.hash_table import Paket

        with open(target_path, mode="r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                resi = (row.get("resi") or "").strip()
                if not resi:
                    continue
                paket = Paket(
                    resi=resi,
                    pengirim=row.get("pengirim") or "",
                    penerima=row.get("penerima") or "",
                    gedung_tujuan=row.get("gedung_tujuan") or "",
                    berat=float(row.get("berat") or 0.0),
                    status=(row.get("status_akhir") or "").strip(),
                )
                node_baru = LogNode(
                    waktu=(row.get("waktu") or "").strip(),
                    paket=paket,
                    keterangan=(row.get("keterangan") or "-").strip(),
                )
                self._append_node(node_baru)

        return self.size

    def _tulis_ke_csv(self, log_node):
        os.makedirs(os.path.dirname(os.path.abspath(self.csv_path)), exist_ok=True)
        tulis_header = (
            not os.path.exists(self.csv_path)
            or os.path.getsize(self.csv_path) == 0
        )
        with open(self.csv_path, mode="a", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            if tulis_header:
                writer.writerow(self.HEADER_CSV)
            pkt = log_node.paket
            writer.writerow(
                [
                    log_node.waktu,
                    pkt.resi,
                    pkt.pengirim,
                    pkt.penerima,
                    pkt.gedung_tujuan,
                    f"{pkt.berat:.1f}",
                    pkt.status,
                    log_node.keterangan,
                ]
            )

    def tampilkan_log(self):
        # Mencetak seluruh daftar riwayat pengiriman dari Linked List mandiri.
        garis = "=" * 96
        pemisah = "-" * 96

        print(f"\n{garis}")
        print(f"   RIWAYAT LOG PENGIRIMAN PAKET (LINKED LIST — TOTAL: {self.size} DATA)")
        print(garis)

        if self.head is None:
            print("Belum ada riwayat paket yang selesai atau dibatalkan pada sesi ini.")
            print(garis)
            return

        print(
            f"{'No':<4} | {'Waktu':<19} | {'Resi':<14} | {'Penerima':<16} | "
            f"{'Tujuan':<16} | {'Status':<10} | {'Keterangan'}"
        )
        print(pemisah)

        nomor = 1
        curr = self.head
        while curr is not None:
            pkt = curr.paket
            print(
                f"{nomor:<4} | {curr.waktu:<19} | {pkt.resi:<14} | "
                f"{pkt.penerima[:16]:<16} | {pkt.gedung_tujuan[:16]:<16} | "
                f"{pkt.status:<10} | {curr.keterangan}"
            )
            curr = curr.next
            nomor += 1

        print(pemisah)
        print(f"File arsip CSV: {self.csv_path}")
        print(garis)
