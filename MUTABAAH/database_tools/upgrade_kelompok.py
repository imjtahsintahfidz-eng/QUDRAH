# database_tools/upgrade_kelompok.py
import sqlite3

def upgrade_tanggal_masuk_siswa():
    conn = sqlite3.connect('rapor.db')
    cursor = conn.cursor()
    print("Menambahkan kolom riwayat 'tanggal_masuk' ke tabel siswa...")
    try:
        cursor.execute("ALTER TABLE siswa ADD COLUMN tanggal_masuk TEXT DEFAULT ''")
        print("✅ BERHASIL: Kolom 'tanggal_masuk' siap digunakan!")
    except sqlite3.OperationalError:
        print("⚠️ INFO: Kolom 'tanggal_masuk' sudah tersedia di database.")
    conn.commit()
    conn.close()

if __name__ == '__main__':
    upgrade_tanggal_masuk_siswa()