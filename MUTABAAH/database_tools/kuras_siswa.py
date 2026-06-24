import sqlite3
import os

def kuras_database():
    db_path = 'rapor.db'
    
    if not os.path.exists(db_path):
        print(f"Database {db_path} tidak ditemukan.")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        print("🔄 Memulai proses pengurasan data total...")

        # 1. Menghapus seluruh data siswa
        cursor.execute("DELETE FROM siswa")
        print("✅ Data siswa dibersihkan.")

        # 2. Menghapus seluruh riwayat mutabaah (progres_tahsin)
        cursor.execute("DELETE FROM progres_tahsin")
        print("✅ Data mutabaah (progres_tahsin) dibersihkan.")

        # 3. Membersihkan akses login orang tua
        # Mengasumsikan data akun ortu/token tersimpan di tabel users atau tabel khusus
        # Jika Anda memiliki tabel 'ortu', tambahkan: cursor.execute("DELETE FROM ortu")
        cursor.execute("DELETE FROM users WHERE role = 'ortu'")
        print("✅ Data akun akses orang tua dibersihkan.")

        # 4. Opsional: Reset auto-increment agar ID kembali ke 1 (khusus SQLite)
        cursor.execute("DELETE FROM sqlite_sequence")
        
        conn.commit()
        conn.close()
        
        print("\n🎉 SELAMAT! Database telah bersih total.")
        print("Sistem sekarang siap menerima input CSV baru.")

    except sqlite3.Error as e:
        print(f"Terjadi error saat menguras database: {e}")

if __name__ == "__main__":
    konfirmasi = input("Apakah Anda yakin ingin menghapus SEMUA data? (y/n): ")
    if konfirmasi.lower() == 'y':
        kuras_database()
    else:
        print("Proses dibatalkan.")