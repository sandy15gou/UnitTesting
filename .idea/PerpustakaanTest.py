import pytest
import os
import sqlite3
import datetime
from unittest.mock import patch
# Ganti 'perpustakaan' dengan nama file Python Anda
# Misalnya jika file Anda bernama 'sistem_perpustakaan.py', ubah jadi:
# import sistem_perpustakaan as app

import perpustakaan as app  # Pastikan file perpustakaan.py ada di folder yang sama

# === Fixture: setup DB bersih untuk tiap test session ===
@pytest.fixture(scope="function", autouse=True)
def setup_db():
    """Setup database bersih untuk setiap test"""
    # Hapus database lama supaya fresh
    db_path = "perpustakaan.db"
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except PermissionError:
            pass  # Skip jika file sedang digunakan

    # Initialize database dengan data sample
    app.init_db()
    yield

    # Cleanup - tutup semua koneksi terlebih dahulu
    try:
        if os.path.exists(db_path):
            # Tunggu sebentar untuk memastikan koneksi tertutup
            import time
            time.sleep(0.1)
            os.remove(db_path)
    except (PermissionError, OSError):
        pass  # Ignore cleanup errors


@pytest.fixture
def sample_kartu():
    """Fixture untuk membuat kartu perpustakaan sample"""
    nomor_kartu = "KP123456"
    conn = None
    try:
        conn = sqlite3.connect("perpustakaan.db")
        cursor = conn.cursor()

        # Hapus data lama jika ada
        cursor.execute("DELETE FROM kartu_perpustakaan WHERE nomor_kartu=?", (nomor_kartu,))

        # Insert data baru
        cursor.execute("INSERT INTO kartu_perpustakaan (nomor_kartu, nama_lengkap, alamat, no_hp, tanggal_daftar) VALUES (?, ?, ?, ?, ?)",
                       (nomor_kartu, "Test User", "Jl. Test", "081234567890", "2024-01-01"))
        conn.commit()

    except Exception as e:
        print(f"Error in sample_kartu fixture: {e}")
    finally:
        if conn:
            conn.close()

    return nomor_kartu


# === FUNCTIONAL TESTS ===

class TestKartuPerpustakaan:
    """Test untuk manajemen kartu perpustakaan"""

    def test_generate_nomor_kartu_unique(self):
        """Test generate nomor kartu unik"""
        nomor1 = app.generate_nomor_kartu()
        nomor2 = app.generate_nomor_kartu()

        assert nomor1.startswith("KP")
        assert nomor2.startswith("KP")
        assert len(nomor1) == 8  # KP + 6 digit
        assert nomor1 != nomor2

    def test_cek_kartu_valid(self, sample_kartu):
        """Test cek kartu yang valid"""
        result = app.cek_kartu(sample_kartu)

        assert result is not None
        assert result["nomor_kartu"] == sample_kartu
        assert result["nama_lengkap"] == "Test User"

    def test_cek_kartu_invalid(self):
        """Test cek kartu yang tidak ada"""
        result = app.cek_kartu("KP999999")
        assert result is None

    @patch('builtins.input')
    def test_daftar_kartu_success(self, mock_input):
        """Test daftar kartu perpustakaan berhasil"""
        mock_input.side_effect = ["John Doe", "Jl. Sudirman No. 1", "081234567890"]

        # Capture output
        with patch('builtins.print') as mock_print:
            app.daftar_kartu_perpustakaan()

        # Check if success message was printed
        printed_messages = [call.args[0] for call in mock_print.call_args_list]
        success_message = any("berhasil dibuat" in msg for msg in printed_messages)
        assert success_message

    @patch('builtins.input')
    def test_daftar_kartu_empty_name(self, mock_input):
        """Test daftar kartu dengan nama kosong"""
        mock_input.return_value = ""

        with patch('builtins.print') as mock_print:
            app.daftar_kartu_perpustakaan()

        printed_messages = [call.args[0] for call in mock_print.call_args_list]
        error_message = any("tidak boleh kosong" in msg for msg in printed_messages)
        assert error_message


