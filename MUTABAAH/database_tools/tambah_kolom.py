import sqlite3

def tambah_kolom_cepat():
    conn = sqlite3.connect('rapor.db')

    # CONTOH PENGGUNAAN: Ubah nama tabel dan nama_kolom di bawah sesuai kebutuhan
    nama_tabel = 'progres_tahsin'
    definisi_kolom_baru = 'semester TEXT DEFAULT "1"'

    try:
        conn.execute(f"ALTER TABLE {nama_tabel} ADD COLUMN {definisi_kolom_baru};")
        conn.commit()
        print(f"✅ BERHASIL: Kolom baru sukses ditambahkan ke tabel {nama_tabel}!")
    except Exception as e:
        print(f"⚠️ INFO: {e} (Kemungkinan kolom sudah ada, aman diabaikan)")

    conn.close()

if __name__ == '__main__':
    tambah_kolom_cepat()