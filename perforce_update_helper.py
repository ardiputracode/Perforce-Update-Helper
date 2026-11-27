#!/usr/bin/env python3
"""
Perforce Update Helper
======================
Ambil revisi terbaru dari folder Perforce mana pun dengan satu perintah,
tanpa perlu klik-klik manual di P4V.

Developed by ardi.putra with full AI coding assistance.

Contoh:
  python perforce_update_helper.py                                  # pakai semua setting di blok SETTING DEFAULT
  python perforce_update_helper.py -d //depot/project/folder        # timpa depot path
  python perforce_update_helper.py -n                               # preview saja
  python perforce_update_helper.py -m                               # download ulang file yang terhapus di lokal
  python perforce_update_helper.py --no-force                       # matikan opsi yang di-set True di script
  python perforce_update_helper.py -r "@12345"                      # sync ke changelist tertentu
                                                                    # (di PowerShell WAJIB pakai kutip;
                                                                    #  -r 12345 juga bisa, tanpa @)
"""

import argparse
import re
import subprocess
import sys

# ============================================================
# SETTING DEFAULT
#
# Nilai di bawah adalah nilai cadangan (default). Ada 2 cara memakainya:
#   1) Isi di sini, lalu jalankan tanpa argumen:   python perforce_update_helper.py
#   2) Kosongkan di sini, lalu kirim lewat argumen: python perforce_update_helper.py -d //depot/folder -c workspace
#      (argumen selalu menimpa nilai di sini)
#
# WAJIB diisi (di script atau lewat argumen):
#   - DEFAULT_DEPOT_PATH / -d
#   - DEFAULT_CLIENT / -c   (kecuali P4CLIENT sudah ter-set di sistem, cek: p4 set P4CLIENT)
#     Kalau kosong dan P4CLIENT tidak ter-set, p4 memakai nama komputer sebagai nama
#     workspace dan akan error "Client 'NAMA-PC' unknown".
# Boleh kosong: USER dan PORT, kalau sudah ter-set di sistem (cek: p4 set).
# ============================================================

# ---------------- KONEKSI & LOKASI ----------------

# DEFAULT_DEPOT_PATH = path folder DI SERVER Perforce (diawali //), bukan path di komputer.
#   Contoh: "//depot/project/folder"
#   Cara cari:
#     a) P4V: klik kanan folder di tab "Depot" > Properties (atau lihat path di bagian atas
#        tree), lalu salin path yang diawali "//".
#     b) Terminal: lihat daftar depot dengan   p4 depots
#        lalu telusuri folder dengan          p4 dirs "//namadepot/*"
#                                              p4 dirs "//namadepot/folder/*"
#     c) Kalau sudah tahu path lokalnya (di komputer), tanya server:
#          p4 where "D:\path\lokal\folder\..."
#        Kolom pertama hasilnya adalah depot path-nya.
#   Jangan sertakan "/..." di belakang, script menambahkannya sendiri.
DEFAULT_DEPOT_PATH = ""

# DEFAULT_USER = username Perforce.
#   Cara cari: p4 info   (baris "User name"), atau P4V > Connection > Connection Info.
#   Kosong = pakai P4USER yang sudah ter-set (cek: p4 set).
DEFAULT_USER = ""

# DEFAULT_CLIENT = nama workspace (client) Perforce kamu.
#   Cara cari:
#     a) P4V: lihat dropdown "Workspace" di pojok kanan atas, atau tab Workspaces.
#     b) Terminal: p4 clients -u USERNAME_KAMU
#        Pilih yang kolom "root"-nya sama dengan folder lokal tempat file mau diunduh.
#        (Kalau ada beberapa PC, pilih yang namanya sesuai PC yang sedang dipakai.)
#     c) Lihat yang sedang aktif sekarang: p4 info   (baris "Client name")
#   Kosong = pakai P4CLIENT yang sudah ter-set (cek: p4 set). Kalau muncul error
#   "Client 'xxx' unknown", artinya nama default dari hostname tidak ada di server,
#   jadi isi nilai ini.
DEFAULT_CLIENT = ""