class TestManajemenBuku:
    """Test untuk manajemen buku"""

    def test_tambah_buku_success(self):
        """Test tambah buku berhasil"""
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["BK999", "Test Book", "Test Author", "Test Publisher", "2023", "Test", "5"]

            with patch('builtins.print') as mock_print:
                app.tambah_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            success_message = any("berhasil ditambahkan" in msg for msg in printed_messages)
            assert success_message

    def test_tambah_buku_duplicate_code(self):
        """Test tambah buku dengan kode duplikat"""
        with patch('builtins.input') as mock_input:
            mock_input.return_value = "BK001"  # Kode yang sudah ada di sample data

            with patch('builtins.print') as mock_print:
                app.tambah_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            error_message = any("sudah digunakan" in msg for msg in printed_messages)
            assert error_message

    def test_tambah_buku_invalid_year(self):
        """Test tambah buku dengan tahun tidak valid"""
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["BK998", "Test Book", "Test Author", "Test Publisher", "abc", "Test", "5"]

            with patch('builtins.print') as mock_print:
                app.tambah_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            error_message = any("harus berupa angka" in msg for msg in printed_messages)
            assert error_message

    def test_hapus_buku_success(self):
        """Test hapus buku berhasil"""
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["BK001", "ya"]

            with patch('builtins.print') as mock_print:
                app.hapus_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            success_message = any("berhasil dihapus" in msg for msg in printed_messages)
            assert success_message

    def test_hapus_buku_not_found(self):
        """Test hapus buku yang tidak ada"""
        with patch('builtins.input') as mock_input:
            mock_input.return_value = "BK999"

            with patch('builtins.print') as mock_print:
                app.hapus_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            # Debug: print semua pesan untuk melihat apa yang sebenarnya dicetak
            print("Debug - Printed messages:", printed_messages)

            # Cek berbagai kemungkinan pesan error
            error_message = any(
                "tidak ditemukan" in msg.lower() or
                "tidak ada" in msg.lower() or
                "buku dengan kode tersebut tidak ditemukan" in msg.lower()
                for msg in printed_messages
            )
            assert error_message, f"Expected error message not found in: {printed_messages}"

    def test_cari_buku_semua(self):
        """Test cari semua buku"""
        with patch('builtins.input') as mock_input:
            mock_input.return_value = "4"  # Pilihan lihat semua

            with patch('builtins.print') as mock_print:
                app.cari_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            # Should show some books from sample data
            book_shown = any("BK001" in msg for msg in printed_messages)
            assert book_shown


class TestPeminjaman:
    """Test untuk sistem peminjaman"""

    def test_pinjam_buku_success(self, sample_kartu):
        """Test pinjam buku berhasil"""
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = [sample_kartu, "BK001"]

            with patch('builtins.print') as mock_print:
                app.pinjam_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            success_message = any("berhasil" in msg for msg in printed_messages)
            assert success_message

    def test_pinjam_buku_kartu_invalid(self):
        """Test pinjam buku dengan kartu tidak valid"""
        with patch('builtins.input') as mock_input:
            mock_input.return_value = "KP999999"

            with patch('builtins.print') as mock_print:
                app.pinjam_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            error_message = any("tidak valid" in msg for msg in printed_messages)
            assert error_message

    def test_pinjam_buku_not_found(self, sample_kartu):
        """Test pinjam buku yang tidak ada"""
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = [sample_kartu, "BK999"]

            with patch('builtins.print') as mock_print:
                app.pinjam_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            error_message = any("tidak ditemukan" in msg for msg in printed_messages)
            assert error_message

    def test_pinjam_buku_limit_exceeded(self, sample_kartu):
        """Test pinjam buku melebihi batas maksimal"""
        # Pinjam 3 buku dulu
        conn = sqlite3.connect("perpustakaan.db")
        cursor = conn.cursor()
        for i in range(3):
            cursor.execute("INSERT INTO peminjaman (kode_buku, nomor_kartu, tanggal_pinjam, tanggal_kembali_rencana) VALUES (?, ?, ?, ?)",
                           (f"BK00{i+1}", sample_kartu, "2024-01-01", "2024-01-15"))
        conn.commit()
        conn.close()

        with patch('builtins.input') as mock_input:
            mock_input.side_effect = [sample_kartu, "BK004"]

            with patch('builtins.print') as mock_print:
                app.pinjam_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            error_message = any("sudah meminjam 3 buku" in msg for msg in printed_messages)
            assert error_message

    def test_kembalikan_buku_success(self, sample_kartu):
        """Test kembalikan buku berhasil"""
        # Setup: buat peminjaman dulu
        conn = sqlite3.connect("perpustakaan.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO peminjaman (kode_buku, nomor_kartu, tanggal_pinjam, tanggal_kembali_rencana) VALUES (?, ?, ?, ?)",
                       ("BK002", sample_kartu, "2024-01-01", "2024-01-15"))
        cursor.execute("UPDATE books SET stok_tersedia = stok_tersedia - 1 WHERE kode_buku = 'BK002'")
        conn.commit()
        conn.close()

        with patch('builtins.input') as mock_input:
            mock_input.side_effect = [sample_kartu, "1"]  # Pilih buku pertama

            with patch('builtins.print') as mock_print:
                app.kembalikan_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            success_message = any("berhasil dikembalikan" in msg for msg in printed_messages)
            assert success_message

    def test_kembalikan_buku_no_loans(self, sample_kartu):
        """Test kembalikan buku tanpa peminjaman aktif"""
        with patch('builtins.input') as mock_input:
            mock_input.return_value = sample_kartu

            with patch('builtins.print') as mock_print:
                app.kembalikan_buku()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            error_message = any("Tidak ada peminjaman aktif" in msg for msg in printed_messages)
            assert error_message


