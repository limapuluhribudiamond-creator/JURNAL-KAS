import re
import csv
from datetime import datetime

# --- 1. STATE MANAGEMENT & PARAMETER GLOBAL ---
saldo_kas = 0
MIN_PEMBELIAN_DISKON = 0
PROMO_DISKON_PERSEN = 0.0

jurnal_transaksi = []
MODE_PENCATATAN = "" # Menyimpan mode yang dipilih ('FLEKSIBEL' atau 'DETAIL')

# --- KODE WARNA ANSI ---
BOLD = '\033[1m'      # Tebal/Bold
ENDC = '\033[0m'      # Reset warna (termasuk warna dan bold)

# SKEMA WARNA KHUSUS
GREEN = '\033[92m'    # Pemasukan (Kredit)
RED = '\033[91m'      # Pengeluaran (Debit)
BLUE = '\033[94m'     # Laporan/Jurnal
PURPLE = '\033[95m'   # Unduh/Keluar (Diubah menjadi warna Keluar)
YELLOW = '\033[93m'   # Saldo Akhir

# --- UTILITY: FUNGSI UNTUK MENGHILANGKAN KODE ANSI (PENTING UNTUK FORMAT TABEL) ---
def strip_ansi_codes(s):
    """Menghapus kode ANSI dari string untuk menghitung panjang string yang sebenarnya."""
    return re.sub(r'\x1b\[[0-9;]*m', '', s)

# --- FUNGSI BARU: PEMILIHAN MODE AWAL ---
def pilih_mode_pencatatan():
    """Meminta pengguna memilih mode pencatatan: Fleksibel atau Detail."""
    global MODE_PENCATATAN
    print("\n" + "=" * 50)
    print(f"{BOLD}{BLUE}SELAMAT DATANG DI JURNAL KAS SEDERHANA{ENDC}")
    print("=" * 50)

    while True:
        print(f"\n{BOLD}PILIH MODE PENCATATAN:{ENDC}")
        print(f"1. {GREEN}Mode Fleksibel{ENDC} (Pribadi/Uang Saku: Keterangan & Total)")
        print(f"2. {PURPLE}Mode Detail{ENDC} (Bisnis/Usaha: Harga Satuan & Jumlah Barang)")

        pilihan = input(f"{BOLD}{BLUE}Masukkan pilihan (1/2):{ENDC} ")

        if pilihan == '1':
            MODE_PENCATATAN = 'FLEKSIBEL'
            print(f"\n✅ Anda memilih {BOLD}{GREEN}Mode Fleksibel (Pribadi/Uang Saku).{ENDC}")
            break
        elif pilihan == '2':
            MODE_PENCATATAN = 'DETAIL'
            print(f"\n✅ Anda memilih {BOLD}{PURPLE}Mode Detail (Bisnis/Usaha).{ENDC}")
            break
        else:
            print(f"Pilihan tidak valid. Harap masukkan '1' atau '2'.")

    print("-" * 50)


