import sqlite3

def kuras_seluruh_akun_ortu():
    # Membuka koneksi ke database rapor.db
    conn = sqlite3.connect('rapor.db')
    cursor = conn.cursor()
    
    print("Memproses penghapusan seluruh akun Orang Tua...")
    
    try:
        # 1. Menghitung jumlah akun ortu yang ada sebelum dihapus (untuk informasi)
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'ortu'")
        jumlah_ortu = cursor.fetchone()[0]
        
        if jumlah_ortu == 0:
            print("ℹ️ INFO: Tidak ada akun Orang Tua yang ditemukan di database. Proses dibatalkan.")
            return

        # 2. Menghapus seluruh baris di tabel 'users' yang memiliki peran 'ortu'
        cursor.execute("DELETE FROM users WHERE role = 'ortu'")
        
        # Menyimpan perubahan secara permanen
        conn.commit()
        print(f"✅ BERHASIL: Sebanyak {jumlah_ortu} akun Orang Tua telah dihapus bersih dari database!")
        
    except Exception as e:
        # Batalkan transaksi jika terjadi error di tengah jalan
        conn.rollback()
        print(f"❌ GAGAL: Terjadi kesalahan saat mengosongkan akun: {e}")
    finally:
        # Menutup koneksi database
        conn.close()

if __name__ == '__main__':
    kuras_seluruh_akun_ortu()