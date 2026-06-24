# migrasi_inval.py
import sqlite3

conn = sqlite3.connect('rapor.db')
cursor = conn.cursor()

try:
    # 1. Tambah kolom id_guru ke tabel progres_tahsin
    cursor.execute("ALTER TABLE progres_tahsin ADD COLUMN id_guru TEXT;")
    print("✅ Kolom id_guru berhasil ditambahkan ke progres_tahsin.")
    
    # 2. Amankan data lama: Isi kolom id_guru pada riwayat lama berdasarkan id_guru siswa saat ini
    cursor.execute('''
        UPDATE progres_tahsin 
        SET id_guru = (SELECT id_guru FROM siswa WHERE siswa.id = progres_tahsin.siswa_id)
        WHERE id_guru IS NULL OR id_guru = '';
    ''')
    conn.commit()
    print("✅ Riwayat mutabaah lama berhasil dimigrasikan agar tidak merusak grafik.")
except sqlite3.OperationalError:
    print("⚠️ Kolom id_guru tampaknya sudah ada di database Anda.")
finally:
    conn.close()