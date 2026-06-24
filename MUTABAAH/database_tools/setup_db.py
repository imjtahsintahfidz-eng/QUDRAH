import sqlite3
from werkzeug.security import generate_password_hash

def create_database():
    conn = sqlite3.connect('rapor.db')
    cursor = conn.cursor()

    # 1. Membuat Tabel Users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            email TEXT DEFAULT '',
            tanggal_mengajar TEXT DEFAULT '',
            foto_profil TEXT DEFAULT ''
        )
    ''')

    # 2. Membuat Tabel Siswa (PERBAIKAN: Menambahkan kolom username_ortu)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS siswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            kelas TEXT NOT NULL,
            nis_nisn TEXT DEFAULT '',
            kelompok TEXT DEFAULT '',
            id_guru TEXT DEFAULT '',
            username_ortu TEXT DEFAULT ''
        )
    ''')

    # 3. Membuat Tabel Progres Tahsin
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS progres_tahsin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            siswa_id INTEGER NOT NULL,
            tanggal TEXT NOT NULL DEFAULT '',
            capaian TEXT DEFAULT '',
            capaian_hafalan TEXT DEFAULT '',
            nilai TEXT DEFAULT '',
            nilai_tahsin TEXT DEFAULT '',
            catatan TEXT,
            guru_id INTEGER,
            FOREIGN KEY (siswa_id) REFERENCES siswa (id),
            FOREIGN KEY (guru_id) REFERENCES users (id)
        )
    ''')

    # 4. Membuat Tabel Izin Guru
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS izin_guru (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT NOT NULL,
            alasan TEXT NOT NULL,
            guru_pengganti TEXT NOT NULL
        )
    ''')

    # Akun testing default
    hashed_default = generate_password_hash('rahasia123')
    cursor.execute('''
        INSERT OR IGNORE INTO users (username, password, role) 
        VALUES ('guru1', ?, 'guru')
    ''', (hashed_default,))

    conn.commit()
    conn.close()
    print("✅ BERHASIL: Berkas 'rapor.db' diperbarui dengan kolom token internal!")

if __name__ == '__main__':
    create_database()