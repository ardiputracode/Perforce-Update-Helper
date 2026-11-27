# Perforce Update Helper

Script Python untuk mengambil revisi terbaru dari sebuah folder Perforce dengan satu perintah, tanpa perlu klik-klik manual di P4V.

> Developed by **ardi.putra** with full AI coding assistance.

---

## 1. Latar Belakang Masalah

### Cara lama (manual)

Untuk mendapatkan file terbaru dari Perforce, langkahnya biasanya seperti ini:

1. Buka **P4V**.
2. Pastikan workspace yang aktif sudah benar.
3. Cari folder yang dibutuhkan di tab _Depot_ atau _Workspace_.
4. Klik kanan folder, pilih **Get Latest Revision**.
5. Kalau ada file yang terhapus di lokal dan tidak ikut terunduh, ulangi dengan **Get Revision > Force Operation**, yang mengunduh ulang semuanya (lama).

Langkah ini harus diulang setiap kali butuh update, dan mudah salah (salah workspace, salah folder, lupa force, dan lain-lain).

### Masalah tambahan: file terhapus di lokal tidak ikut terunduh

Perforce menyimpan catatan di server tentang file dan revisi apa saja yang sudah ada di workspace kamu (_have list_). Kalau sebuah file dihapus **lewat Explorer** (bukan lewat Perforce), server tidak tahu dan tetap mengira file itu ada. Akibatnya `Get Latest` / `p4 sync` biasa menjawab _up-to-date_ dan file yang hilang tidak diunduh ulang.

### Solusi

Perforce Update Helper mengotomatiskan seluruh proses di atas:

- **Satu perintah** (atau satu klik kalau dibuatkan shortcut) untuk sync folder ke revisi terbaru.
- Bisa dijalankan **otomatis** lewat Task Scheduler.
- Opsi **`restore-missing`** yang hanya mengunduh ulang file yang terhapus di lokal, tanpa mengunduh ulang semua file.
- Semua setting disimpan di bagian atas script, jadi tidak perlu mengetik argumen berulang.
- Pengecekan awal (login, workspace) dengan pesan error dan _hint_ yang jelas.

---

## 2. Fungsi

| Fungsi                     | Keterangan                                                                    |
| -------------------------- | ----------------------------------------------------------------------------- |
| Sync ke revisi terbaru     | `p4 sync <depot>/...#head`                                                    |
| Sync ke revisi tertentu    | Changelist (`@12345`) atau tanggal (`@2026/10/27`)                            |
| Preview                    | Menampilkan apa yang akan dilakukan tanpa mengunduh apa pun                   |
| Restore file yang terhapus | Mendeteksi file hilang di lokal (`p4 diff -sd`) lalu mengunduh hanya file itu; file yang sedang `p4 delete`/`p4 move` dilewati |
| Force resync               | Mengunduh ulang semua file dan menimpanya (hati-hati)                         |
| Checkout untuk edit        | `p4 edit` semua file di folder setelah sync (opsional, dilewati saat preview)  |
| Validasi awal              | Cek koneksi, login, dan workspace sebelum sync                                |
| Hint error                 | Petunjuk otomatis untuk error umum (SSL, login, workspace, koneksi, `p4` tidak ditemukan) |

---

## 3. Persiapan

### Kebutuhan

- Python 3.9 atau lebih baru (cek: `python --version`)
- Perforce CLI (`p4`) terinstall dan bisa dipanggil dari terminal (cek: `p4 -V`). Setelah install, **buka terminal baru** agar `p4` terbaca di `PATH`.
- Sudah punya workspace (client) Perforce

### Cek `p4` sudah terkonfigurasi

```bash
p4 info
```

Kalau berhasil, akan tampil `User name`, `Client name`, `Server address`, dan lain-lain.

---

## 4. Cara Setting

Buka `perforce_update_helper.py` dan edit blok **SETTING DEFAULT** di bagian atas file.

### 4.1 Koneksi dan lokasi

Nilai di blok **SETTING DEFAULT** adalah nilai cadangan (default). Ada 2 cara memakainya:

1. Isi di script, lalu jalankan tanpa argumen: `python perforce_update_helper.py`
2. Kosongkan di script, lalu kirim lewat argumen: `python perforce_update_helper.py -d //depot/folder -c workspace` (argumen selalu menimpa nilai di script)