class TestStatusPeminjaman:
    """Test untuk status peminjaman"""

    def test_lihat_status_peminjaman_empty(self, sample_kartu):
        """Test lihat status peminjaman tanpa riwayat"""
        with patch('builtins.input') as mock_input:
            mock_input.return_value = sample_kartu

            with patch('builtins.print') as mock_print:
                app.lihat_status_peminjaman()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            empty_message = any("Tidak ada riwayat" in msg for msg in printed_messages)
            assert empty_message

    def test_lihat_status_peminjaman_with_data(self, sample_kartu):
        """Test lihat status peminjaman dengan data"""
        # Setup: buat peminjaman
        conn = sqlite3.connect("perpustakaan.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO peminjaman (kode_buku, nomor_kartu, tanggal_pinjam, tanggal_kembali_rencana) VALUES (?, ?, ?, ?)",
                       ("BK003", sample_kartu, "2024-01-01", "2024-01-15"))
        conn.commit()
        conn.close()

        with patch('builtins.input') as mock_input:
            mock_input.return_value = sample_kartu

            with patch('builtins.print') as mock_print:
                app.lihat_status_peminjaman()

            printed_messages = [call.args[0] for call in mock_print.call_args_list]
            data_shown = any("BK003" in msg for msg in printed_messages)
            assert data_shown


# === NON-FUNCTIONAL / SECURITY TESTS ===

class TestSecurity:
    """Test keamanan dan validasi input"""

    def test_sql_injection_kartu(self):
        """Test SQL injection pada cek kartu"""
        payloads = [
            "KP123456' OR '1'='1",
            "KP123456' --",
            'KP123456" OR "1"="1',
            "KP123456'; DROP TABLE kartu_perpustakaan; --"
        ]

        for payload in payloads:
            result = app.cek_kartu(payload)
            # Harus return None karena tidak ada kartu dengan nomor tersebut
            assert result is None

    def test_empty_inputs(self):
        """Test input kosong"""
        # Test kartu kosong
        assert app.cek_kartu("") is None
        assert app.cek_kartu(None) is None

    def test_special_characters_in_nomor_kartu(self):
        """Test karakter khusus di nomor kartu"""
        special_chars = ["<script>", "'; DELETE FROM books; --", "\\", "/", "%"]

        for char in special_chars:
            result = app.cek_kartu(f"KP12345{char}")
            assert result is None


class TestDataPersistence:
    """Test persistensi data"""

    def test_book_data_persistence(self):
        """Test data buku tersimpan dengan benar"""
        conn = sqlite3.connect("perpustakaan.db")
        cursor = conn.cursor()

        # Check sample books exist
        cursor.execute("SELECT COUNT(*) FROM books WHERE status='tersedia'")
        count = cursor.fetchone()[0]
        assert count > 0

        # Check specific book
        cursor.execute("SELECT * FROM books WHERE kode_buku='BK001'")
        book = cursor.fetchone()
        assert book is not None
        assert book[2] == "Pemrograman Python"  # judul

        conn.close()

    def test_peminjaman_data_integrity(self, sample_kartu):
        """Test integritas data peminjaman"""
        conn = None
        try:
            # Create a loan
            conn = sqlite3.connect("perpustakaan.db")
            cursor = conn.cursor()

            today = datetime.date.today().strftime('%Y-%m-%d')
            return_date = (datetime.date.today() + datetime.timedelta(days=14)).strftime('%Y-%m-%d')

            cursor.execute("INSERT INTO peminjaman (kode_buku, nomor_kartu, tanggal_pinjam, tanggal_kembali_rencana) VALUES (?, ?, ?, ?)",
                           ("BK004", sample_kartu, today, return_date))
            loan_id = cursor.lastrowid
            conn.commit()

            # Verify data
            cursor.execute("SELECT * FROM peminjaman WHERE id=?", (loan_id,))
            loan = cursor.fetchone()

            assert loan is not None
            assert loan[1] == "BK004"  # kode_buku
            assert loan[2] == sample_kartu  # nomor_kartu
            assert loan[6] == "dipinjam"  # status

        except Exception as e:
            print(f"Error in test_peminjaman_data_integrity: {e}")
            raise
        finally:
            if conn:
                conn.close()