# DEFAULT_PORT = alamat server Perforce. REKOMENDASI: BIARKAN KOSONG.
#   Kosong = pakai P4PORT yang sudah ter-set di sistem (cek: p4 set P4PORT), sama seperti
#   yang dipakai P4V dan perintah p4 lainnya di terminal.
#   Kalau P4PORT belum ter-set, atur sekali secara permanen (tidak perlu isi di script):
#       p4 set P4PORT=ssl:namaserver.perusahaan.com:1667
#   Info penting kalau mau mengisinya di sini:
#     - Formatnya harus lengkap: host:port, bukan port saja. Port saja (misal "1667")
#       dianggap localhost dan akan error "connection refused".
#     - Kalau server memakai SSL, WAJIB pakai prefix "ssl:", contoh
#       "ssl:namaserver.perusahaan.com:1667". Tanpa itu muncul error
#       "Failed client connect, server using SSL".
#     - Cek alamat server dengan: p4 info (baris "Server address"), atau
#       P4V > Connection > Connection Info.
#     - Pertama kali konek lewat SSL, mungkin perlu: p4 trust -y
#     - Kalau muncul error soal password/sesi: p4 login
DEFAULT_PORT = ""

# DEFAULT_REVISION = revisi yang diambil.
#   "#head" = terbaru (default), "@12345" = sampai changelist 12345,
#   "@2026/10/27" = kondisi pada tanggal tersebut.
DEFAULT_REVISION = "#head"

# ---------------- OPSI (True = aktif, False = nonaktif) ----------------
# Bisa ditimpa dari command line: pakai --nama-opsi untuk mengaktifkan,
# atau --no-nama-opsi untuk menonaktifkan (contoh: --no-force, --no-preview).

# DEFAULT_PREVIEW = hanya tampilkan apa yang AKAN dilakukan, tanpa download apa pun.
#   Aman untuk coba-coba. (argumen: -n / --preview / --no-preview)
DEFAULT_PREVIEW = False

# DEFAULT_RESTORE_MISSING = download ulang file yang terhapus di lokal.
#   Perlu karena kalau file dihapus manual (bukan lewat p4), server tetap mengira kamu masih
#   punya file itu, jadi sync biasa bilang "up-to-date".
#   (argumen: -m / --restore-missing / --no-restore-missing)
DEFAULT_RESTORE_MISSING = False

# DEFAULT_FORCE = paksa download ulang SEMUA file di folder, termasuk yang masih ada dan
#   tidak berubah, lalu menimpanya tanpa pengecekan. Bisa lama di folder besar, dan file
#   yang diubah lokal tanpa "p4 edit" akan tertimpa.
#   HATI-HATI: sebaiknya biarkan False kecuali memang perlu.
#   (argumen: -f / --force / --no-force)
DEFAULT_FORCE = False

# DEFAULT_QUIET = kurangi output saat sync (p4 sync -q).
#   (argumen: -q / --quiet / --no-quiet)
DEFAULT_QUIET = False

# DEFAULT_EDIT = setelah sync, checkout (p4 edit) SEMUA file di folder untuk diedit.
#   Biasanya tidak perlu untuk sekadar "ambil latest".
#   (argumen: --edit / --no-edit)
DEFAULT_EDIT = False

# ============================================================


def build_base_cmd(args):
    cmd = ["p4"]
    if args.port:
        cmd += ["-p", args.port]
    if args.user:
        cmd += ["-u", args.user]
    if args.client:
        cmd += ["-c", args.client]
    return cmd