Yang **wajib** diisi (di script atau lewat argumen): `DEFAULT_DEPOT_PATH` / `-d`, dan `DEFAULT_CLIENT` / `-c` (kecuali `P4CLIENT` sudah ter-set di sistem, cek: `p4 set P4CLIENT`). Kalau client kosong dan `P4CLIENT` tidak ter-set, `p4` memakai nama komputer sebagai nama workspace dan akan error `Client 'NAMA-PC' unknown`. `USER` dan `PORT` boleh kosong kalau sudah ter-set di sistem (cek: `p4 set`).

Argumen CLI yang setara: `-d/--depot`, `-u/--user`, `-p/--port`, `-c/--client`, `-r/--rev`.

| Setting              | Status                                          | Penjelasan                                                                                                                                                                                                                                                                                                                | Cara cari / info penting                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| -------------------- | ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `DEFAULT_DEPOT_PATH` | **Wajib**                                       | Path folder **di server** Perforce (diawali `//`), bukan path di komputer.<br>Contoh: `"//depot/project/folder"`<br>Tidak perlu menyertakan `/...`; kalau ada, script membuangnya lalu menambahkannya sendiri.                                                                                                                                    | **a) P4V:** klik kanan folder di tab "Depot" > Properties (atau lihat path di bagian atas tree), lalu salin path yang diawali `//`.<br>**b) Terminal:** lihat daftar depot dengan `p4 depots`, lalu telusuri folder dengan `p4 dirs "//namadepot/*"` dan `p4 dirs "//namadepot/folder/*"`.<br>**c) Kalau sudah tahu path lokalnya** (di komputer), tanya server: `p4 where "D:\path\lokal\folder\..."`. Kolom pertama hasilnya adalah depot path-nya.                                                                                                                                                            |
| `DEFAULT_USER`       | Opsional                                        | Username Perforce.<br>Kosong = pakai `P4USER` yang sudah ter-set (cek: `p4 set`).                                                                                                                                                                                                                                         | Terminal: `p4 info` (baris "User name").<br>P4V: Connection > Connection Info.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `DEFAULT_CLIENT`     | **Wajib**<br>(kecuali `P4CLIENT` sudah ter-set) | Nama workspace (client) Perforce kamu.<br>Kosong = pakai `P4CLIENT` yang sudah ter-set (cek: `p4 set`).<br>Kalau muncul error `Client 'xxx' unknown`, artinya nama default dari hostname tidak ada di server, jadi isi nilai ini.                                                                                         | **a) P4V:** lihat dropdown "Workspace" di pojok kanan atas, atau tab Workspaces.<br>**b) Terminal:** `p4 clients -u USERNAME_KAMU`. Pilih yang kolom "root"-nya sama dengan folder lokal tempat file mau diunduh. (Kalau ada beberapa PC, pilih yang namanya sesuai PC yang sedang dipakai.)<br>**c) Yang sedang aktif sekarang:** `p4 info` (baris "Client name").                                                                                                                                                                                                                                              |
| `DEFAULT_PORT`       | Opsional<br>**Rekomendasi: kosongkan**          | Alamat server Perforce.<br>Kosong = pakai `P4PORT` yang sudah ter-set di sistem (cek: `p4 set P4PORT`), sama seperti yang dipakai P4V dan perintah `p4` lainnya di terminal.<br>Kalau `P4PORT` belum ter-set, atur sekali secara permanen (tidak perlu isi di script): `p4 set P4PORT=ssl:namaserver.perusahaan.com:1667` | **Info penting kalau mau mengisinya di script:**<br>- Formatnya harus lengkap: `host:port`, bukan port saja. Port saja (misal `"1667"`) dianggap localhost dan akan error "connection refused".<br>- Kalau server memakai SSL, **wajib** pakai prefix `ssl:`, contoh `"ssl:namaserver.perusahaan.com:1667"`. Tanpa itu muncul error "Failed client connect, server using SSL".<br>- Cek alamat server dengan `p4 info` (baris "Server address"), atau P4V > Connection > Connection Info.<br>- Pertama kali konek lewat SSL, mungkin perlu: `p4 trust -y`<br>- Kalau muncul error soal password/sesi: `p4 login` |
| `DEFAULT_REVISION`   | Opsional                                        | Revisi yang diambil.<br>`"#head"` = terbaru (default)<br>`"@12345"` = sampai changelist 12345<br>`"@2026/10/27"` = kondisi pada tanggal tersebut                                                                                                                                                                          | -                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |

