import sqlite3
from setup_db import create_database

def force_reset_database():
    conn = sqlite3.connect('rapor.db')
    cursor = conn.cursor()

    print("Memproses pengaturan ulang total tabel database...")
    
    tabel_tabel = ['users', 'siswa', 'progres_tahsin', 'izin_guru']
    
    for tabel in tabel_tabel:
        cursor.execute(f"DROP TABLE IF EXISTS {tabel}")
        print(f"Tabel '{tabel}' lama berhasil dibersihkan.")

    conn.commit()
    conn.close()

    # Memanggil fungsi dari setup_db.py untuk membangun ulang tabel
    create_database()
    print("✅ SELESAI! Database telah di-reset dan dibangun ulang.")

if __name__ == '__main__':
    force_reset_database()