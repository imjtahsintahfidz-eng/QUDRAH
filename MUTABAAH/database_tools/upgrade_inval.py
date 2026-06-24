import sqlite3

def upgrade_fitur_inval():
    conn = sqlite3.connect('rapor.db')
    cursor = conn.cursor()
    print("Mengecek dan menambahkan kolom fitur Inval & Izin...")

    # 1. Kolom pelacak guru asli jika siswa sedang di-inval
    try:
        cursor.execute("ALTER TABLE siswa ADD COLUMN id_guru_asli TEXT DEFAULT ''")
        print("✅ Kolom 'id_guru_asli' ditambahkan ke tabel siswa.")
    except sqlite3.OperationalError:
        pass # Lewati jika sudah ada

    # 2. Kolom pembuat kode unik izin & pelacak pengirim izin
    try:
        cursor.execute("ALTER TABLE izin_guru ADD COLUMN kode_izin TEXT DEFAULT ''")
        cursor.execute("ALTER TABLE izin_guru ADD COLUMN username_guru TEXT DEFAULT ''")
        print("✅ Kolom 'kode_izin' & 'username_guru' ditambahkan ke tabel izin_guru.")
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()
    print("🚀 Upgrade Database Selesai!")

if __name__ == '__main__':
    upgrade_fitur_inval()