> **Revisi & PowerShell:** di PowerShell, `@12345` **harus dikutip** menjadi `-r "@12345"`. Tanpa kutip, `@` dianggap operator _splatting_ sehingga nilainya hilang dan muncul error `expected one argument`. Script juga menerima `-r 12345` (tanpa `@`) dan otomatis mengubahnya menjadi `@12345`. Nilai `DEFAULT_REVISION` di dalam script tidak perlu dikutip.

### 4.2 Opsi (`True` / `False`)

Semua opsi bersifat **opsional** (default `False`). Bisa ditimpa dari command line: pakai `--nama-opsi` untuk mengaktifkan, atau `--no-nama-opsi` untuk menonaktifkan (contoh: `--no-force`, `--no-preview`).

| Setting                   | Status                    | Default | Penjelasan                                                                                                                                                                                                                                                              | Argumen CLI                                         |
| ------------------------- | ------------------------- | ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- |
| `DEFAULT_PREVIEW`         | Opsional                  | `False` | Hanya tampilkan apa yang **akan** dilakukan, tanpa download apa pun.<br>Aman untuk coba-coba.                                                                                                                                                                           | `-n` / `--preview` / `--no-preview`                 |
| `DEFAULT_RESTORE_MISSING` | Opsional                  | `False` | Download ulang file yang terhapus di lokal.<br>Perlu karena kalau file dihapus manual (bukan lewat `p4`), server tetap mengira kamu masih punya file itu, jadi sync biasa bilang "up-to-date".                                                                          | `-m` / `--restore-missing` / `--no-restore-missing` |
| `DEFAULT_FORCE`           | Opsional<br>**Hati-hati** | `False` | Paksa download ulang **semua** file di folder, termasuk yang masih ada dan tidak berubah, lalu menimpanya tanpa pengecekan. Bisa lama di folder besar, dan file yang diubah lokal tanpa `p4 edit` akan tertimpa.<br>**Sebaiknya biarkan `False` kecuali memang perlu.** | `-f` / `--force` / `--no-force`                     |
| `DEFAULT_QUIET`           | Opsional                  | `False` | Kurangi output saat sync (`p4 sync -q`). Tidak diterapkan saat preview (`-n`) agar daftar file tetap terlihat.                                                                                                                                                                                                                                | `-q` / `--quiet` / `--no-quiet`                     |
| `DEFAULT_EDIT`            | Opsional                  | `False` | Setelah sync, checkout (`p4 edit`) **semua** file di folder untuk diedit.<br>Biasanya tidak perlu untuk sekadar "ambil latest". Dilewati saat preview (`-n`).                                                                                                                                         | `--edit` / `--no-edit`                              |

### 4.3 Setting `P4PORT` (sekali saja)

Lebih baik atur di sistem daripada di script:

```bash
p4 set P4PORT=ssl:namaserver.perusahaan.com:1667
```

Hal penting soal port:

- Format harus lengkap `host:port`. Port saja (misalnya `1667`) dianggap `localhost` dan error _connection refused_.
- Server SSL **wajib** memakai prefix `ssl:`. Tanpa itu error _Failed client connect, server using SSL_.
- Pertama kali konek lewat SSL mungkin perlu `p4 trust -y`.
- Kalau sesi login habis: `p4 login`.

### 4.4 Contoh konfigurasi siap pakai

```python
DEFAULT_DEPOT_PATH = "//depot/project/folder"
DEFAULT_USER = "nama.user"
DEFAULT_CLIENT = "nama.user_PC_project_1234"
DEFAULT_PORT = ""
DEFAULT_REVISION = "#head"

DEFAULT_PREVIEW = False
DEFAULT_RESTORE_MISSING = True   # otomatis kembalikan file yang terhapus
DEFAULT_FORCE = False
DEFAULT_QUIET = False
DEFAULT_EDIT = False
```

---

## 5. Cara Menjalankan

```bash
python perforce_update_helper.py                      # pakai semua setting di script
python perforce_update_helper.py -n                   # preview dulu
python perforce_update_helper.py -m                   # sync + kembalikan file yang terhapus
python perforce_update_helper.py -d //depot/folder2   # timpa depot path
python perforce_update_helper.py -r "@12345"          # sync ke changelist tertentu (kutip di PowerShell)
python perforce_update_helper.py -r 12345             # sama saja, tanpa @
python perforce_update_helper.py -r "@2026/10/27"     # sync sesuai kondisi tanggal
python perforce_update_helper.py --no-restore-missing # matikan opsi yang di-set True di script
```