def run(cmd, check=True):
    print(f"> {' '.join(cmd)}")
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            # Jangan crash kalau output p4 memakai encoding non-lokal (mis. nama file unicode).
            errors="replace",
            # Cegah script menggantung menunggu input (mis. prompt trust SSL) tanpa terlihat.
            stdin=subprocess.DEVNULL,
        )
    except FileNotFoundError:
        print("[ERROR] Perintah 'p4' tidak ditemukan.")
        print("[HINT] Install Perforce CLI (Helix Core Command-Line Client) dan pastikan 'p4' ada di PATH.")
        sys.exit(1)
    except OSError as e:
        print(f"[ERROR] Gagal menjalankan p4: {e}")
        sys.exit(1)

    if check and result.returncode != 0:
        err = result.stderr.strip() or result.stdout.strip()
        print(f"[ERROR] {err}")
        low = err.lower()
        if "password" in low or "login" in low:
            print("[HINT] Sesi login habis. Jalankan: p4 login")
        if "unknown" in low and "client" in low:
            print("[HINT] Nama workspace salah. Cek dengan: p4 clients -u <username>")
        if "ssl" in low:
            print("[HINT] Server pakai SSL. Pakai prefix 'ssl:' di P4PORT, atau set: p4 set P4PORT=ssl:host:port")
        if "trust" in low:
            print("[HINT] Jalankan sekali: p4 trust -y")
        if "connect" in low and ("refused" in low or "failed" in low):
            print("[HINT] Cek P4PORT (p4 set P4PORT). Format harus host:port, bukan port saja.")
        sys.exit(result.returncode)
    return result


def parse_missing_files(output):
    """Ambil daftar path dari output 'p4 diff -sd' (baris berakhiran '- missing')."""
    missing = []
    for line in output.splitlines():
        line = line.strip()
        if not line.lower().endswith("- missing"):
            continue
        spec = line[:-len("- missing")].strip()
        if "#" in spec:
            spec = spec.rsplit("#", 1)[0].strip()
        if spec and spec not in missing:
            missing.append(spec)
    return missing


def parse_opened_deletes(output):
    """Ambil set path (lowercase) dari 'p4 opened' dengan aksi delete/move-delete."""
    deleted = set()
    for line in output.splitlines():
        # Format: //depot/path/file#rev - <action> <change> (<type>)
        m = re.match(r"^(.*#\d+)\s+-\s+(\S+)", line.strip())
        if not m:
            continue
        spec, action = m.group(1), m.group(2).lower()
        if "delete" not in action:
            continue
        spec = spec.rsplit("#", 1)[0].strip()
        if spec:
            deleted.add(spec.lower())
    return deleted


