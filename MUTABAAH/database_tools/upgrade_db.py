import sqlite3

def upgrade_database():
    conn = sqlite3.connect('rapor.db')
    cursor = conn.cursor()
    
    print("Mengecek struktur kolom database...")

    # Kamus kolom yang seharusnya ada di tabel 'users'
    kolom_users = {
        'email': "TEXT DEFAULT ''",
        'tanggal_mengajar': "TEXT DEFAULT ''",
        'foto_profil': "TEXT DEFAULT ''"
    }

    # Kamus kolom yang seharusnya ada di tabel 'siswa'
    kolom_siswa = {
        'nis_nisn': "TEXT DEFAULT ''",
        'kelompok': "TEXT DEFAULT ''",
        'id_guru': "TEXT DEFAULT ''"
    }

    for kolom, tipe in kolom_users.items():
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {kolom} {tipe}")
            print(f"✅ Kolom '{kolom}' ditambahkan ke tabel users.")
        except sqlite3.OperationalError:
            pass # Melewati tanpa error jika kolom sudah ada

    for kolom, tipe in kolom_siswa.items():
        try:
            cursor.execute(f"ALTER TABLE siswa ADD COLUMN {kolom} {tipe}")
            print(f"✅ Kolom '{kolom}' ditambahkan ke tabel siswa.")
        except sqlite3.OperationalError:
            pass

    conn.commit()
    conn.close()
    print("✅ Selesai: Database up-to-date!")

if __name__ == '__main__':
    upgrade_database()