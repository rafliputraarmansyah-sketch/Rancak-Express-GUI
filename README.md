<div align="center">

<img src="gui/assets/logo_rax.jpg" alt="Logo Resmi Rancak Express (RAX)" width="260" />

# 🚚 Rancak Express (RAX) — Desktop GUI

### ⚡ *"RANCAK ANTAR, RANCAK SAMPAI!"* ⚡

**Aplikasi Desktop Manajemen Logistik & Visualisasi Rute Pengiriman Kampus Berbasis Full OOP Python**

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/GUI-CustomTkinter-FF7A00?style=for-the-badge&logo=python&logoColor=white" alt="CustomTkinter" />
  <img src="https://img.shields.io/badge/Assets-Pillow-FF5500?style=for-the-badge" alt="Pillow" />
</p>
<p>
  <img src="https://img.shields.io/badge/Struktur%20Data-Hash%20Table%20%2B%20Graph%20%2B%20Linked%20List-22C55E?style=for-the-badge" alt="Struktur Data Mandiri" />
  <img src="https://img.shields.io/badge/Peta%20Kampus-14%20Gedung%20%7C%2023%20Jalur-38BDF8?style=for-the-badge" alt="14 Gedung 23 Jalur" />
  <img src="https://img.shields.io/badge/Tema-Dark--Orange-0D0D0F?style=for-the-badge&labelColor=FF7A00" alt="Dark-Orange Theme" />
</p>

<p>
  <a href="#-fitur-utama-menu-08"><strong>✨ Fitur Utama</strong></a> &nbsp;•&nbsp;
  <a href="#-visualisasi-graf--animasi-kurir-60-fps"><strong>🗺️ Animasi Graf</strong></a> &nbsp;•&nbsp;
  <a href="#-palet-warna-tema-dark-orange"><strong>🎨 Palet Tema</strong></a> &nbsp;•&nbsp;
  <a href="#-struktur-direktori"><strong>📂 Struktur</strong></a> &nbsp;•&nbsp;
  <a href="#-kompleksitas-waktu--memori-big-o"><strong>📊 Big-O</strong></a> &nbsp;•&nbsp;
  <a href="#-cara-instalasi--menjalankan"><strong>🚀 Jalankan</strong></a>
</p>

<p>
  <a href="https://github.com/rafliputraarmansyah-sketch/Rancak-Express">
    <img src="https://img.shields.io/badge/Versi%20CLI%20Murni-Lihat%20Repository%20Utama-121214?style=flat-square&logo=github&logoColor=FF7A00" alt="Repository Versi CLI Murni" />
  </a>
</p>

</div>

---

## 🌟 Gambaran Umum

**Rancak Express (RAX) — Desktop GUI** menghadirkan pengalaman visual modern bertema **Dark-Orange** di atas mesin logistik kampus yang menangani **5.000 data paket simulasi** secara cepat menggunakan struktur data yang dibangun mandiri (*from scratch*) tanpa *library* struktur data instan: **Hash Table** (*Polynomial Rolling Hash* + *Separate Chaining* + *Dynamic Resizing*), **Graph** (*Adjacency Matrix* `14 × 14` + *Queue* BFS + *Stack* DFS), dan **Singly Linked List** (`DeliveryLog`).

