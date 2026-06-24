import sqlite3
from datetime import date
from werkzeug.security import generate_password_hash

def seed_database():
    conn = sqlite3.connect('rapor.db')
    cursor = conn.cursor()

    try:
    # 1. Memasukkan Data Akun (Guru dan Ortu dengan revisi hash)
        hashed_guru = generate_password_hash('rahasia')
        hashed_ortu = generate_password_hash('ortu123')
        
        cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('guru123', ?, 'guru')", (hashed_guru,))
        cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('ortu_ahmadfulan', ?, 'ortu')", (hashed_ortu,))

        # 2. Memasukkan Data Siswa (Lengkap dengan id_guru)
        cursor.execute("INSERT INTO siswa (nama, kelas, nis_nisn, kelompok, id_guru) VALUES ('Ahmad Fulan', '1A', '101010', 'Halaqoh A', 'guru123')")
        cursor.execute("INSERT INTO siswa (nama, kelas, nis_nisn, kelompok, id_guru) VALUES ('Siti Aminah', '1B', '202020', 'Halaqoh B', 'guru123')")

        # Mengambil ID dari siswa 'Ahmad Fulan'
        cursor.execute("SELECT id FROM siswa WHERE nama = 'Ahmad Fulan'")
        ahmad_id = cursor.fetchone()[0]

        # 3. Memasukkan Data Progres Tahsin
        tanggal_hari_ini = date.today().strftime("%Y-%m-%d")
        cursor.execute('''
            INSERT INTO progres_tahsin (siswa_id, tanggal, capaian, nilai, catatan) 
            VALUES (?, ?, ?, ?, ?)
        ''', (ahmad_id, tanggal_hari_ini, 'Surah An-Naba Ayat 1-15', 'A', 'Makharijul huruf sudah sangat baik, pertahankan.'))

        conn.commit()
        print("✅ BERHASIL: Data simulasi disuntikkan ke dalam rapor.db!")

    except Exception as e:
        print(f"❌ Terjadi kesalahan: {e}")
        
    finally:
        conn.close()

if __name__ == '__main__':
    seed_database()