# --- 2. FUNGSI PENGATURAN PARAMETER AWAL ---
def atur_parameter():
    """Meminta pengguna mengatur saldo awal dan aturan diskon."""
    global saldo_kas, MIN_PEMBELIAN_DISKON, PROMO_DISKON_PERSEN

    print("\n" + "💰" * 15)
    print(f"{BOLD}    PENGATURAN KEUANGAN AWAL{ENDC}")
    print("💰" * 15)

    # 1. Saldo Awal
    while True:
        try:
            saldo_kas = int(input(f"{BOLD}{GREEN}Masukkan Saldo Awal Kas (Rp):{ENDC} "))
            if saldo_kas >= 0:
                break
            else:
                print("Saldo awal harus angka positif.")
        except ValueError:
            print("Input tidak valid. Harap masukkan angka.")

    # Pengaturan Diskon hanya relevan jika mode DETAIL dipilih
    if MODE_PENCATATAN == 'DETAIL':
        print(f"\n{BOLD}{PURPLE}--- PENGATURAN DISKON (Mode Detail) ---{ENDC}")
        # 2. Minimal Belanja untuk Diskon
        while True:
            try:
                MIN_PEMBELIAN_DISKON = int(input(f"{BOLD}{PURPLE}Masukkan Minimal Belanja untuk Diskon (Rp):{ENDC} "))
                if MIN_PEMBELIAN_DISKON >= 0:
                    break
                else:
                    print("Batas minimal harus angka positif.")
            except ValueError:
                print("Input tidak valid. Harap masukkan angka.")

        # 3. Total Diskon
        while True:
            try:
                diskon_str = input(f"{BOLD}{PURPLE}Masukkan Total Diskon (%):{ENDC} ")
                diskon = float(diskon_str)
                if 0 <= diskon <= 100:
                    PROMO_DISKON_PERSEN = diskon / 100
                    break
                else:
                    print("Persentase diskon harus antara 0 hingga 100.")
            except ValueError:
                print("Input tidak valid. Harap masukkan angka.")
    else:
        # Atur diskon ke nol untuk mode Fleksibel
        MIN_PEMBELIAN_DISKON = 0
        PROMO_DISKON_PERSEN = 0.0

    print(f"\n✅ {BOLD}Pengaturan berhasil disimpan.{ENDC}")
    print(f"{BOLD}Saldo Awal: {GREEN}Rp {saldo_kas:,.0f}{ENDC}")
    # === PERBAIKAN BUG TYPO (MODE_PENCATAN -> MODE_PENCATATAN) ===
    if MODE_PENCATATAN == 'DETAIL':
        print(f"{BOLD}Minimal Belanja: {PURPLE}Rp {MIN_PEMBELIAN_DISKON:,.0f}{ENDC} | Diskon: {PURPLE}{int(PROMO_DISKON_PERSEN * 100)}%{ENDC}")
    print("-" * 40)

# --- 3. FUNGSI LOGIKA INTI PENCATATAN JURNAL ---
def catat_ke_jurnal(deskripsi, debit, kredit, items_list=None, diskon_diberikan=0):
    """
    Fungsi helper untuk mencatat transaksi ke jurnal, update saldo, dan mencatat tanggal.
    """
    global saldo_kas

    if kredit > 0:
        saldo_kas += kredit
    if debit > 0:
        saldo_kas -= debit

    # Ambil TANGGAL SAAT INI
    # === PERUBAHAN DARI SEBELUMNYA: Format tanggal diubah ===
    tanggal_hari_ini = datetime.now().strftime("%m/%d/%y")

    jurnal_transaksi.append({
        'Tanggal': tanggal_hari_ini,
        'Deskripsi': deskripsi,
        'Debit (Keluar)': debit,
        'Kredit (Masuk)': kredit,
        'Saldo_Akhir': saldo_kas,
        'Items': items_list,
        'Diskon': diskon_diberikan
    })

    warna_notif = GREEN if kredit > 0 else RED
    print(f"✅ Transaksi '{deskripsi}' {BOLD}{warna_notif}berhasil dicatat.{ENDC}")
    print(f"{BOLD}Saldo Kas Terbaru: {YELLOW}Rp {saldo_kas:,.0f}{ENDC}")

