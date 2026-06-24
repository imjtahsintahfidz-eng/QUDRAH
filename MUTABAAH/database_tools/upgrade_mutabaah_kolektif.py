import sqlite3

def upgrade_skema_mutabaah_dan_kolektif():
    conn = sqlite3.connect('rapor.db')
    cursor = conn.cursor()
    
    print("⏳ Memulai proses upgrade skema database untuk fitur Mutaba'ah & Nilai Kolektif...")

    # =========================================================================
    # 1. UPGRADE TABEL PROGRES_TAHSIN (Kolom Penilaian Detail)
    # =========================================================================
    kolom_tambahan_tahsin = {
        "kategori": "TEXT DEFAULT 'tahsin'",          
        "jenis_setoran": "TEXT DEFAULT ''",          
        "surah_mulai": "TEXT DEFAULT ''",            
        "ayat_mulai": "INTEGER DEFAULT 0",           
        "surah_selesai": "TEXT DEFAULT ''",          
        "ayat_selesai": "INTEGER DEFAULT 0",         
        "nilai_tajwid": "TEXT DEFAULT ''",           
        "nilai_fashohah": "TEXT DEFAULT ''"          
    }

    for kolom, tipe in kolom_tambahan_tahsin.items():
        try:
            cursor.execute(f"ALTER TABLE progres_tahsin ADD COLUMN {kolom} {tipe}")
            print(f"✅ Kolom '{kolom}' diverifikasi/ditambahkan.")
        except sqlite3.OperationalError:
            print(f"ℹ️ Kolom '{kolom}' sudah tersedia.")

    # =========================================================================
    # 2. MEMBUAT TABEL BARU: NILAI_KOLEKTIF (Komentar '#' Di Dalam Sini Sudah Dihapus)
    # =========================================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS nilai_kolektif (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            siswa_id INTEGER NOT NULL,
            guru_id TEXT NOT NULL,
            semester INTEGER NOT NULL,                
            jenis_ujian TEXT NOT NULL,               
            nilai_angka REAL DEFAULT 0.0,            
            predikat TEXT DEFAULT '',                
            catatan_akademik TEXT DEFAULT '',        
            tanggal_input TEXT NOT NULL,
            FOREIGN KEY (siswa_id) REFERENCES siswa (id)
        )
    ''')
    print("✅ Tabel 'nilai_kolektif' berhasil diinisialisasi/diverifikasi.")

    conn.commit()
    conn.close()
    print("\n🚀 SUCCESS: Database 'rapor.db' telah berhasil diperbarui tanpa eror!")

if __name__ == '__main__':
    upgrade_skema_mutabaah_dan_kolektif()