Argumen command line selalu menimpa nilai di script.

---

## 6. Menjadikannya Satu Klik / Otomatis

### Opsi A: Satu klik lewat file `.bat`

Buat `sync.bat` di folder yang sama dengan `perforce_update_helper.py`:

```bat
@echo off
cd /d "%~dp0"
python perforce_update_helper.py
pause
```

Klik dua kali `sync.bat` dan proses langsung jalan. `pause` menahan jendela supaya hasilnya bisa dibaca. Shortcut-nya bisa ditaruh di Desktop.

### Opsi B: Otomatis saat login / terjadwal (Task Scheduler)

1. Buka **Task Scheduler**, lalu **Create Basic Task**.
2. Pilih trigger (misalnya _When I log on_ atau harian jam tertentu).
3. Action: _Start a program_.
   - Program: `python`
   - Arguments: `C:\path\ke\perforce_update_helper.py -q`
   - Start in: `C:\path\ke\`
4. Untuk jalan otomatis, pastikan sesi login Perforce tidak kedaluwarsa. Tanyakan ke admin Perforce soal _ticket_ yang berumur panjang kalau perlu.

Script mengembalikan **exit code non-zero** kalau sync, pengecekan/restore file hilang, atau `p4 edit` gagal, jadi Task Scheduler bisa menandai task sebagai gagal (bukan selalu terlihat sukses). Kalau pengecekan file hilang (`p4 diff -sd`) atau daftar file terbuka (`p4 opened`) gagal, restore dibatalkan dan script tetap keluar non-zero.

---

## 7. Flow Script

```mermaid
flowchart TD
    A([Mulai]) --> B[Baca setting default dan argumen CLI<br/>normalisasi depot & revisi<br/>argumen menimpa setting]
    B --> C{Depot path<br/>terisi?}
    C -- Tidak --> C1[/Error: depot wajib diisi/]
    C1 --> Z([Selesai])
    C -- Ya --> D[Tampilkan opsi aktif]
    D --> E[p4 login -s<br/>cek koneksi dan login]
    E --> F{Berhasil?}
    F -- Tidak --> F1[/Tampilkan error + hint<br/>SSL, login, trust, koneksi/]
    F1 --> Z
    F -- Ya --> G[p4 info<br/>cek workspace]
    G --> H{Workspace<br/>dikenal?}
    H -- Tidak --> H1[/Tampilkan daftar workspace<br/>p4 clients -u user (jika user diketahui)/]
    H1 --> Z
    H -- Ya --> I[p4 where<br/>tampilkan path lokal tujuan]
    I --> J[p4 sync depot/...rev<br/>tambah -n, -f; -q hanya jika bukan preview]
    J --> K{restore-missing<br/>aktif?}
    K -- Ya --> L[p4 diff -sd<br/>cari file hilang di lokal]
    L --> L2[p4 opened<br/>lewati file delete / move/delete]
    L2 --> M{Ada file<br/>hilang?}
    M -- Ya --> N[p4 sync -f<br/>hanya file yang hilang<br/>revisi sama, lewati file p4 delete/move]
    M -- Tidak --> O
    N --> O{edit aktif<br/>dan bukan preview?}
    K -- Tidak --> O
    O -- Ya --> P[p4 edit depot/...]
    O -- Tidak --> Q
    P --> Q[/DONE<br/>atau SELESAI + exit code/]
    Q --> Z
```

---

## 8. Cara Kerja `restore-missing`

```mermaid
sequenceDiagram
    participant U as User
    participant S as perforce_update_helper.py
    participant P as Server Perforce

    U->>U: Hapus file di Explorer
    U->>S: python perforce_update_helper.py -m
    S->>P: p4 sync folder/...#head
    P-->>S: up-to-date (server mengira file masih ada)
    S->>P: p4 diff -sd folder/...
    P-->>S: daftar file yang hilang di workspace
    S->>P: p4 opened folder/...
    P-->>S: file yang sedang dibuka (delete / move-delete dilewati)
    S->>P: p4 sync -f (hanya file tersebut)
    P-->>S: file diunduh ulang
    S-->>U: DONE
