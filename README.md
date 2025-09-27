# 📚 Sistem Perpustakaan Digital

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://python.org)
[![SQLite](https://img.shields.io/badge/database-SQLite-green.svg)](https://sqlite.org)
[![License](https://img.shields.io/badge/license-MIT-orange.svg)](#license)
[![Tests](https://img.shields.io/badge/tests-26%20cases-brightgreen.svg)](#testing)

## 📖 Deskripsi

Sistem Perpustakaan Digital adalah aplikasi manajemen perpustakaan berbasis Python yang memungkinkan pengelolaan buku, kartu anggota, peminjaman, dan pengembalian buku dengan sistem denda otomatis.

### ✨ Fitur Utama

- 🆔 **Manajemen Kartu Perpustakaan** - Daftar kartu dengan nomor unik
- 🔍 **Pencarian Buku** - Cari berdasarkan judul, pengarang, atau kategori
- ➕ **Manajemen Buku** - Tambah dan hapus buku dengan validasi
- 📚 **Sistem Peminjaman** - Pinjam buku dengan batas waktu 14 hari
- 📥 **Sistem Pengembalian** - Kembalikan buku dengan perhitungan denda otomatis
- 💰 **Sistem Denda** - Rp 2.000 per hari keterlambatan
- 🛡️ **Keamanan** - Validasi input dan proteksi SQL injection

## 🚀 Quick Start

### Prerequisites

- Python 3.8 atau lebih tinggi
- SQLite (sudah termasuk dalam Python)

### Instalasi

1. **Clone repository:**
   ```bash
   git clone <repository-url>
   cd sistem-perpustakaan
   ```

2. **Jalankan aplikasi:**
   ```bash
   python perpustakaan.py
   ```

3. **Database akan dibuat otomatis** dengan sample data buku.

## 💻 Cara Penggunaan

### 🏠 Menu Utama

```
🏛️  SISTEM PERPUSTAKAAN DIGITAL
======================================
1. Daftar Kartu Perpustakaan
2. Cari Buku
3. Tambah Buku
4. Hapus Buku
5. Pinjam Buku
6. Kembalikan Buku
7. Lihat Status Peminjaman
0. Keluar
```

### 📋 Panduan Penggunaan

#### 1. Daftar Kartu Perpustakaan
- Input nama lengkap, alamat, dan nomor HP
- Sistem akan generate nomor kartu unik (format: KP + 6 digit)
- Simpan nomor kartu untuk transaksi selanjutnya

#### 2. Cari Buku
- **Berdasarkan judul**: Cari dengan kata kunci judul buku
- **Berdasarkan pengarang**: Cari dengan nama pengarang
- **Berdasarkan kategori**: Filter buku per kategori
- **Lihat semua**: Tampilkan seluruh koleksi buku

#### 3. Tambah Buku
- Input kode buku unik (contoh: BK009)
- Lengkapi informasi: judul, pengarang, penerbit, tahun terbit
- Tentukan kategori dan jumlah stok

#### 4. Hapus Buku
- Masukkan kode buku yang akan dihapus
- Sistem akan cek apakah ada peminjaman aktif
- Konfirmasi penghapusan (soft delete)

#### 5. Pinjam Buku
- Input nomor kartu perpustakaan
- Masukkan kode buku yang ingin dipinjam
- Batas maksimal: **3 buku per kartu**
- Masa peminjaman: **14 hari**

#### 6. Kembalikan Buku
- Input nomor kartu perpustakaan
- Pilih buku dari daftar yang dipinjam
- Sistem hitung denda otomatis jika terlambat

#### 7. Lihat Status Peminjaman
- Input nomor kartu untuk melihat riwayat
- Tampilkan status: dipinjam, terlambat, atau dikembalikan
- Hitung denda real-time untuk yang terlambat

## 📊 Database Schema

### Tabel `kartu_perpustakaan`
| Field | Type | Description |
|-------|------|-------------|
| id | INTEGER | Primary Key |
| nomor_kartu | TEXT | Nomor kartu unik (KP123456) |
| nama_lengkap | TEXT | Nama lengkap anggota |
| alamat | TEXT | Alamat anggota |
| no_hp | TEXT | Nomor HP |
| tanggal_daftar | TEXT | Tanggal pendaftaran |
| status | TEXT | Status kartu (aktif/nonaktif) |

### Tabel `books`
| Field | Type | Description |
|-------|------|-------------|
| id | INTEGER | Primary Key |
| kode_buku | TEXT | Kode buku unik |
| judul | TEXT | Judul buku |
| pengarang | TEXT | Nama pengarang |
| penerbit | TEXT | Nama penerbit |
| tahun_terbit | INTEGER | Tahun terbit |
| kategori | TEXT | Kategori buku |
| stok_total | INTEGER | Total stok |
| stok_tersedia | INTEGER | Stok yang tersedia |
| status | TEXT | Status buku |

### Tabel `peminjaman`
| Field | Type | Description |
|-------|------|-------------|
| id | INTEGER | Primary Key |
| kode_buku | TEXT | Foreign Key ke books |
| nomor_kartu | TEXT | Foreign Key ke kartu_perpustakaan |
| tanggal_pinjam | TEXT | Tanggal peminjaman |
| tanggal_kembali_rencana | TEXT | Tanggal batas pengembalian |
| tanggal_kembali_aktual | TEXT | Tanggal pengembalian aktual |
| status | TEXT | Status peminjaman |
| denda | INTEGER | Jumlah denda (Rupiah) |
| created_at | TIMESTAMP | Waktu pembuatan record |

## 📚 Sample Data

Sistem dilengkapi dengan 8 buku sample:

| Kode | Judul | Pengarang | Kategori |
|------|-------|-----------|----------|
| BK001 | Pemrograman Python | John Doe | Teknologi |
| BK002 | Basis Data | Jane Smith | Teknologi |
| BK003 | Algoritma dan Struktur Data | Bob Wilson | Teknologi |
| BK004 | Jaringan Komputer | Alice Brown | Teknologi |
| BK005 | Matematika Diskrit | David Lee | Matematika |
| BK006 | Statistika | Emma Davis | Matematika |
| BK007 | Fisika Dasar | Michael Johnson | Sains |
| BK008 | Kimia Organik | Sarah Wilson | Sains |

## 🧪 Testing

### Setup Testing Environment

```bash
# Install pytest
pip install pytest pytest-cov

# Install dependencies jika diperlukan
pip install -r requirements.txt
```

### Menjalankan Tests

```bash
# Jalankan semua test
python -m pytest PerpustakaanTest.py -v

# Jalankan dengan coverage report
python -m pytest PerpustakaanTest.py -v --cov=perpustakaan

# Jalankan test spesifik
python -m pytest PerpustakaanTest.py::TestPeminjaman -v
```

### Test Coverage

Test suite mencakup **26 test cases** dengan kategori:

- ✅ **Functional Tests** (18 cases)
    - Manajemen kartu perpustakaan
    - Manajemen buku (CRUD operations)
    - Sistem peminjaman dan pengembalian
    - Status peminjaman

- 🔒 **Security Tests** (3 cases)
    - SQL injection protection
    - Input validation
    - Special character handling

- 📊 **Data Persistence Tests** (2 cases)
    - Database integrity
    - Data persistence verification

- 🔄 **Integration Tests** (3 cases)
    - Complete borrow-return cycle
    - Fine calculation logic
    - Stock management

### Test Structure

```
tests/
├── TestKartuPerpustakaan      # Test kartu perpustakaan
├── TestManajemenBuku          # Test CRUD buku
├── TestPeminjaman             # Test sistem peminjaman
├── TestStatusPeminjaman       # Test status & riwayat
├── TestSecurity               # Test keamanan
├── TestDataPersistence        # Test persistensi data
└── TestIntegration            # Test integrasi
```

## 📁 Struktur Project

```
📁 sistem-perpustakaan/
├── perpustakaan.py           # 🐍 Main application
├── PerpustakaanTest.py       # 🧪 Unit tests
├── README.md                 # 📖 Documentation
├── requirements.txt          # 📦 Dependencies (optional)
├── perpustakaan.db          # 🗄️ SQLite database (auto-generated)
└── __init__.py              # 📄 Package init (optional)
```

## ⚙️ Konfigurasi

### Pengaturan Sistem
- **Batas peminjaman**: 3 buku per kartu
- **Masa peminjaman**: 14 hari
- **Denda**: Rp 2.000 per hari keterlambatan
- **Format nomor kartu**: KP + 6 digit angka

### Custom Configuration
Untuk mengubah pengaturan, edit variabel di `perpustakaan.py`:

```python
# Pengaturan yang bisa diubah
MAX_PINJAMAN = 3                    # Maksimal buku per kartu
MASA_PINJAM_HARI = 14              # Hari masa peminjaman
DENDA_PER_HARI = 2000              # Denda dalam Rupiah
```

## 🛡️ Keamanan

### Fitur Keamanan
- **Input Sanitization**: Validasi semua input pengguna
- **SQL Injection Protection**: Penggunaan parameterized queries
- **Data Validation**: Validasi format tanggal, angka, dan text
- **Error Handling**: Penanganan error yang aman
- **Database Constraints**: Foreign key dan unique constraints

### Best Practices
- Tidak ada password plaintext (jika ditambahkan autentikasi)
- Validasi input di setiap fungsi
- Proper database connection handling
- Safe error messages (tidak expose sistem info)

## 🚀 Deployment

### Local Development
```bash
# Clone dan jalankan
git clone <repo-url>
cd sistem-perpustakaan
python perpustakaan.py
```

### Production Deployment
1. **Setup virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # atau
   venv\Scripts\activate     # Windows
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run application**:
   ```bash
   python perpustakaan.py
   ```

## 🔧 Troubleshooting

### Common Issues

#### Database Locked Error
```bash
# Solusi: Tutup aplikasi dan hapus database
del perpustakaan.db  # Windows
rm perpustakaan.db   # Linux/Mac
```

#### Import Module Error
```bash
# Pastikan file perpustakaan.py ada di folder yang sama
# Atau tambahkan path ke sys.path
```

#### Permission Error saat Testing
```bash
# Tutup semua aplikasi yang menggunakan database
# Jalankan test dengan clean slate
```

### Debug Mode
Uncomment baris debug di kode untuk troubleshooting:
```python
# print(f"Debug: {variable_name}")
```

## 📈 Roadmap

### Version 1.0 (Current)
- ✅ Basic CRUD operations
- ✅ Borrow/return system
- ✅ Fine calculation
- ✅ Search functionality

### Version 1.1 (Planned)
- 📧 Email notifications
- 📊 Reports and statistics
- 🔐 User authentication
- 📱 Better UI/UX

### Version 2.0 (Future)
- 🌐 Web interface
- 📚 Multiple library branches
- 📖 E-book support
- 🔄 Real-time sync

## 🤝 Contributing

### How to Contribute
1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

### Development Guidelines
- Follow PEP 8 style guide
- Add tests for new features
- Update documentation
- Use meaningful commit messages

### Bug Reports
Gunakan GitHub Issues dengan template:
```
**Bug Description:**
Brief description of the bug

**Steps to Reproduce:**
1. Step one
2. Step two
3. Step three

**Expected Behavior:**
What should happen

**Actual Behavior:**
What actually happens

**Environment:**
- OS: [e.g. Windows 10]
- Python Version: [e.g. 3.9.7]
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2024 Sistem Perpustakaan Digital

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 📞 Support

### Contact Information
- **Email**: support@perpustakaan-digital.com
- **GitHub Issues**: [Create an issue](https://github.com/username/sistem-perpustakaan/issues)
- **Documentation**: [Wiki](https://github.com/username/sistem-perpustakaan/wiki)

### Community
- **Discord**: [Join our Discord](https://discord.gg/perpustakaan)
- **Telegram**: [@perpustakaan_digital](https://t.me/perpustakaan_digital)

---

## 🙏 Acknowledgments

- Terima kasih kepada semua contributor
- Inspired by modern library management systems
- Built with ❤️ using Python and SQLite

---

**⭐ Jika project ini membantu, jangan lupa berikan star!**

[⬆ Back to top](#-sistem-perpustakaan-digital)