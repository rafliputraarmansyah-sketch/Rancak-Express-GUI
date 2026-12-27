# Rancak Express (RAX) — Desktop GUI

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![UI Framework](https://img.shields.io/badge/GUI-CustomTkinter%20%2B%20tk.Canvas-FF7A00)
![Theme](https://img.shields.io/badge/Theme-Dark--Orange-121214)
![Architecture](https://img.shields.io/badge/Architecture-Full%20OOP-2EA44F)

> **"RANCAK ANTAR, RANCAK SAMPAI!"**

**Rancak Express (RAX) Desktop GUI** adalah versi antarmuka grafis modern bertema **Dark-Orange** (`#0D0D0F` matte black + `#FF7A00` electric orange + `#FFFFFF` tipografi bersih) untuk sistem manajemen logistik dan pemetaan rute pengiriman paket kampus. Seluruh tampilan desktop dibangun secara terisolasi di dalam folder `gui/` di atas fondasi struktur data mandiri (**Hash Table**, **Graph Adjacency Matrix**, dan **Singly Linked List**) tanpa mengubah logika inti maupun mode terminal CLI.

---

## Sorotan Fitur Visual & Animasi

- **Identitas Branding Dark-Orange & Splash Screen:** Menampilkan logo resmi Rancak Express beserta tagline *"RANCAK ANTAR, RANCAK SAMPAI!"* pada layar pembuka saat memuat 5.000 data paket serta di sidebar navigasi lengkap dengan indikator *live* status `HashTable` (`Aktif`, `Kapasitas`, `Load Factor`, dan jumlah `Log`).
- **Kanvas Peta Graf Interaktif (14 Gedung × 23 Jalur):** Memvisualisasikan seluruh 14 simpul gedung kampus (`Pos Utama` s.d. `Asrama Mahasiswa`), 23 jalur penghubung tak berarah berbobot jarak (meter), *tooltip hover* interaktif di tiap simpul, serta tombol kontrol animasi (**Play / Ulangi**, **Pause**, **Reset Graf**, kecepatan **0.5x | 1x | 2x**, dan sakelar **Label Jarak**).
- **Animasi Pergerakan Kurir Real-Time (~60 FPS):**
  - **Rute BFS 1 Paket (Menu 1):** Menyorot jalur transit tersedikit dengan garis oranye progresif `#FF7A00` dan efek *pulse* hijau saat kurir tiba di gedung tujuan.
  - **Rute Multi-Paket / Multi-Drop Berantai (Menu 2):** Menandai setiap gedung *drop-off* dengan badge urutan `#1, #2, #3...` serta jeda pengantaran singkat lengkap dengan daftar resi yang diturunkan di tiap gedung.
  - **Inspeksi DFS & Uji Banding BFS vs DFS (Menu 7):** Menampilkan animasi keterjangkauan seluruh `14/14` gedung (penomoran `1..14`) untuk DFS, serta tampilan *overlay* dua warna secara bersamaan — **Oranye (`#FF7A00`)** untuk BFS vs **Biru Sian (`#38BDF8`)** untuk DFS.
- **Grafik Batang Benchmark Kustom (Menu 8):** Visualisasi *Bar Chart* berbasis `tk.Canvas` (tanpa perlu `matplotlib`) untuk membandingkan *Load Factor*, *Jumlah Collision*, *Panjang Rantai Maksimum*, dan *Waktu Pencarian 5.000 Data* antara kondisi sebelum vs sesudah *Dynamic Resizing*.

---

## Pemetaan Fitur Menu (Selaras Menu 0–8)

| Menu | Nama Fitur | Halaman View GUI | Ringkasan Kemampuan |
| :---: | :--- | :--- | :--- |
| **1** | **Lacak Paket & Rute BFS** | `gui/views/tracking_view.py` | Cari 1 resi di `HashTable` ($O(1)$ rata-rata), tampilkan detail + waktu pencarian (`µs`), dan putar animasi rute BFS dari Pos Utama. |
| **2** | **Rute Multi-Paket (1 Kali Jalan)** | `gui/views/multidrop_view.py` | Input beberapa resi sekaligus, kelompokkan paket per gedung + hitung total berat (kg), dan putar animasi *multi-drop* berantai. |
| **3** | **Tambah Paket Baru** | `gui/views/crud_view.py` | Form tervalidasi dengan saran resi otomatis + kartu pantau *Load Factor* dan notifikasi *Dynamic Resizing* otomatis (`> 0.80`). |
| **4** | **Update Status Paket** | `gui/views/crud_view.py` | Cari paket aktif lalu perbarui status (`Diproses`, `Dalam Perjalanan`, `Tertunda`, atau status kustom). |
| **5** | **Selesaikan / Batalkan Paket** | `gui/views/crud_view.py` | Hapus paket dari `HashTable`, pindahkan ke Linked List `DeliveryLog`, dan catat ke `data/log_selesai.csv`. |
| **6** | **Lihat Riwayat Log Pengiriman** | `gui/views/log_view.py` | Tabel *dark-mode* (`Treeview`) langsung dari Linked List `DeliveryLog` dengan pencarian real-time dan filter status. |
| **7** | **Simulasi Graf Wilayah Kampus** | `gui/views/sim_graph_view.py` | Jalankan simulasi Inspeksi DFS Reachability (`14/14` gedung) atau Uji Banding langsung rute BFS vs DFS pada peta graf. |
| **8** | **Benchmark Hash Table (5.000 Data)** | `gui/views/benchmark_view.py` | Eksekusi *non-blocking* 5.000 data (`1.009` tetap vs `1.009 -> 2.027 -> 4.057 -> 8.117`) lengkap dengan tabel dan grafik batang. |
| **0** | **Keluar Aplikasi** | `gui/main_gui.py` | Dialog konfirmasi keluar dengan pembatalan seluruh timer animasi secara bersih. |

---

## Struktur Folder Lengkap

```text
Rancak_Express_GUI/
├── main.py                      # Entry point CLI (tetap bisa dijalankan di terminal)
├── core/                        # Modul struktur data inti (OOP mandiri)
│   ├── __init__.py
│   ├── hash_table.py            # Paket, HashNode, HashTable (Polynomial Hash & Resizing)
│   ├── campus_graph.py          # Adjacency Matrix 14x14 (14 gedung, 23 jalur)
│   └── log_history.py           # LogNode & DeliveryLog (Linked List O(1) + CSV)
├── algoritma/                   # Paket algoritma traversal graf
│   ├── __init__.py
│   ├── bfs.py                   # Queue mandiri & BFSTraversal (bfs_rute, bfs_multi_drop)
│   └── dfs.py                   # Stack mandiri & DFSTraversal (dfs_inspeksi, dfs_rute)
├── utils/
│   ├── __init__.py
│   └── generate_csv.py          # DatasetGenerator (5.000 data simulasi)
├── data/
│   ├── paket_rax.csv            # Dataset 5.000 paket aktif
│   └── log_selesai.csv          # Arsip riwayat paket selesai / dibatalkan
├── gui/                         # Lapisan antarmuka grafis terisolasi
│   ├── __init__.py
│   ├── __main__.py              # Mendukung eksekusi via `py -m gui`
│   ├── main_gui.py              # Entry point GUI (RancakExpressGUI + Splash Screen)
│   ├── theme.py                 # Palet Dark-Orange & tipografi
│   ├── service.py               # Controller/Adapter GUI <-> core/ & algoritma/
│   ├── requirements.txt         # Dependensi khusus GUI (customtkinter, pillow)
│   ├── assets/
│   │   └── logo_rax.jpg         # Aset logo resmi Rancak Express
│   ├── components/
│   │   ├── __init__.py
│   │   ├── sidebar.py           # Sidebar navigasi, branding, & live badge
│   │   ├── graph_canvas.py      # Kanvas peta 14 gedung, 23 jalur & animasi kurir
│   │   └── metric_charts.py     # Grafik batang Benchmark (tk.Canvas)
│   └── views/
│       ├── __init__.py
│       ├── tracking_view.py     # Menu 1
│       ├── multidrop_view.py    # Menu 2
│       ├── crud_view.py         # Menu 3, 4, 5
│       ├── log_view.py          # Menu 6
│       ├── sim_graph_view.py    # Menu 7
│       └── benchmark_view.py    # Menu 8
├── .gitignore
└── README.md
```

---

## Cara Instalasi & Menjalankan

### 1. Prasyarat
- **Python 3.10+** (disarankan Python 3.11–3.14 dengan `tkinter` bawaan Windows).

### 2. Instalasi Dependensi GUI
Masuk ke direktori `Rancak_Express_GUI`, lalu instal dependensi ringan (`customtkinter` dan `pillow`):

```powershell
cd Rancak_Express_GUI
py -m pip install -r gui/requirements.txt
```

### 3. Menjalankan Aplikasi Desktop GUI
Jalankan dengan salah satu perintah berikut dari folder `Rancak_Express_GUI`:

```powershell
py -m gui
```
atau langsung menjalankan berkas *entry point*:
```powershell
py gui/main_gui.py
```

*(Opsional: Mode terminal CLI tetap tersedia dan dapat dijalankan kapan saja dengan `py main.py` menggunakan folder `data/` yang sama).*

---

## Catatan Teknis Algoritma

- **Unweighted BFS (Transit Minimum):** Algoritma *Breadth-First Search* pada `BFSTraversal` meminimalkan jumlah perpindahan (transit) gedung dari titik keberangkatan menuju tujuan.
- **Pemanfaatan Bobot Jarak (Meter):** Bobot jarak pada *Adjacency Matrix* `14 × 14` dijumlahkan setelah jalur terbentuk untuk menampilkan estimasi total jarak tempuh (meter), sekaligus digunakan sebagai **pemecah seri (*tie-breaker*)** ketika memilih pemberhentian terdekat berikutnya pada fitur **Rute Multi-Paket (`bfs_multi_drop`)**.