> [!IMPORTANT]
> **Arsitektur Terisolasi Penuh (`gui/`):** Seluruh kode antarmuka grafis, aset logo, kanvas peta animasi, grafik batang *benchmark*, dan kelas *adapter* (`gui/service.py`) ditempatkan terpisah di dalam folder `gui/`. Modul inti (`core/`, `algoritma/`, `utils/`, `data/`) serta mode terminal (`main.py`) tidak diubah logikanya. Jika Anda mencari versi **CLI murni tanpa dependensi eksternal**, kunjungi repository utama: [**Rancak-Express (Pure CLI)**](https://github.com/rafliputraarmansyah-sketch/Rancak-Express).

---

## ✨ Fitur Utama (Menu 0–8)

Seluruh fitur dari antarmuka terminal terpetakan lengkap ke halaman desktop modern yang responsif beserta kartu pemantau status *live* `HashTable` di sidebar kiri:

| Menu | Ikon & Nama Fitur | Halaman View GUI | Deskripsi Kemampuan |
| :---: | :--- | :--- | :--- |
| **1** | 🔍 **Lacak Paket & Rute BFS** | `gui/views/tracking_view.py` | Cari 1 nomor resi di `HashTable` dalam hitungan mikrodetik (`µs`), tampilkan detail lengkap paket, dan langsung putar animasi kurir BFS dari **Pos Utama**. |
| **2** | 📦 **Rute Multi-Paket (1 Kali Jalan)** | `gui/views/multidrop_view.py` | Masukkan banyak nomor resi sekaligus, kelompokkan paket per gedung + hitung total berat (`kg`), lalu putar animasi pengantaran berantai (*multi-drop*). |
| **3** | ➕ **Tambah Paket Baru** | `gui/views/crud_view.py` | Form input tervalidasi dengan tombol **Saran Resi Otomatis** + panel *live* pemantau **Kapasitas & Load Factor** beserta notifikasi *Dynamic Resizing* (`> 0.80`). |
| **4** | 🔄 **Update Status Paket** | `gui/views/crud_view.py` | Cari paket aktif lalu perbarui status pengiriman (`Diproses`, `Dalam Perjalanan`, `Tertunda`, atau status kustom). |
| **5** | ✅ **Selesaikan / Batalkan Paket** | `gui/views/crud_view.py` | Hapus paket dari `HashTable` agar memori RAM tetap ringan, lalu arsipkan otomatis ke Linked List `DeliveryLog` dan file `data/log_selesai.csv`. |
| **6** | 📜 **Lihat Riwayat Log Pengiriman** | `gui/views/log_view.py` | Tabel *dark-mode* (`Treeview`) yang membaca langsung dari Linked List `DeliveryLog` lengkap dengan kotak pencarian dan filter status (`Semua` / `Selesai` / `Dibatalkan`). |
| **7** | 🗺️ **Simulasi Graf Wilayah Kampus** | `gui/views/sim_graph_view.py` | Jalankan **Inspeksi DFS Reachability** (`14/14` gedung terjangkau) maupun **Uji Banding BFS vs DFS** secara visual di kanvas peta. |
| **8** | 📊 **Benchmark Hash Table (5.000 Data)** | `gui/views/benchmark_view.py` | Uji performa *non-blocking* 5.000 data (**Sebelum Resizing `1.009`** vs **Sesudah Resizing `8.117`**) dilengkapi tabel metrik dan 4 grafik batang kustom. |
| **0** | 🚪 **Keluar Aplikasi** | `gui/main_gui.py` | Dialog konfirmasi penutupan aman yang membatalkan seluruh timer animasi sebelum menutup jendela. |

---

## 🗺️ Visualisasi Graf & Animasi Kurir (60 FPS)

Komponen `gui/components/graph_canvas.py` menggambar peta kampus interaktif **14 Gedung × 23 Jalur** dengan animasi *non-blocking* (`after(16ms)`, ~60 FPS) menggunakan interpolasi gerak halus (*smooth ease-in-out*) dan *tooltip hover* di setiap simpul gedung.

| Mode Animasi | Menu Terkait | Sorotan Visual pada Kanvas Peta |
| :--- | :---: | :--- |
| 🟠 **Rute BFS 1 Paket** | **Menu 1** | Garis oranye menyala (`#FF7A00`) tumbuh progresif mengikuti kurir dari **Pos Utama** menuju gedung tujuan, diakhiri efek *pulse* hijau (`#22C55E`) saat paket tiba. |
| 🔥 **Multi-Drop Berantai** | **Menu 2** | Seluruh titik pengantaran ditandai badge urutan **`#1`**, **`#2`**, **`#3`**… Kurir bergerak berantai antar-gedung dengan jeda *drop-off* singkat menampilkan resi yang diturunkan. |
| 🔵 **Inspeksi DFS & Banding BFS vs DFS** | **Menu 7** | **DFS Reachability:** menomori kunjungan `1..14` hingga status `14/14 TERHUBUNG PENUH`. **Uji Banding:** *overlay* dua warna sekaligus — **Oranye (`#FF7A00`) untuk BFS** vs **Biru Sian (`#38BDF8`) untuk DFS**. |
| 📈 **Grafik Batang Benchmark** | **Menu 8** | Komponen `metric_charts.py` berbasis `tk.Canvas` (tanpa `matplotlib`) membandingkan *Load Factor*, *Collision*, *Max Chain Length*, dan *Waktu Search (ms)*. |

> [!TIP]
> **Kontrol Animasi Interaktif:** Setiap kanvas graf dilengkapi bilah kendali **`Play / Ulangi`**, **`Pause`**, **`Reset Graf`**, pengatur kecepatan **`0.5x | 1x | 2x`**, serta sakelar **`Label Jarak`** untuk menampilkan atau menyembunyikan bobot meter di 23 jalur. Arahkan kursor ke simpul gedung mana pun untuk melihat daftar koneksi dan jarak tetangganya secara instan.

---

## 🎨 Palet Warna Tema Dark-Orange

Tema antarmuka diturunkan langsung dari identitas visual logo **Rancak Express**:

| Peran Elemen | Swatch Warna | Kode Hex | Penggunaan Utama di GUI |
| :--- | :---: | :---: | :--- |
| **Primary Dark Background** | ![#0D0D0F](https://img.shields.io/badge/%20%20%20%230D0D0F%20%20%20-0D0D0F?style=flat-square) | `#0D0D0F` | Latar belakang utama, kanvas peta graf, dan *Splash Screen*. |
| **Sidebar & Surface Matte** | ![#121214](https://img.shields.io/badge/%20%20%20%23121214%20%20%20-121214?style=flat-square) | `#121214` | Panel sidebar kiri, header judul atas, dan bingkai utama. |
| **Primary Accent Orange** | ![#FF7A00](https://img.shields.io/badge/%20%20%20%23FF7A00%20%20%20-FF7A00?style=flat-square) | `#FF7A00` | Tombol aksi utama (CTA), menu aktif, jalur BFS, dan marker kurir. |
| **Hover Flame Orange** | ![#FF5500](https://img.shields.io/badge/%20%20%20%23FF5500%20%20%20-FF5500?style=flat-square) | `#FF5500` | Efek *hover* tombol utama, pendar kurir, dan pin target. |
| **Semantic Success** | ![#22C55E](https://img.shields.io/badge/%20%20%20%2322C55E%20%20%20-22C55E?style=flat-square) | `#22C55E` | Status *Selesai*, efek tiba di tujuan, dan `14/14 TERHUBUNG PENUH`. |
| **Semantic Compare (DFS)** | ![#38BDF8](https://img.shields.io/badge/%20%20%20%2338BDF8%20%20%20-38BDF8?style=flat-square) | `#38BDF8` | Highlight jalur DFS pada mode Inspeksi & Overlay BFS vs DFS. |
| **Primary Text & Icons** | ![#FFFFFF](https://img.shields.io/badge/%20%20%20%23FFFFFF%20%20%20-FFFFFF?style=flat-square) | `#FFFFFF` | Teks utama, nomor resi, nama gedung, dan inti ikon kurir. |

---

## 📸 Preview Antarmuka

Aplikasi dibuka dengan *Splash Screen* berlogo resmi di atas latar `#0D0D0F`, lalu masuk ke tata letak desktop dua kolom berukuran default `1280 × 760`:

```text
+---------------------------+---------------------------------------------------------------+
|  [ LOGO RANCAK EXPRESS ]  |  Menu 1 — Lacak Paket & Rute Pengiriman BFS   [14 Gedung • 23]|
|   RANCAK ANTAR,           +---------------------------------------------------------------+
|   RANCAK SAMPAI!          |                                                               |
+---------------------------|  +-----------------------+  +-------------------------------+ |
| INVENTARIS LIVE           |  | Cari Resi: RAX-2026.. |  |     KANVAS PETA KAMPUS        | |
| Aktif: 5.000 | Cap: 8.117 |  | [ Lacak ] [ Contoh ]  |  |  (Pos Utama)===(Rektorat)     | |
| LF: 0.6160   | Log: 0     |  +-----------------------+  |                   \           | |
+---------------------------|  | Detail Paket          |  |             (Perpustakaan)    | |
| > 1. Lacak & Rute BFS     |  | Resi    : RAX-2026-.. |  |                   \           | |
|   2. Rute Multi-Paket     |  | Tujuan  : FST         |  |                 (FST) ★       | |
|   3. Tambah Paket Baru    |  | Rute    : 3 langkah   |  +-------------------------------+ |
|   4. Update Status Paket  |  | Jarak   : 470 meter   |  [Play][Pause][Reset] (0.5x|1x|2x) |
|   5. Selesai / Batalkan   |  +-----------------------+                                    |
|   6. Riwayat Log          |                                                               |
|   7. Simulasi Graf        |                                                               |
|   8. Benchmark 5.000 Data |                                                               |
+---------------------------|                                                               |
|   0. Keluar Aplikasi      |                                                               |
+---------------------------+---------------------------------------------------------------+
```

<details>
<summary>🖼️ <em>Catatan penambahan tangkapan layar aplikasi (klik untuk melihat)</em></summary>

Untuk menampilkan screenshot langsung di halaman GitHub ini di kemudian hari, cukup simpan gambar tangkapan layar (misalnya `preview_tracking.png`, `preview_multidrop.png`, atau `preview_benchmark.png`) ke dalam folder `gui/assets/` lalu sematkan memakai path relatif `gui/assets/<nama_file>.png`.

</details>

---

## 📂 Struktur Direktori

```text
Rancak_Express_GUI/
├── main.py                      # Entry point CLI (tetap bisa dijalankan di terminal)
├── core/                        # Struktur data inti (Full OOP mandiri)
│   ├── __init__.py
│   ├── hash_table.py            # Paket, HashNode, HashTable (Polynomial Hash p=31 & Resizing)
│   ├── campus_graph.py          # Adjacency Matrix 14x14 (14 gedung kampus, 23 jalur meter)
│   └── log_history.py           # LogNode & DeliveryLog (Linked List O(1) + arsip CSV)
├── algoritma/                   # Paket algoritma traversal graf
│   ├── __init__.py
│   ├── bfs.py                   # Queue mandiri & BFSTraversal (bfs_rute, bfs_multi_drop)
│   └── dfs.py                   # Stack mandiri & DFSTraversal (dfs_inspeksi, dfs_rute)
├── utils/
│   ├── __init__.py
│   └── generate_csv.py          # DatasetGenerator (5.000 paket simulasi)
├── data/
│   ├── paket_rax.csv            # Dataset 5.000 paket aktif
│   └── log_selesai.csv          # Arsip riwayat paket selesai / dibatalkan
├── gui/                         # Lapisan Desktop GUI terisolasi penuh
│   ├── __init__.py
│   ├── __main__.py              # Mendukung eksekusi paket via `py -m gui`
│   ├── main_gui.py              # Entry point utama (RancakExpressGUI + Splash Screen)
│   ├── theme.py                 # Konstanta palet Dark-Orange & tipografi
│   ├── service.py               # Adapter RancakExpressService (GUI <-> core & algoritma)
│   ├── requirements.txt         # Dependensi khusus GUI (customtkinter, pillow)
│   ├── assets/
│   │   └── logo_rax.jpg         # Aset logo resmi Rancak Express
│   ├── components/
│   │   ├── __init__.py
│   │   ├── sidebar.py           # Sidebar branding, live status HashTable & Menu 0-8
│   │   ├── graph_canvas.py      # Kanvas peta 14x23, tooltip hover & mesin animasi 60 FPS
│   │   └── metric_charts.py     # Bar Chart kustom berbasis tk.Canvas untuk Benchmark
│   └── views/
│       ├── __init__.py
│       ├── tracking_view.py     # Menu 1: Lacak Paket & Rute BFS
│       ├── multidrop_view.py    # Menu 2: Rute Multi-Paket (1 Kali Jalan)
│       ├── crud_view.py         # Menu 3, 4, 5: Tambah, Update Status & Arsip Paket
│       ├── log_view.py          # Menu 6: Tabel Riwayat Linked List DeliveryLog
│       ├── sim_graph_view.py    # Menu 7: Inspeksi DFS & Uji Banding BFS vs DFS
│       └── benchmark_view.py    # Menu 8: Benchmark Hash Table 5.000 Data
├── .gitignore
└── README.md
```

---

## 📊 Kompleksitas Waktu & Memori (Big-O)

| Struktur Data & Operasi | Best Case | Average Case | Worst Case | Memori |
| :--- | :---: | :---: | :---: | :---: |
| **Hash Table** (`insert` / `search` / `delete`) | $O(1)$ | $O(1)$ | $O(n)$ | $O(n + m)$ |
| **Graph — Cek Jalur Langsung** (*Adjacency Matrix*) | $O(1)$ | $O(1)$ | $O(1)$ | $O(V^2)$ |
| **Graph — BFS Tunggal & DFS** (*Adjacency Matrix*) | $O(V^2)$ | $O(V^2)$ | $O(V^2)$ | $O(V^2)$ |
| **Graph — BFS Multi-Paket / Multi-Drop** | $O(V^2)$ | $O(p^2 \cdot V^2)$ | $O(p^2 \cdot V^2)$ | $O(V^2)$ |
| **Queue & Stack Mandiri** (`enqueue`/`dequeue`, `push`/`pop`) | $O(1)$ | $O(1)$ | $O(1)$ | $O(V)$ |
| **Log Riwayat** (`DeliveryLog.tambah_log` via `tail`) | $O(1)$ | $O(1)$ | $O(1)$ | $O(k)$ |

> **Keterangan Variabel:** `n` = jumlah paket aktif, `m` = kapasitas slot `HashTable` (`1.009 → 2.027 → 4.057 → 8.117`), `V` = jumlah gedung kampus (`14`), `p` = jumlah gedung tujuan unik pada sesi *multi-drop* (`1 ≤ p ≤ 13`), `k` = jumlah entri riwayat pengiriman.

---

## 🚀 Cara Instalasi & Menjalankan

### 1. Prasyarat
- **Python 3.10+** (Windows dengan `tkinter` bawaan Python).

### 2. Instalasi Dependensi GUI
Masuk ke folder proyek `Rancak_Express_GUI`, lalu instal `customtkinter` dan `pillow`:

```powershell
cd Rancak_Express_GUI
py -m pip install -r gui/requirements.txt
```

### 3. Menjalankan Aplikasi Desktop GUI
Jalankan dengan perintah:

```powershell
py -m gui
```

*(Alternatif: Anda juga dapat menjalankan langsung `py gui/main_gui.py`. Apabila ingin membuka versi terminal CLI dari folder yang sama, jalankan `py main.py`.)*

---

## 🧠 Catatan Teknis Algoritma

> [!NOTE]
> **Perilaku BFS vs DFS & Penggunaan Bobot Jarak (Meter):**
> - **BFS (`BFSTraversal`)** bekerja mencari jalur dengan **jumlah transit (perpindahan) gedung paling sedikit** (*unweighted shortest-hop path*).
> - **DFS (`DFSTraversal`)** menelusuri cabang graf secara mendalam menggunakan *Stack* mandiri untuk uji keterjangkauan seluruh 14 gedung (*reachability*) sekaligus menunjukkan perbandingan lintasan terhadap BFS.
> - **Bobot Jarak (Meter)** pada *Adjacency Matrix* `14 × 14` dijumlahkan setelah jalur terbentuk untuk menampilkan **estimasi total jarak tempuh kurir**, serta dipakai sebagai **pemecah seri (*tie-breaker*)** saat menentukan pemberhentian gedung terdekat berikutnya pada fitur **Rute Multi-Paket (`bfs_multi_drop`)**.