def main():
    parser = argparse.ArgumentParser(
        description="Perforce Update Helper: sync revisi terbaru folder Perforce. "
                    "Developed by ardi.putra with full AI coding assistance.")
    parser.add_argument("-d", "--depot", default=DEFAULT_DEPOT_PATH, help="Depot path folder, contoh: //depot/proj/folder")
    parser.add_argument("-u", "--user", default=DEFAULT_USER, help="Username Perforce")
    parser.add_argument("-c", "--client", default=DEFAULT_CLIENT, help="Nama workspace/client")
    parser.add_argument("-p", "--port", default=DEFAULT_PORT, help="P4PORT (server), kosong = pakai setting sistem")
    parser.add_argument("-r", "--rev", default=DEFAULT_REVISION, help="Revision spec (#head, @CL, @tanggal)")

    flag = argparse.BooleanOptionalAction
    parser.add_argument("-n", "--preview", action=flag, default=DEFAULT_PREVIEW,
                        help="Preview saja, tanpa download")
    parser.add_argument("-m", "--restore-missing", action=flag, default=DEFAULT_RESTORE_MISSING,
                        help="Download ulang file yang terhapus di lokal")
    parser.add_argument("-f", "--force", action=flag, default=DEFAULT_FORCE,
                        help="Force resync semua file (p4 sync -f)")
    parser.add_argument("-q", "--quiet", action=flag, default=DEFAULT_QUIET,
                        help="Kurangi output (p4 sync -q)")
    parser.add_argument("--edit", action=flag, default=DEFAULT_EDIT,
                        help="Setelah sync, p4 edit semua file di folder")
    args = parser.parse_args()

    if not args.depot:
        parser.error("Depot path wajib diisi: pakai -d //depot/path atau set DEFAULT_DEPOT_PATH di script.")

    depot = args.depot.strip().rstrip("/")
    # Toleransi kalau user ikut menuliskan "/..." di belakang depot path.
    if depot.endswith("/..."):
        depot = depot[:-4].rstrip("/")
    if not depot:
        parser.error("Depot path tidak valid: pakai -d //depot/path")

    # Normalisasi revisi: "#head", "@12345", atau 12345 (otomatis jadi @12345).
    rev = (args.rev or "").strip()
    if not rev:
        rev = "#head"
    elif not rev.startswith(("#", "@")):
        rev = "@" + rev

    base = build_base_cmd(args)

    print("=" * 50)
    print(" Perforce Update Helper")
    print(" Developed by ardi.putra with full AI coding assistance")
    print("=" * 50)

    # Tampilkan opsi yang aktif
    active = [name for name, on in [
        ("preview", args.preview), ("restore-missing", args.restore_missing),
        ("force", args.force), ("quiet", args.quiet), ("edit", args.edit)] if on]
    print(f"[INFO] Opsi aktif: {', '.join(active) if active else '(tidak ada)'}")
    print(f"[INFO] Target: {depot}/...{rev}")

    # Cek koneksi & login
    run(base + ["login", "-s"])

    # Cek workspace/client valid sebelum sync.
    # Catatan: kalau client tidak dikenal, p4 biasanya menulis error ke stderr
    # dan return code != 0, jadi stdout dan stderr harus sama-sama diperiksa.
    info_res = run(base + ["info"], check=False)
    info = f"{info_res.stdout}\n{info_res.stderr}"
    if info_res.returncode != 0 or "client unknown" in info.lower():
        user = args.user
        for line in info_res.stdout.splitlines():
            if line.startswith("User name:") and not user:
                user = line.split(":", 1)[1].strip()
        print("[ERROR] Workspace/client belum diisi atau tidak dikenal oleh server.")
        if info_res.stderr.strip():
            print(f"        Detail: {info_res.stderr.strip()}")
        print("        Isi DEFAULT_CLIENT di script, atau jalankan dengan -c NAMA_WORKSPACE.")
        print("        Workspace yang tersedia untuk user kamu (pilih yang root-nya sesuai folder lokal):")
        if user:
            clients_cmd = ["p4"]
            if args.port:
                clients_cmd += ["-p", args.port]
            clients_cmd += ["clients", "-u", user]
            clients = run(clients_cmd, check=False)
            print(clients.stdout.strip() or clients.stderr.strip()
                  or "        (tidak ada hasil, cek username dengan: p4 info)")
        else:
            print("        (username belum diketahui; cek dengan: p4 info, "
                  "lalu jalankan: p4 clients -u USERNAME)")
        sys.exit(1)

    # Tampilkan lokasi lokal tujuan
    where = run(base + ["where", f"{depot}/..."], check=False)
    if where.stdout.strip():
        print(f"[INFO] Mapping: {where.stdout.strip()}")

    # Sync
    sync_cmd = base + ["sync"]
    if args.preview:
        sync_cmd.append("-n")
    if args.force:
        sync_cmd.append("-f")
    if args.quiet and not args.preview:
        # Saat preview, -q jangan dipakai supaya daftar file tetap terlihat.
        sync_cmd.append("-q")
    sync_cmd.append(f"{depot}/...{rev}")

    result = run(sync_cmd, check=False)
    out = result.stdout.strip()
    err = result.stderr.strip()

    # "up-to-date" bisa muncul di stdout, jadi periksa keduanya.
    if result.returncode != 0 and "up-to-date" not in (out + "\n" + err).lower():
        print(f"[ERROR] {err or out}")
        sys.exit(result.returncode)

    if args.quiet and not args.preview:
        print("[INFO] Sync selesai (mode quiet).")
    else:
        print(out or err or "[INFO] Sudah up-to-date.")

    # Restore file yang terhapus di lokal.
    # Penyebab: kalau file dihapus manual (bukan lewat p4), server tetap mengira kamu
    # masih punya file itu, jadi "p4 sync" biasa bilang up-to-date.
    exit_code = 0
    if args.restore_missing:
        missing_res = run(base + ["diff", "-sd", f"{depot}/..."], check=False)
        missing = parse_missing_files(missing_res.stdout)
        diff_failed = False
        if missing_res.returncode != 0 and not missing:
            # Sebagian versi p4 mengembalikan exit code != 0 walau tidak ada file hilang,
            # jadi hanya anggap gagal kalau memang tidak ada data yang bisa dipakai.
            detail = missing_res.stderr.strip() or missing_res.stdout.strip()
            print(f"[WARN] Gagal memeriksa file yang hilang di lokal: "
                  f"{detail or 'perintah p4 diff -sd gagal'}")
            diff_failed = True
            exit_code = 1

        # File yang memang sengaja dihapus/dipindah lewat p4 jangan dikembalikan.
        skipped = []
        opened_failed = False
        if missing:
            opened = run(base + ["opened", f"{depot}/..."], check=False)
            opened_output = f"{opened.stdout}\n{opened.stderr}".lower()
            # "not opened" bukan error: artinya memang tidak ada file yang sedang dibuka.
            opened_failed = (opened.returncode != 0
                             and "not opened" not in opened_output
                             and "no file" not in opened_output)
            if opened_failed:
                detail = opened.stderr.strip() or opened.stdout.strip()
                print(f"[ERROR] Gagal memeriksa file yang sedang dibuka (p4 opened): {detail}")
                print("[INFO] Restore file hilang dibatalkan agar file yang sengaja "
                      "dihapus/dipindah tidak ikut kembali.")
                missing = []
                exit_code = opened.returncode
            else:
                deleted = parse_opened_deletes(opened.stdout)
                skipped = [p for p in missing if p.lower() in deleted]
                if skipped:
                    missing = [p for p in missing if p.lower() not in deleted]
                    print(f"[INFO] {len(skipped)} file dilewati karena sedang "
                          "dihapus/dipindah lewat p4.")

        if missing:
            if args.preview:
                print(f"[INFO] {len(missing)} file hilang di lokal, akan diunduh ulang (preview)...")
            else:
                print(f"[INFO] {len(missing)} file hilang di lokal, diunduh ulang...")
            for i in range(0, len(missing), 100):
                batch = missing[i:i + 100]
                cmd = base + ["sync", "-f"]
                if args.preview:
                    cmd.append("-n")
                if args.quiet and not args.preview:
                    cmd.append("-q")
                # Pakai revisi yang sama dengan sync utama (mis. @12345), bukan selalu head.
                cmd += [f"{path}{rev}" for path in batch]
                res = run(cmd, check=False)
                if res.stdout.strip():
                    print(res.stdout.strip())
                if res.returncode != 0:
                    print(f"[ERROR] {res.stderr.strip() or 'Gagal sync file yang hilang.'}")
                    exit_code = res.returncode
        elif not diff_failed and not opened_failed:
            if skipped:
                print("[INFO] Tidak ada file yang perlu diunduh ulang.")
            else:
                print("[INFO] Tidak ada file yang hilang di lokal.")

    # Checkout untuk edit (opsional)
    if args.edit and not args.preview:
        edit_result = run(base + ["edit", f"{depot}/..."], check=False)
        print(edit_result.stdout.strip() or edit_result.stderr.strip())
        if edit_result.returncode != 0:
            print(f"[ERROR] p4 edit gagal (exit code {edit_result.returncode}).")
            exit_code = edit_result.returncode

    if exit_code:
        print(f"[SELESAI] Ada langkah yang gagal (exit code {exit_code}).")
        sys.exit(exit_code)
    print("[DONE]")


if __name__ == "__main__":
    main()