# --- 4. FUNGSI PENGELUARAN ---
def input_pengeluaran():
    """Mencatat Pengeluaran, menyesuaikan alur input berdasarkan MODE_PENCATATAN."""

    items_list = []
    total_pengeluaran = 0
    deskripsi_jurnal = ""

    if MODE_PENCATATAN == 'FLEKSIBEL':
        # --- Mode Fleksibel (Pribadi/Uang Saku) ---
        print(f"\n--- {BOLD}{RED}💸 CATAT PENGELUARAN (BIAYA/JAJAN){ENDC} ---")

        while True: # Loop untuk menambah item
            try:
                deskripsi = input(f"{RED}    Keterangan Pengeluaran (Contoh: Jajan Sangu, Beli Pulpen):{ENDC} ")
                if not deskripsi:
                    print("Keterangan tidak boleh kosong.")
                    continue

                total_item = int(input(f"{RED}    Total Nilai Uang yang Dikeluarkan (Rp):{ENDC} "))

                if total_item <= 0:
                    print("Nilai pengeluaran harus positif.")
                    continue

                items_list.append({
                    'nama': deskripsi,
                    'qty': 1,
                    'harga': total_item,
                    'subtotal': total_item
                })
                total_pengeluaran += total_item
                print(f"    (Subtotal item: {BOLD}{RED}Rp {total_item:,.0f}{ENDC})")

                # === PERMINTAAN 1: Tambah Opsi y/t di Mode Fleksibel ===
                while True:
                    tambah_lagi = input(f"{RED}    Tambah item lain? (y/t):{ENDC} ").lower()
                    if tambah_lagi in ('y', 't'):
                        break
                    else:
                        print("Input tidak valid. Harap masukkan 'y' (ya) atau 't' (tidak).")

                if tambah_lagi == 't':
                    break # Keluar dari loop utama penambahan item

            except ValueError:
                print("    Input tidak valid. Harap masukkan angka untuk nilai uang.")

        if total_pengeluaran == 0:
            print("Transaksi pembelian dibatalkan (tidak ada item).")
            return

        print("-" * 30)
        print(f"    {BOLD}{RED}TOTAL PENGELUARAN : Rp {total_pengeluaran:,.0f}{ENDC}")
        print("-" * 30)

        if total_pengeluaran > saldo_kas:
            print(f"⚠ {RED}{BOLD}PERINGATAN: Saldo kas tidak mencukupi (Saldo: {YELLOW}Rp {saldo_kas:,.0f}{ENDC})")

        deskripsi_jurnal = f"Pengeluaran ({len(items_list)} item)"

    else:
        # --- Mode Detail (Perusahaan/Bisnis) ---
        print(f"\n--- {BOLD}{RED}💸 CATAT PEMBELIAN BARANG (DETAIL){ENDC} ---")

        while True:
            try:
                nama_barang = input(f"{RED}     Barang yang di beli:{ENDC} ")

                if not nama_barang:
                    print("Nama barang tidak boleh kosong.")
                    continue

                harga_satuan = int(input(f"{RED}    Harga Satuan '{nama_barang}' (Rp):{ENDC} "))
                jumlah_barang = int(input(f"{RED}    Jumlah Barang '{nama_barang}' (unit):{ENDC} "))

                if harga_satuan <= 0 or jumlah_barang <= 0:
                    print("Harga dan jumlah harus positif.")
                    continue

                subtotal = harga_satuan * jumlah_barang

                items_list.append({
                    'nama': nama_barang,
                    'harga': harga_satuan,
                    'qty': jumlah_barang,
                    'subtotal': subtotal
                })
                total_pengeluaran += subtotal
                print(f"    (Subtotal: {jumlah_barang} x Rp {harga_satuan:,.0f} = {BOLD}{RED}Rp {subtotal:,.0f}{ENDC})")

                while True:
                    tambah_lagi = input(f"{RED}    Tambah barang/biaya lain? (y/t):{ENDC} ").lower()
                    if tambah_lagi in ('y', 't'):
                        break
                    else:
                        print("Input tidak valid. Harap masukkan 'y' (ya) atau 't' (tidak).")

                if tambah_lagi == 't':
                    break

            except ValueError:
                print("    Input tidak valid. Harap masukkan angka untuk harga dan jumlah.")

        if total_pengeluaran == 0:
            print("Transaksi pembelian dibatalkan (tidak ada item).")
            return

        print(f"\n--- {RED}Rincian Pembelian{ENDC} ---")
        print(f"    {BOLD}{RED}TOTAL PENGELUARAN : Rp {total_pengeluaran:,.0f}{ENDC}")
        print("-" * 30)

        if total_pengeluaran > saldo_kas:
            print(f"⚠ {RED}{BOLD}PERINGATAN: Saldo kas tidak mencukupi (Saldo: {YELLOW}Rp {saldo_kas:,.0f}{ENDC})")

        deskripsi_jurnal = f"Pembelian ({len(items_list)} item)"

    # Pencatatan akhir (dipanggil sekali untuk kedua mode)
    catat_ke_jurnal(deskripsi_jurnal, total_pengeluaran, 0, items_list=items_list)