```

Catatan penting:

- File yang hilang diunduh ulang ke **revisi yang sama** dengan sync utama. Contoh: `-m -r "@12345"` akan mengembalikan file hilang ke changelist 12345, bukan ke `#head`.
- File yang sedang **dihapus atau dipindah lewat `p4`** (aksi `delete` / `move/delete` pada `p4 opened`) **dilewati**, supaya file yang sengaja dihapus/dipindah tidak muncul kembali.
- Kalau pengecekan file hilang (`p4 diff -sd` / `p4 opened`) gagal, restore **dibatalkan** dan script keluar dengan **exit code non-zero**.
- Kalau proses unduh ulang gagal, script tetap menyelesaikan langkah lain (termasuk `p4 edit` kalau aktif), lalu keluar dengan **exit code non-zero**.

---

## 9. Perbandingan Opsi Sync

| Kebutuhan                        | Perintah                              | Kecepatan            | Risiko                                          |
| -------------------------------- | ------------------------------------- | -------------------- | ----------------------------------------------- |
| Ambil update terbaru saja        | `python perforce_update_helper.py`    | Cepat                | Tidak ada                                       |
| Kembalikan file yang terhapus    | `python perforce_update_helper.py -m` | Cepat                | Tidak ada                                       |
| Samakan semua file dengan server | `python perforce_update_helper.py -f` | Lambat (unduh semua) | File yang diubah lokal tanpa `p4 edit` tertimpa |

Catatan: `-m` hanya mengembalikan file yang **terhapus**. File yang **diubah** lokal tanpa `p4 edit` tidak dideteksi oleh `-m`, dan file yang sedang **`p4 delete`/`p4 move`** sengaja dilewati.

---

## 10. Troubleshooting

| Error                                               | Penyebab                                             | Solusi                                                   |
| --------------------------------------------------- | ---------------------------------------------------- | -------------------------------------------------------- |
| `Client 'NAMA-PC' unknown`                          | `DEFAULT_CLIENT` kosong dan `P4CLIENT` tidak ter-set | Isi `DEFAULT_CLIENT` atau jalankan `p4 set P4CLIENT=...` |
| `Failed client connect, server using SSL`           | `P4PORT` tanpa prefix `ssl:`                         | Gunakan `ssl:host:port`                                  |
| `TCP connect to 1667 failed` / `connection refused` | `P4PORT` hanya port, dianggap `localhost`            | Gunakan format `host:port` lengkap                       |
| `Connect to server failed` / `No such host is known`| Host di `P4PORT` salah / tidak ada di jaringan / VPN mati | Cek `p4 set P4PORT`, nyalakan VPN, cek DNS/hosts     |
| `Perforce password (P4PASSWD) invalid or unset`     | Sesi login habis                                     | Jalankan `p4 login`                                      |
| Diminta trust fingerprint                           | Pertama kali konek via SSL                           | Jalankan `p4 trust -y`                                   |
| File yang dihapus tidak terunduh                    | Server mengira file masih ada (_have list_)          | Jalankan dengan `-m`                                     |
| `AttributeError: BooleanOptionalAction`             | Python di bawah 3.9                                  | Upgrade Python                                           |
| `'p4' is not recognized` / `[ERROR] Perintah 'p4' tidak ditemukan` | Perforce CLI belum ada di PATH, atau terminal lama dibuka sebelum install | Install Helix CLI, lalu **buka terminal baru**; cek `p4 -V` |
| `argument -r/--rev: expected one argument`          | `@12345` ditelan operator PowerShell                 | Pakai kutip: `-r "@12345"`, atau `-r 12345`              |
| `[SELESAI] Ada langkah yang gagal`                  | Restore file hilang atau `p4 edit` gagal             | Lihat pesan `[ERROR]` di atasnya                         |

---

## 11. Ringkasan

- Edit blok **SETTING DEFAULT** sekali, lalu cukup jalankan `python perforce_update_helper.py` (atau klik `sync.bat`).
- Atur `P4PORT` di sistem, biarkan `DEFAULT_PORT` kosong.
- Aktifkan `DEFAULT_RESTORE_MISSING = True` agar file yang terhapus di lokal otomatis dikembalikan.
- Hindari `DEFAULT_FORCE = True` kecuali benar-benar perlu.
