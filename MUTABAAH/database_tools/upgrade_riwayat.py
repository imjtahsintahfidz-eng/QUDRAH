import sqlite3

def upgrade_tabel_mutabaah():
    conn = sqlite3.connect('rapor.db')
    cursor = conn.cursor()
    print("Memproses penambahan kolom pelacak kelas abadi pada tabel progres_tahsin...")

    # 1. Menambahkan kolom kelas_rekam
    try:
        cursor.execute("ALTER TABLE progres_tahsin ADD COLUMN kelas_rekam TEXT DEFAULT ''")
        print("✅ Kolom 'kelas_rekam' berhasil ditambahkan.")
    except sqlite3.OperationalError:
        print("⚠️ Info: Kolom 'kelas_rekam' sudah ada sebelumnya.")

    # 2. Menambahkan kolom tahun_ajaran
    try:
        cursor.execute("ALTER TABLE progres_tahsin ADD COLUMN tahun_ajaran TEXT DEFAULT ''")
        print("✅ Kolom 'tahun_ajaran' berhasil ditambahkan.")
    except sqlite3.OperationalError:
        print("⚠️ Info: Kolom 'tahun_ajaran' sudah ada sebelumnya.")

    conn.commit()
    conn.close()
    print("🚀 Upgrade Skema Riwayat Selesai!")

if __name__ == '__main__':
    upgrade_tabel_mutabaah()