# --- 5. FUNGSI PEMASUKAN ---
def input_pemasukan():
    """Mencatat Pemasukan, menyesuaikan alur input berdasarkan MODE_PENCATATAN."""

    items_list = []
    total_kotor = 0
    deskripsi_jurnal = ""
    total_bersih = 0
    diskon_diterima = 0

    if MODE_PENCATATAN == 'FLEKSIBEL':
        # --- Mode Fleksibel (Pribadi/Uang Saku) ---
        print(f"\n--- {BOLD}{GREEN}💰 CATAT PEMASUKAN (SANGU/HASIL JUAL){ENDC} ---")

        while True: # Loop untuk menambah item
            try:
                deskripsi = input(f"{GREEN}    Keterangan Pemasukan (Contoh: Uang Saku Harian, Transfer Mama):{ENDC} ")
                if not deskripsi:
                    print("Keterangan tidak boleh kosong.")
                    continue

                total_item = int(input(f"{GREEN}    Total Nilai Uang yang Diterima (Rp):{ENDC} "))

                if total_item <= 0:
                    print("Nilai pemasukan harus positif.")
                    continue

                items_list.append({
                    'nama': deskripsi,
                    'qty': 1,
                    'harga': total_item,
                    'subtotal': total_item
                })
                total_kotor += total_item
                print(f"    (Subtotal item: {BOLD}{GREEN}Rp {total_item:,.0f}{ENDC})")

                # === PERMINTAAN 1: Tambah Opsi y/t di Mode Fleksibel ===
                while True:
                    tambah_lagi = input(f"{GREEN}    Tambah item lain? (y/t):{ENDC} ").lower()
                    if tambah_lagi in ('y', 't'):
                        break
                    else:
                        print("Input tidak valid. Harap masukkan 'y' (ya) atau 't' (tidak).")

                if tambah_lagi == 't':
                    break # Keluar dari loop utama penambahan item

            except ValueError:
                print("    Input tidak valid. Harap masukkan angka untuk nilai uang.")

        if total_kotor == 0:
            print("Transaksi pemasukan dibatalkan (tidak ada item).")
            return

        # Karena mode fleksibel, tidak ada diskon
        total_bersih = total_kotor

        print(f"\n--- {GREEN}Rincian Pemasukan{ENDC} ---")
        print(f"    {BOLD}TOTAL BERSIH (Masuk Kas): {GREEN}Rp {total_bersih:,.0f}{ENDC}")
        print("-" * 30)

        deskripsi_jurnal = f"Pemasukan ({len(items_list)} item)"

    else:
        # --- Mode Detail (Perusahaan/Bisnis) ---
        print(f"\n--- {BOLD}{GREEN}💰 CATAT PENJUALAN BARANG (DETAIL){ENDC} ---")

        while True:
            try:
                nama_barang = input(f"{GREEN}    Nama Barang yang Dijual:{ENDC} ")
                if not nama_barang:
                    print("Nama barang tidak boleh kosong.")
                    continue

                harga_satuan = int(input(f"{GREEN}    Harga Satuan '{nama_barang}' (Rp):{ENDC} "))
                jumlah_barang = int(input(f"{GREEN}    Jumlah Barang '{nama_barang}' (unit):{ENDC} "))

                if harga_satuan <= 0 or jumlah_barang <= 0:
                    print("Harga dan jumlah barang harus positif.")
                    continue

                subtotal = harga_satuan * jumlah_barang
                items_list.append({
                    'nama': nama_barang,
                    'harga': harga_satuan,
                    'qty': jumlah_barang,
                    'subtotal': subtotal
                })
                total_kotor += subtotal
                print(f"    (Subtotal: {jumlah_barang} x Rp {harga_satuan:,.0f} = {BOLD}{GREEN}Rp {subtotal:,.0f}{ENDC})")

                while True:
                    tambah_lagi = input(f"{GREEN}    Tambah barang lain? (y/t):{ENDC} ").lower()
                    if tambah_lagi in ('y', 't'):
                        break
                    else:
                        print("Input tidak valid. Harap masukkan 'y' (ya) atau 't' (tidak).")

                if tambah_lagi == 't':
                    break

            except ValueError:
                print("    Input tidak valid. Harap masukkan angka untuk harga dan jumlah barang.")

        if total_kotor == 0:
            print("Transaksi penjualan dibatalkan (tidak ada item).")
            return

        # --- Hitung Diskon (Hanya Mode DETAIL) ---
        persen_tampil = int(PROMO_DISKON_PERSEN * 100)

        if total_kotor >= MIN_PEMBELIAN_DISKON and PROMO_DISKON_PERSEN > 0:
            diskon_diterima = total_kotor * PROMO_DISKON_PERSEN
            keterangan_promo = f"Diskon Berlaku: {persen_tampil}% (Min. Rp {MIN_PEMBELIAN_DISKON:,.0f})"
            print(f"🎉 {BOLD}{PURPLE}Selamat! Mendapat diskon {persen_tampil}% (Rp {diskon_diterima:,.0f}){ENDC}")
        else:
            if PROMO_DISKON_PERSEN > 0:
                keterangan_promo = f"Diskon TIDAK BERLAKU (Min. Rp {MIN_PEMBELIAN_DISKON:,.0f})"
            else:
                keterangan_promo = "Tidak Ada Diskon Aktif (0%)"

        total_bersih = total_kotor - diskon_diterima

        # --- Tampilkan Rincian Penjualan ---
        print(f"\n--- {GREEN}Rincian Penjualan{ENDC} ---")
        print(f"    Total Kotor: {GREEN}Rp {total_kotor:,.0f}{ENDC}")
        print(f"    Promo ({keterangan_promo}): {RED}-Rp {diskon_diterima:,.0f}{ENDC}")
        print(f"    {BOLD}TOTAL BERSIH (Masuk Kas): {GREEN}Rp {total_bersih:,.0f}{ENDC}")
        print("-" * 30)

        deskripsi_jurnal = f"Penjualan ({len(items_list)} item)"

    # Pencatatan akhir (dipanggil sekali untuk kedua mode)
    catat_ke_jurnal(deskripsi_jurnal, 0, total_bersih, items_list=items_list, diskon_diberikan=diskon_diterima)