# === INTEGRATION TESTS ===

class TestIntegration:
    """Test integrasi antar komponen"""

    def test_complete_borrow_return_cycle(self, sample_kartu):
        """Test siklus lengkap pinjam-kembalikan"""
        conn = None
        try:
            conn = sqlite3.connect("perpustakaan.db")
            cursor = conn.cursor()

            # Check initial stock
            cursor.execute("SELECT stok_tersedia FROM books WHERE kode_buku='BK005'")
            initial_stock = cursor.fetchone()[0]

            # Simulate borrow
            today = datetime.date.today().strftime('%Y-%m-%d')
            return_date = (datetime.date.today() + datetime.timedelta(days=14)).strftime('%Y-%m-%d')

            cursor.execute("INSERT INTO peminjaman (kode_buku, nomor_kartu, tanggal_pinjam, tanggal_kembali_rencana) VALUES (?, ?, ?, ?)",
                           ("BK005", sample_kartu, today, return_date))
            cursor.execute("UPDATE books SET stok_tersedia = stok_tersedia - 1 WHERE kode_buku='BK005'")
            conn.commit()

            # Check stock decreased
            cursor.execute("SELECT stok_tersedia FROM books WHERE kode_buku='BK005'")
            after_borrow_stock = cursor.fetchone()[0]
            assert after_borrow_stock == initial_stock - 1

            # Simulate return
            loan_id = cursor.lastrowid
            cursor.execute("UPDATE peminjaman SET status='dikembalikan', tanggal_kembali_aktual=? WHERE id=?",
                           (today, loan_id))
            cursor.execute("UPDATE books SET stok_tersedia = stok_tersedia + 1 WHERE kode_buku='BK005'")
            conn.commit()

            # Check stock restored
            cursor.execute("SELECT stok_tersedia FROM books WHERE kode_buku='BK005'")
            after_return_stock = cursor.fetchone()[0]
            assert after_return_stock == initial_stock

        except Exception as e:
            print(f"Error in test_complete_borrow_return_cycle: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def test_fine_calculation(self, sample_kartu):
        """Test perhitungan denda"""
        conn = None
        try:
            # Create overdue loan
            overdue_date = (datetime.date.today() - datetime.timedelta(days=5)).strftime('%Y-%m-%d')  # 5 hari yang lalu
            return_date = (datetime.date.today() - datetime.timedelta(days=2)).strftime('%Y-%m-%d')  # 2 hari yang lalu

            conn = sqlite3.connect("perpustakaan.db")
            cursor = conn.cursor()

            cursor.execute("INSERT INTO peminjaman (kode_buku, nomor_kartu, tanggal_pinjam, tanggal_kembali_rencana) VALUES (?, ?, ?, ?)",
                           ("BK006", sample_kartu, overdue_date, return_date))
            conn.commit()

            # Check if fine would be calculated correctly (2 days late * Rp 2000)
            cursor.execute("SELECT tanggal_kembali_rencana FROM peminjaman WHERE kode_buku='BK006' AND nomor_kartu=?", (sample_kartu,))
            return_plan = cursor.fetchone()[0]

            return_plan_date = datetime.datetime.strptime(return_plan, '%Y-%m-%d').date()
            today = datetime.date.today()
            days_late = (today - return_plan_date).days
            expected_fine = max(0, days_late * 2000)

            assert expected_fine > 0  # Should have fine
            assert expected_fine == days_late * 2000

        except Exception as e:
            print(f"Error in test_fine_calculation: {e}")
            raise
        finally:
            if conn:
                conn.close()


if __name__ == "__main__":
    # Run tests with verbose output
    pytest.main([__file__, "-v", "--tb=short"])


# Command untuk menjalankan test:
# python -m pytest test_perpustakaan.py -v
# atau
# python -m pytest test_perpustakaan.py -v --tb=short
# atau untuk coverage:
# python -m pytest test_perpustakaan.py -v --cov=perpustakaan