import sqlite3
import datetime
import random
import string

# === Setup Database ===
def init_db():
    conn = sqlite3.connect("perpustakaan.db")
    cursor = conn.cursor()

    # Tabel kartu perpustakaan (menggantikan users)
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS kartu_perpustakaan (
                                                                     id INTEGER PRIMARY KEY AUTOINCREMENT,
                                                                     nomor_kartu TEXT UNIQUE,
                                                                     nama_lengkap TEXT,
                                                                     alamat TEXT,
                                                                     no_hp TEXT,
                                                                     tanggal_daftar TEXT,
                                                                     status TEXT DEFAULT 'aktif'
                   )
                   """)

    # Tabel buku
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS books (
                                                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                                                        kode_buku TEXT UNIQUE,
                                                        judul TEXT,
                                                        pengarang TEXT,
                                                        penerbit TEXT,
                                                        tahun_terbit INTEGER,
                                                        kategori TEXT,
                                                        stok_total INTEGER,
                                                        stok_tersedia INTEGER,
                                                        status TEXT DEFAULT 'tersedia'
                   )
                   """)

    # Tabel peminjaman
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS peminjaman (
                                                             id INTEGER PRIMARY KEY AUTOINCREMENT,
                                                             kode_buku TEXT,
                                                             nomor_kartu TEXT,
                                                             tanggal_pinjam TEXT,
                                                             tanggal_kembali_rencana TEXT,
                                                             tanggal_kembali_aktual TEXT,
                                                             status TEXT DEFAULT 'dipinjam',
                                                             denda INTEGER DEFAULT 0,
                                                             created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                                                             FOREIGN KEY (kode_buku) REFERENCES books (kode_buku),
                       FOREIGN KEY (nomor_kartu) REFERENCES kartu_perpustakaan (nomor_kartu)
                       )
                   """)

    # Tambahkan buku contoh
    sample_books = [
        ("BK001", "Pemrograman Python", "John Doe", "Informatika Press", 2023, "Teknologi", 5, 5),
        ("BK002", "Basis Data", "Jane Smith", "Komputer Media", 2022, "Teknologi", 3, 3),
        ("BK003", "Algoritma dan Struktur Data", "Bob Wilson", "Tech Books", 2023, "Teknologi", 4, 4),
        ("BK004", "Jaringan Komputer", "Alice Brown", "Network Pro", 2021, "Teknologi", 3, 3),
        ("BK005", "Matematika Diskrit", "David Lee", "Math Publisher", 2022, "Matematika", 6, 6),
        ("BK006", "Statistika", "Emma Davis", "Stats Books", 2023, "Matematika", 4, 4),
        ("BK007", "Fisika Dasar", "Michael Johnson", "Science Press", 2021, "Sains", 5, 5),
        ("BK008", "Kimia Organik", "Sarah Wilson", "Chem Books", 2022, "Sains", 3, 3)
    ]

    for book in sample_books:
        cursor.execute("SELECT * FROM books WHERE kode_buku=?", (book[0],))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO books (kode_buku, judul, pengarang, penerbit, tahun_terbit, kategori, stok_total, stok_tersedia) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", book)

    conn.commit()
    conn.close()

# === Generate Nomor Kartu ===
def generate_nomor_kartu():
    """Generate nomor kartu unik format: KP + 6 digit angka"""
    conn = sqlite3.connect("perpustakaan.db")
    cursor = conn.cursor()

    while True:
        nomor = "KP" + "".join(random.choices(string.digits, k=6))
        cursor.execute("SELECT * FROM kartu_perpustakaan WHERE nomor_kartu=?", (nomor,))
        if not cursor.fetchone():
            conn.close()
            return nomor

# === Daftar Kartu Perpustakaan ===
def daftar_kartu_perpustakaan():
    print("\n=== Daftar Kartu Perpustakaan ===")
    nama_lengkap = input("Nama Lengkap: ").strip()
    if not nama_lengkap:
        print("❌ Nama tidak boleh kosong")
        return

    alamat = input("Alamat: ").strip()
    no_hp = input("No. HP: ").strip()

    if not alamat or not no_hp:
        print("❌ Alamat dan No. HP tidak boleh kosong")
        return

    nomor_kartu = generate_nomor_kartu()
    tanggal_daftar = datetime.date.today().strftime('%Y-%m-%d')

    conn = sqlite3.connect("perpustakaan.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO kartu_perpustakaan (nomor_kartu, nama_lengkap, alamat, no_hp, tanggal_daftar) VALUES (?, ?, ?, ?, ?)",
                   (nomor_kartu, nama_lengkap, alamat, no_hp, tanggal_daftar))
    conn.commit()
    conn.close()

    print("✅ Kartu perpustakaan berhasil dibuat!")
    print(f"📄 Nomor Kartu: {nomor_kartu}")
    print(f"👤 Nama: {nama_lengkap}")
    print(f"📅 Tanggal Daftar: {tanggal_daftar}")
    print("\nSimpan nomor kartu Anda dengan baik!")

# === Cek Kartu Perpustakaan ===
def cek_kartu(nomor_kartu):
    conn = sqlite3.connect("perpustakaan.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM kartu_perpustakaan WHERE nomor_kartu=? AND status='aktif'", (nomor_kartu,))
    kartu = cursor.fetchone()
    conn.close()

    if kartu:
        return {"nomor_kartu": kartu[1], "nama_lengkap": kartu[2], "alamat": kartu[3], "no_hp": kartu[4], "tanggal_daftar": kartu[5]}
    else:
        return None

# === 1. Mencari Buku ===
def cari_buku():
    print("\n=== Cari Buku ===")
    print("1. Cari berdasarkan judul")
    print("2. Cari berdasarkan pengarang")
    print("3. Cari berdasarkan kategori")
    print("4. Lihat semua buku")

    pilihan = input("Pilih jenis pencarian: ").strip()

    conn = sqlite3.connect("perpustakaan.db")
    cursor = conn.cursor()

    if pilihan == "1":
        keyword = input("Masukkan judul buku: ").strip()
        cursor.execute("SELECT * FROM books WHERE judul LIKE ? ORDER BY judul", (f"%{keyword}%",))
    elif pilihan == "2":
        keyword = input("Masukkan nama pengarang: ").strip()
        cursor.execute("SELECT * FROM books WHERE pengarang LIKE ? ORDER BY pengarang", (f"%{keyword}%",))
    elif pilihan == "3":
        keyword = input("Masukkan kategori: ").strip()
        cursor.execute("SELECT * FROM books WHERE kategori LIKE ? ORDER BY judul", (f"%{keyword}%",))
    elif pilihan == "4":
        cursor.execute("SELECT * FROM books ORDER BY kategori, judul")
    else:
        print("❌ Pilihan tidak valid")
        conn.close()
        return

    books = cursor.fetchall()
    conn.close()

    if not books:
        print("❌ Tidak ada buku yang ditemukan")
        return

    print("\n" + "="*110)
    print("HASIL PENCARIAN BUKU")
    print("="*110)
    print(f"{'Kode':<8} {'Judul':<35} {'Pengarang':<20} {'Penerbit':<15} {'Tahun':<6} {'Kategori':<12} {'Stok':<8}")
    print("-"*110)

    for book in books:
        status_icon = "✅" if book[8] > 0 else "❌"
        print(f"{book[1]:<8} {book[2][:34]:<35} {book[3][:19]:<20} {book[4][:14]:<15} {book[5]:<6} {book[6]:<12} {status_icon}{book[8]}/{book[7]}")

# === 2. Menambahkan Buku ===
def tambah_buku():
    print("\n=== Tambah Buku Baru ===")

    kode_buku = input("Kode Buku (contoh: BK009): ").strip().upper()
    if not kode_buku:
        print("❌ Kode buku tidak boleh kosong")
        return

    # Cek apakah kode buku sudah ada
    conn = sqlite3.connect("perpustakaan.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE kode_buku=?", (kode_buku,))
    if cursor.fetchone():
        print("❌ Kode buku sudah digunakan")
        conn.close()
        return

    judul = input("Judul Buku: ").strip()
    pengarang = input("Pengarang: ").strip()
    penerbit = input("Penerbit: ").strip()

    try:
        tahun_terbit = int(input("Tahun Terbit: ").strip())
        if tahun_terbit < 1900 or tahun_terbit > datetime.date.today().year:
            print("❌ Tahun terbit tidak valid")
            conn.close()
            return
    except ValueError:
        print("❌ Tahun terbit harus berupa angka")
        conn.close()
        return

    kategori = input("Kategori: ").strip()

    try:
        stok_total = int(input("Jumlah Stok: ").strip())
        if stok_total <= 0:
            print("❌ Stok harus lebih dari 0")
            conn.close()
            return
    except ValueError:
        print("❌ Stok harus berupa angka")
        conn.close()
        return

    # Simpan buku baru
    cursor.execute("""
                   INSERT INTO books (kode_buku, judul, pengarang, penerbit, tahun_terbit, kategori, stok_total, stok_tersedia)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                   """, (kode_buku, judul, pengarang, penerbit, tahun_terbit, kategori, stok_total, stok_total))

    conn.commit()
    conn.close()

    print("✅ Buku berhasil ditambahkan!")
    print(f"Kode: {kode_buku}")
    print(f"Judul: {judul}")
    print(f"Pengarang: {pengarang}")
    print(f"Stok: {stok_total}")

# === 3. Menghapus Buku ===
def hapus_buku():
    print("\n=== Hapus Buku ===")

    kode_buku = input("Masukkan kode buku yang akan dihapus: ").strip().upper()

    conn = sqlite3.connect("perpustakaan.db")
    cursor = conn.cursor()

    # Cek apakah buku ada
    cursor.execute("SELECT * FROM books WHERE kode_buku=?", (kode_buku,))
    book = cursor.fetchone()

    if not book:
        print("❌ Buku dengan kode tersebut tidak ditemukan")
        conn.close()
        return

    # Cek apakah ada peminjaman aktif untuk buku ini
    cursor.execute("SELECT COUNT(*) FROM peminjaman WHERE kode_buku=? AND status='dipinjam'", (kode_buku,))
    peminjaman_aktif = cursor.fetchone()[0]

    if peminjaman_aktif > 0:
        print(f"❌ Tidak dapat menghapus buku. Masih ada {peminjaman_aktif} peminjaman aktif.")
        conn.close()
        return

    # Tampilkan info buku yang akan dihapus
    print(f"\nBuku yang akan dihapus:")
    print(f"Kode: {book[1]}")
    print(f"Judul: {book[2]}")
    print(f"Pengarang: {book[3]}")

    konfirmasi = input("\nApakah Anda yakin ingin menghapus buku ini? (ya/tidak): ").strip().lower()

    if konfirmasi == "ya" or konfirmasi == "y":
        # Hapus buku (soft delete dengan mengubah status)
        cursor.execute("UPDATE books SET status='dihapus' WHERE kode_buku=?", (kode_buku,))
        conn.commit()
        print("✅ Buku berhasil dihapus!")
    else:
        print("❌ Penghapusan dibatalkan")

    conn.close()

# === 4. Meminjam Buku ===
def pinjam_buku():
    print("\n=== Pinjam Buku ===")

    nomor_kartu = input("Masukkan nomor kartu perpustakaan: ").strip().upper()
    kartu_info = cek_kartu(nomor_kartu)

    if not kartu_info:
        print("❌ Kartu perpustakaan tidak valid atau tidak aktif")
        return

    print(f"✅ Kartu valid - {kartu_info['nama_lengkap']}")

    # Cek jumlah peminjaman aktif
    conn = sqlite3.connect("perpustakaan.db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM peminjaman WHERE nomor_kartu=? AND status='dipinjam'", (nomor_kartu,))
    jumlah_pinjaman = cursor.fetchone()[0]

    if jumlah_pinjaman >= 3:
        print("❌ Anda sudah meminjam 3 buku. Kembalikan dulu sebelum meminjam yang baru.")
        conn.close()
        return

    kode_buku = input("Masukkan kode buku: ").strip().upper()

    # Cek apakah buku ada dan tersedia
    cursor.execute("SELECT * FROM books WHERE kode_buku=? AND status='tersedia'", (kode_buku,))
    book = cursor.fetchone()

    if not book:
        print("❌ Buku dengan kode tersebut tidak ditemukan atau sudah dihapus")
        conn.close()
        return

    if book[8] <= 0:  # stok_tersedia
        print("❌ Buku sedang tidak tersedia (sudah dipinjam semua)")
        conn.close()
        return

    # Cek apakah user sudah meminjam buku yang sama
    cursor.execute("SELECT * FROM peminjaman WHERE kode_buku=? AND nomor_kartu=? AND status='dipinjam'",
                   (kode_buku, nomor_kartu))
    if cursor.fetchone():
        print("❌ Anda sudah meminjam buku ini sebelumnya")
        conn.close()
        return

    # Hitung tanggal kembali (14 hari dari sekarang)
    tanggal_pinjam = datetime.date.today().strftime('%Y-%m-%d')
    tanggal_kembali = (datetime.date.today() + datetime.timedelta(days=14)).strftime('%Y-%m-%d')

    # Simpan peminjaman
    cursor.execute("""
                   INSERT INTO peminjaman (kode_buku, nomor_kartu, tanggal_pinjam, tanggal_kembali_rencana)
                   VALUES (?, ?, ?, ?)
                   """, (kode_buku, nomor_kartu, tanggal_pinjam, tanggal_kembali))

    # Update stok buku
    cursor.execute("UPDATE books SET stok_tersedia = stok_tersedia - 1 WHERE kode_buku=?", (kode_buku,))

    conn.commit()
    conn.close()

    print("✅ Peminjaman berhasil!")
    print(f"📚 Buku: {book[2]} ({book[1]})")
    print(f"👤 Peminjam: {kartu_info['nama_lengkap']}")
    print(f"📅 Tanggal pinjam: {tanggal_pinjam}")
    print(f"📅 Tanggal kembali: {tanggal_kembali}")
    print("⏰ Batas waktu peminjaman: 14 hari")

# === 5. Mengembalikan Buku ===
def kembalikan_buku():
    print("\n=== Kembalikan Buku ===")

    nomor_kartu = input("Masukkan nomor kartu perpustakaan: ").strip().upper()
    kartu_info = cek_kartu(nomor_kartu)

    if not kartu_info:
        print("❌ Kartu perpustakaan tidak valid atau tidak aktif")
        return

    print(f"✅ Kartu valid - {kartu_info['nama_lengkap']}")

    # Tampilkan daftar buku yang dipinjam
    conn = sqlite3.connect("perpustakaan.db")
    cursor = conn.cursor()
    cursor.execute("""
                   SELECT p.id, p.kode_buku, b.judul, p.tanggal_pinjam, p.tanggal_kembali_rencana
                   FROM peminjaman p
                            JOIN books b ON p.kode_buku = b.kode_buku
                   WHERE p.nomor_kartu=? AND p.status='dipinjam'
                   ORDER BY p.tanggal_pinjam
                   """, (nomor_kartu,))

    loans = cursor.fetchall()

    if not loans:
        print("❌ Tidak ada peminjaman aktif untuk kartu ini")
        conn.close()
        return

    print(f"\nBuku yang dipinjam oleh {kartu_info['nama_lengkap']}:")
    print("-" * 80)
    for i, loan in enumerate(loans, 1):
        # Hitung status keterlambatan
        tanggal_kembali = datetime.datetime.strptime(loan[4], '%Y-%m-%d').date()
        today = datetime.date.today()
        terlambat = (today - tanggal_kembali).days if today > tanggal_kembali else 0

        status = f"⚠️ Terlambat {terlambat} hari" if terlambat > 0 else "✅ Masih dalam batas"

        print(f"{i}. ID: {loan[0]} | {loan[1]} - {loan[2][:40]}")
        print(f"   Tgl Pinjam: {loan[3]} | Batas Kembali: {loan[4]} | {status}")
        print("-" * 80)

    try:
        pilihan = int(input("Pilih nomor buku yang akan dikembalikan: ")) - 1
        if 0 <= pilihan < len(loans):
            loan = loans[pilihan]
        else:
            print("❌ Pilihan tidak valid")
            conn.close()
            return
    except ValueError:
        print("❌ Masukkan nomor yang valid")
        conn.close()
        return

    # Hitung denda jika terlambat
    tanggal_kembali_rencana = datetime.datetime.strptime(loan[4], '%Y-%m-%d').date()
    tanggal_kembali_aktual = datetime.date.today()
    terlambat = (tanggal_kembali_aktual - tanggal_kembali_rencana).days
    denda = max(0, terlambat * 2000)  # Rp 2000 per hari keterlambatan

    # Update peminjaman
    cursor.execute("""
                   UPDATE peminjaman
                   SET tanggal_kembali_aktual=?, status='dikembalikan', denda=?
                   WHERE id=?
                   """, (tanggal_kembali_aktual.strftime('%Y-%m-%d'), denda, loan[0]))

    # Update stok buku
    cursor.execute("UPDATE books SET stok_tersedia = stok_tersedia + 1 WHERE kode_buku=?", (loan[1],))

    conn.commit()
    conn.close()

    print("\n✅ Buku berhasil dikembalikan!")
    print(f"📚 Buku: {loan[2]} ({loan[1]})")
    print(f"👤 Peminjam: {kartu_info['nama_lengkap']}")
    print(f"📅 Tanggal kembali: {tanggal_kembali_aktual}")

    if denda > 0:
        print(f"⚠️ Terlambat {terlambat} hari")
        print(f"💰 Denda: Rp {denda:,}")
        print("Silakan bayar denda di bagian administrasi.")
    else:
        print("✅ Dikembalikan tepat waktu! Tidak ada denda.")

# === Lihat Status Peminjaman ===
def lihat_status_peminjaman():
    print("\n=== Status Peminjaman ===")

    nomor_kartu = input("Masukkan nomor kartu perpustakaan: ").strip().upper()
    kartu_info = cek_kartu(nomor_kartu)

    if not kartu_info:
        print("❌ Kartu perpustakaan tidak valid atau tidak aktif")
        return

    conn = sqlite3.connect("perpustakaan.db")
    cursor = conn.cursor()
    cursor.execute("""
                   SELECT p.kode_buku, b.judul, p.tanggal_pinjam, p.tanggal_kembali_rencana, p.status, p.denda
                   FROM peminjaman p
                            JOIN books b ON p.kode_buku = b.kode_buku
                   WHERE p.nomor_kartu=?
                   ORDER BY p.tanggal_pinjam DESC
                   """, (nomor_kartu,))

    loans = cursor.fetchall()
    conn.close()

    if not loans:
        print("❌ Tidak ada riwayat peminjaman")
        return

    print(f"\nRiwayat Peminjaman - {kartu_info['nama_lengkap']}")
    print("="*80)

    today = datetime.date.today()

    for loan in loans:
        print(f"📚 {loan[0]} - {loan[1]}")
        print(f"📅 Tgl Pinjam: {loan[2]} | Batas Kembali: {loan[3]}")

        if loan[4] == 'dipinjam':
            tanggal_kembali = datetime.datetime.strptime(loan[3], '%Y-%m-%d').date()
            terlambat = (today - tanggal_kembali).days if today > tanggal_kembali else 0

            if terlambat > 0:
                denda_saat_ini = terlambat * 2000
                print(f"🔴 Status: TERLAMBAT {terlambat} hari | Denda: Rp {denda_saat_ini:,}")
            else:
                print(f"🟢 Status: DIPINJAM (Masih dalam batas waktu)")
        else:
            print(f"✅ Status: DIKEMBALIKAN")
            if loan[5] > 0:
                print(f"💰 Denda yang dibayar: Rp {loan[5]:,}")

        print("-" * 80)

# === Program Utama ===
def main():
    init_db()

    while True:
        print("\n" + "="*70)
        print("🏛️  SISTEM PERPUSTAKAAN DIGITAL")
        print("="*70)
        print("1. Daftar Kartu Perpustakaan")
        print("2. Cari Buku")
        print("3. Tambah Buku")
        print("4. Hapus Buku")
        print("5. Pinjam Buku")
        print("6. Kembalikan Buku")
        print("7. Lihat Status Peminjaman")
        print("0. Keluar")
        print("-"*70)

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            daftar_kartu_perpustakaan()
        elif pilihan == "2":
            cari_buku()
        elif pilihan == "3":
            tambah_buku()
        elif pilihan == "4":
            hapus_buku()
        elif pilihan == "5":
            pinjam_buku()
        elif pilihan == "6":
            kembalikan_buku()
        elif pilihan == "7":
            lihat_status_peminjaman()
        elif pilihan == "0":
            print("📚 Terima kasih telah menggunakan Sistem Perpustakaan!")
            print("Selamat membaca! 📖✨")
            break
        else:
            print("❌ Pilihan tidak valid, coba lagi!")

if __name__ == "__main__":
    main()