# --- 6. FUNGSI LAPORAN AKHIR (REVISI BESAR UNTUK TABEL DINAMIS) ---
def tampilkan_laporan_jurnal():
    """
    Menampilkan seluruh riwayat transaksi dengan format tabel dinamis yang rapi
    dan menggunakan karakter standar (+-|) agar lurus di semua terminal.
    """

    # === PERUBAHAN YANG DIMINTA: Judul Laporan ===
    print(f"\n{BOLD}{BLUE}📋 LAPORAN ARUS KAS{ENDC}")

    # Hitung Saldo Awal Sesi
    saldo_awal_ref = 0
    if not jurnal_transaksi:
        saldo_awal_ref = saldo_kas
    else:
        trx_pertama = jurnal_transaksi[0]
        saldo_awal_ref = trx_pertama['Saldo_Akhir'] - trx_pertama['Kredit (Masuk)'] + trx_pertama['Debit (Keluar)']

    print(f"{BOLD}{BLUE}SALDO AWAL SESI: {YELLOW}Rp {saldo_awal_ref:,.0f}{ENDC}")

    if not jurnal_transaksi:
        print(f"{BLUE}Belum ada transaksi yang dicatat.{ENDC}")
        print(f"{BOLD}{BLUE}SALDO KAS AKHIR SAAT INI: {YELLOW}Rp {saldo_kas:,.0f}{ENDC}")
        return

    # --- 1. PERSIAPAN DATA & PENGUKURAN (PASS 1) ---
    h_tgl = "Tanggal"
    h_desk = "Keterangan"
    h_debit = "Debit (Keluar)"
    h_kredit = "Kredit (Masuk)"
    # === PERMINTAAN 2: Ubah "Saldo Akhir" menjadi "Saldo" ===
    h_saldo = "Saldo"

    # Lebar minimum adalah panjang header
    w_tgl = len(h_tgl)
    w_desk = len(h_desk)
    w_debit = len(h_debit)
    w_kredit = len(h_kredit)
    w_saldo = len(h_saldo)

    processed_data = []

    for entry in jurnal_transaksi:
        # Siapkan data teks (plain) untuk pengukuran
        tgl_str = entry['Tanggal']
        desk_str = entry['Deskripsi']
        debit_str = f"Rp {entry['Debit (Keluar)']:,.0f}" if entry['Debit (Keluar)'] > 0 else "-"
        kredit_str = f"Rp {entry['Kredit (Masuk)']:,.0f}" if entry['Kredit (Masuk)'] > 0 else "-"
        saldo_str = f"Rp {entry['Saldo_Akhir']:,.0f}"

        entry_data = {
            'tgl': tgl_str,
            'desk': desk_str,
            'debit': debit_str,
            'kredit': kredit_str,
            'saldo': saldo_str,
            'sub_items': [],
            'diskon_plain': "",
            'diskon_color': ""
        }

        # Ukur lebar data utama
        w_tgl = max(w_tgl, len(tgl_str))
        w_desk = max(w_desk, len(desk_str))
        w_debit = max(w_debit, len(debit_str))
        w_kredit = max(w_kredit, len(kredit_str))
        w_saldo = max(w_saldo, len(saldo_str))

        # Ukur sub-item (jika ada)
        # === MODIFIKASI: Tampilkan rincian di mode FLEKSIBEL jika lebih dari 1 item ===
        if 'Items' in entry and entry['Items'] is not None and len(entry['Items']) > 1:
            for item in entry['Items']:
                if MODE_PENCATATAN == 'DETAIL':
                    rincian_plain = f"  └─ {item['nama']} ({item['qty']} @ Rp {item['harga']:,.0f}) = Rp {item['subtotal']:,.0f}"
                else: # Mode Fleksibel
                    rincian_plain = f"  └─ {item['nama']}: Rp {item['subtotal']:,.0f}"
                entry_data['sub_items'].append(rincian_plain)
                w_desk = max(w_desk, len(rincian_plain)) # Perlebar kolom deskripsi

        # Ukur diskon (jika ada)
        if 'Diskon' in entry and entry['Diskon'] > 0:
            diskon_val = entry['Diskon']
            diskon_plain = f"  └─ Diskon Penjualan: -Rp {diskon_val:,.0f}"
            diskon_color = f"  └─ {BOLD}Diskon Penjualan:{ENDC} {RED}-Rp {diskon_val:,.0f}{ENDC}"

            entry_data['diskon_plain'] = diskon_plain
            entry_data['diskon_color'] = diskon_color
            w_desk = max(w_desk, len(diskon_plain)) # Perlebar kolom deskripsi

        processed_data.append(entry_data)

    # Tambah padding
    w_tgl += 2
    w_desk += 2
    w_debit += 2
    w_kredit += 2
    w_saldo += 2

    # --- 2. PERSIAPAN KARAKTER TABEL (STANDAR) ---
    L_HORIZ = "-"
    L_VERT = "|"
    T_CROSS = "+"

    # Buat string garis (contoh: +----------+---------------+...)
    border_line = f"{BLUE}{T_CROSS}" + (L_HORIZ * w_tgl) + T_CROSS + (L_HORIZ * w_desk) + T_CROSS + (L_HORIZ * w_debit) + T_CROSS + (L_HORIZ * w_kredit) + T_CROSS + (L_HORIZ * w_saldo) + f"{T_CROSS}{ENDC}"

    total_width_plain = w_tgl + w_desk + w_debit + w_kredit + w_saldo + 6
    # Menggunakan '=' sebagai garis ganda
    double_line_full = f"{BOLD}{BLUE}{'=' * total_width_plain}{ENDC}"

    # --- 3. CETAK TABEL (PASS 2) ---

    # Cetak Header
    print(border_line)
    header_line = f"{BLUE}{L_VERT}{ENDC}" + \
                  f"{BOLD}{BLUE}{h_tgl.center(w_tgl)}{ENDC}" + f"{BLUE}{L_VERT}{ENDC}" + \
                  f"{BOLD}{BLUE}{h_desk.ljust(w_desk - 1)} {ENDC}" + f"{BLUE}{L_VERT}{ENDC}" + \
                  f"{BOLD}{BLUE}{h_debit.center(w_debit)}{ENDC}" + f"{BLUE}{L_VERT}{ENDC}" + \
                  f"{BOLD}{BLUE}{h_kredit.center(w_kredit)}{ENDC}" + f"{BLUE}{L_VERT}{ENDC}" + \
                  f"{BOLD}{BLUE}{h_saldo.center(w_saldo)}{ENDC}" + f"{BLUE}{L_VERT}{ENDC}"
    print(header_line)
    print(border_line) # Garis pemisah header

    # Cetak Data Rows
    for entry in processed_data:
        # Format string dengan padding dan warna
        tgl_print = f" {entry['tgl'].ljust(w_tgl - 2)} "
        desk_print = f" {entry['desk'].ljust(w_desk - 2)} "

        debit_plain = entry['debit'].rjust(w_debit - 2)
        debit_print = f" {BOLD}{RED}{debit_plain}{ENDC} " if entry['debit'] != '-' else f" {debit_plain} "

        kredit_plain = entry['kredit'].rjust(w_kredit - 2)
        kredit_print = f" {BOLD}{GREEN}{kredit_plain}{ENDC} " if entry['kredit'] != '-' else f" {kredit_plain} "

        saldo_plain = entry['saldo'].rjust(w_saldo - 2)
        saldo_print = f" {BOLD}{YELLOW}{saldo_plain}{ENDC} "

        # Cetak baris utama
        row_line = f"{BLUE}{L_VERT}{ENDC}" + \
                   tgl_print + f"{BLUE}{L_VERT}{ENDC}" + \
                   desk_print + f"{BLUE}{L_VERT}{ENDC}" + \
                   debit_print + f"{BLUE}{L_VERT}{ENDC}" + \
                   kredit_print + f"{BLUE}{L_VERT}{ENDC}" + \
                   saldo_print + f"{BLUE}{L_VERT}{ENDC}"
        print(row_line)

        # Cetak sub-item
        for item_plain in entry['sub_items']:
            # Terapkan warna biru untuk sub-item
            item_print = f"{BLUE} {item_plain.ljust(w_desk - 2)} {ENDC}"
            item_line = f"{BLUE}{L_VERT}{ENDC}" + \
                        f"{' ' * w_tgl}" + f"{BLUE}{L_VERT}{ENDC}" + \
                        item_print + f"{BLUE}{L_VERT}{ENDC}" + \
                        f"{' ' * w_debit}" + f"{BLUE}{L_VERT}{ENDC}" + \
                        f"{' ' * w_kredit}" + f"{BLUE}{L_VERT}{ENDC}" + \
                        f"{' ' * w_saldo}" + f"{BLUE}{L_VERT}{ENDC}"
            print(item_line)

        # Cetak diskon
        if entry['diskon_color']:
            diskon_plain = entry['diskon_plain']
            diskon_color = entry['diskon_color']
            padding_needed = (w_desk - 2) - len(diskon_plain)
            diskon_print = f"{BLUE} {diskon_color}{' ' * padding_needed} {ENDC}"

            diskon_line = f"{BLUE}{L_VERT}{ENDC}" + \
                          f"{' ' * w_tgl}" + f"{BLUE}{L_VERT}{ENDC}" + \
                          diskon_print + f"{BLUE}{L_VERT}{ENDC}" + \
                          f"{' ' * w_debit}" + f"{BLUE}{L_VERT}{ENDC}" + \
                          f"{' ' * w_kredit}" + f"{BLUE}{L_VERT}{ENDC}" + \
                          f"{' ' * w_saldo}" + f"{BLUE}{L_VERT}{ENDC}"
            print(diskon_line)

    # Cetak Footer
    print(border_line)

    # Cetak Total di luar tabel
    label_str = f"{BOLD}{BLUE}SALDO KAS AKHIR SAAT INI:{ENDC}"
    saldo_str = f"{BOLD}{YELLOW}Rp {saldo_kas:,.0f}{ENDC}"

    # Hitung panjang teks non-ANSI
    label_plain_len = len(strip_ansi_codes(label_str))
    saldo_plain_len = len(strip_ansi_codes(saldo_str))

    padding_needed = total_width_plain - label_plain_len - saldo_plain_len

    print(label_str + (" " * padding_needed) + saldo_str)
    print(double_line_full)


# --- 7. FUNGSI UNDUH LAPORAN (DIHAPUS DARI MENU, NAMUN FUNGSI INI DITINGGALKAN JIKA DIPERLUKAN KEMBALI) ---
# ... (Fungsi unduh CSV tidak diubah) ...


# --- 8. ALUR UTAMA PROGRAM ---
def main():
    pilih_mode_pencatatan() # Panggil fungsi pemilihan mode di awal
    atur_parameter()

    # Menyesuaikan label menu berdasarkan mode yang dipilih
    if MODE_PENCATATAN == 'FLEKSIBEL':
        label_masuk = "Catat Pemasukan (Uang Saku/Jual) 📈"
        label_keluar = "Catat Pengeluaran (Jajan/Biaya) 📉"
    else:
        label_masuk = "Catat Penjualan Barang (Pemasukan) 📈"
        label_keluar = "Catat Pembelian Barang (Pengeluaran) 📉"

    while True:
        print(f"\n--- {BOLD}{BLUE}MENU TRANSAKSI KAS ({MODE_PENCATATAN}){ENDC} ---")

        # Opsi menu disesuaikan
        print(f"{BOLD}{GREEN}1. {label_masuk}{ENDC}")
        print(f"{BOLD}{RED}2. {label_keluar}{ENDC}")
        print(f"{BOLD}{BLUE}3. Tampilkan Laporan Jurnal 📋{ENDC}")
        print(f"{BOLD}{PURPLE}4. Keluar Program 🚪{ENDC}")

        pilihan = input(f"{BOLD}{PURPLE}Pilih menu (1/2/3/4):{ENDC} ")

        if pilihan == '1':
            input_pemasukan()
        elif pilihan == '2':
            input_pengeluaran()
        elif pilihan == '3':
            tampilkan_laporan_jurnal()
        elif pilihan == '4':
            print(f"\n{BOLD}{PURPLE}Terima kasih telah menggunakan program akuntansi sederhana ini. 👋{ENDC}")
            break
        else:
            print("Pilihan tidak valid. Silakan pilih 1, 2, 3, atau 4.")

# Menjalankan program utama
if __name__ == "__main__":
    main()