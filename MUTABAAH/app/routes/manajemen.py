from flask import Blueprint, request, jsonify, session, redirect, url_for
import csv
import io
import sqlite3
import secrets
import string
from datetime import datetime
from werkzeug.security import generate_password_hash

manajemen_bp = Blueprint('manajemen', __name__)

def get_db_connection():
    conn = sqlite3.connect('rapor.db')
    conn.row_factory = sqlite3.Row
    return conn

def generate_random_token(length=6):
    alphanumeric = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(alphanumeric) for _ in range(length))

# ========================================================
# 1. MANAJEMEN SISWA DASAR (UPLOAD, GET, TAMBAH, EDIT, HAPUS)
# ========================================================
@manajemen_bp.route('/api/manajemen/upload_csv', methods=['POST'])
def upload_csv():
    if 'username' not in session:
        print("❌ DEBUG TERMINAL: Proses dihentikan karena Session Anda Kosong (Logout Otomatis)!")
        return jsonify({'status': 'error', 'pesan': 'Sesi Anda telah habis.'}), 403

    if 'file' not in request.files:
        print("❌ DEBUG TERMINAL: File tidak terbaca di dalam request POST.")
        return jsonify({'status': 'error', 'pesan': 'Tidak ada file yang terdeteksi.'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'status': 'error', 'pesan': 'Nama file kosong.'}), 400

    try:
        data_mentah = file.stream.read().decode("utf-8-sig")
        
        if not data_mentah.strip():
            print("❌ DEBUG TERMINAL: File yang diunggah kosong atau berukuran 0 Bytes.")
            return jsonify({'status': 'error', 'pesan': 'File CSV kosong.'}), 400

        # ─── FITUR CERDAS: DETEKSI OTOMATIS PEMISAH EXCEL ───
        delimiter_dipakai = ';'
        if ';' not in data_mentah and ',' in data_mentah:
            delimiter_dipakai = ','
            print("💡 DEBUG TERMINAL: Excel mengubah format Anda! Mengganti delimiter ke KOMA (,) otomatis.")
        else:
            print("💡 DEBUG TERMINAL: Menggunakan format standar TITIK KOMA (;).")

        stream = io.StringIO(data_mentah, newline=None)
        reader = csv.DictReader(stream, delimiter=delimiter_dipakai)
        
        if reader.fieldnames:
            reader.fieldnames = [name.strip() for name in reader.fieldnames]
        
        print("🔍 DEBUG TERMINAL - Judul Kolom Terbaca:", reader.fieldnames)
        
        conn = get_db_connection()
        cursor = conn.cursor()

        success_count = 0
        duplicate_count = 0
        skip_count = 0

        for idx, row in enumerate(reader, start=1):
            # Mengintip isi baris pertama yang dibaca Python
            if idx == 1:
                print("🔍 DEBUG TERMINAL - Contoh Isi Baris 1:", dict(row))

            nama = row.get('Nama').strip() if row.get('Nama') else None
            kelas = row.get('Kelas').strip() if row.get('Kelas') else None
            nis_nisn = row.get('NIS/NISN').strip() if row.get('NIS/NISN') else None

            if nama and kelas:
                siswa_sudah_ada = False
                if nis_nisn:
                    cursor.execute("SELECT id FROM siswa WHERE nis_nisn = ?", (nis_nisn,))
                    if cursor.fetchone(): siswa_sudah_ada = True
                else:
                    cursor.execute("SELECT id FROM siswa WHERE nama = ? AND kelas = ?", (nama, kelas))
                    if cursor.fetchone(): siswa_sudah_ada = True

                if siswa_sudah_ada:
                    duplicate_count += 1
                    continue

                try:
                    cursor.execute('''
                        INSERT INTO siswa (nama, kelas, nis_nisn, id_guru) 
                        VALUES (?, ?, ?, '')
                    ''', (nama, kelas, nis_nisn))
                    success_count += 1
                except sqlite3.IntegrityError:
                    duplicate_count += 1
                    continue 
            else:
                skip_count += 1

        conn.commit()
        conn.close()
        
        print(f"📊 DEBUG TERMINAL - Hasil Akhir -> Sukses: {success_count}, Duplikat: {duplicate_count}, Melewati Kolom Rusak: {skip_count}")

        if success_count == 0 and duplicate_count > 0:
            pesan_balik = f"Sistem menolak upload. Semua data ({duplicate_count} siswa) terdeteksi sudah ada di database."
        elif success_count == 0 and duplicate_count == 0:
            pesan_balik = f"Gagal membaca data. Format kolom CSV Anda tidak cocok. (Sistem melewati {skip_count} baris)."
        else:
            pesan_balik = f"Upload selesai! {success_count} data santri berhasil dimasukkan."

        return jsonify({'status': 'success', 'pesan': pesan_balik})
    
    except Exception as e:
        print(f"❌ DEBUG TERMINAL - EROR LOGIKA PYTHON: {str(e)}")
        return jsonify({'status': 'error', 'pesan': f'Terjadi kesalahan internal: {str(e)}'}), 500
    
@manajemen_bp.route('/api/manajemen/get_siswa', methods=['GET'])
def get_siswa():
    conn = get_db_connection()
    data = [dict(r) for r in conn.execute("SELECT * FROM siswa WHERE id_guru = '' OR id_guru IS NULL ORDER BY nama ASC").fetchall()]
    conn.close()
    return jsonify(data)

@manajemen_bp.route('/api/manajemen/tambah_siswa', methods=['POST'])
def tambah_siswa():
    conn = get_db_connection()
    conn.execute("INSERT INTO siswa (nama, kelas, nis_nisn, id_guru) VALUES (?, ?, ?, '')", 
                 (request.form.get('nama'), request.form.get('kelas'), request.form.get('nis_nisn', '')))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})

@manajemen_bp.route('/api/manajemen/edit_siswa', methods=['POST'])
def edit_siswa():
    conn = get_db_connection()
    conn.execute("UPDATE siswa SET nama=?, kelas=?, nis_nisn=? WHERE id=?", 
                 (request.form.get('nama'), request.form.get('kelas'), request.form.get('nis_nisn', ''), request.form.get('id_siswa')))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})

@manajemen_bp.route('/api/manajemen/hapus_siswa', methods=['POST'])
def hapus_siswa():
    id_siswa = request.form.get('id_siswa')
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT username_ortu FROM siswa WHERE id = ?", (id_siswa,))
        siswa = cursor.fetchone()
        if siswa:
            if siswa['username_ortu']:
                cursor.execute("DELETE FROM users WHERE username = ? AND role = 'ortu'", (siswa['username_ortu'],))
            cursor.execute("DELETE FROM progres_tahsin WHERE siswa_id = ?", (id_siswa,))
            cursor.execute("DELETE FROM siswa WHERE id = ?", (id_siswa,))
            conn.commit()
            return jsonify({'status': 'success'})
        return jsonify({'status': 'error', 'pesan': 'Siswa tidak ditemukan'})
    except Exception as e:
        return jsonify({'status': 'error', 'pesan': str(e)})
    finally:
        conn.close()

# ========================================================
# 2. KONFIRMASI BINAAN & RECORD TANGGAL MASUK (SECURE VERSION)
# ========================================================
@manajemen_bp.route('/api/manajemen/konfirmasi_binaan', methods=['POST'])
def konfirmasi_binaan():
    username_guru = session.get('username') 
    siswa_ids = request.json.get('siswa_ids', [])
    if not username_guru or not siswa_ids: return jsonify({'status': 'error'})
    
    hari_ini = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    cursor = conn.cursor()
    akun_terbuat = []
    
    for id_siswa in siswa_ids:
        cursor.execute("SELECT nama FROM siswa WHERE id = ?", (id_siswa,))
        row_siswa = cursor.fetchone()
        if row_siswa:
            while True:
                username_ortu = f"ORTU-{generate_random_token(6)}"
                if not cursor.execute("SELECT username FROM users WHERE username = ?", (username_ortu,)).fetchone():
                    break
            password_ortu = generate_random_token(8)
            
            # AMAN: Enkripsi token orang tua menjadi hash sebelum masuk ke DB
            hashed_password_ortu = generate_password_hash(password_ortu)
            
            cursor.execute("UPDATE siswa SET id_guru=?, username_ortu=?, tanggal_masuk=?, id_guru_asli='' WHERE id=?", 
                           (username_guru, username_ortu, hari_ini, id_siswa))
            cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, 'ortu')", (username_ortu, hashed_password_ortu))
            
            # Plaintext password_ortu tetap dilempar ke response JSON *hanya pada saat pembuatan* agar bisa langsung disalin/diberikan ke guru
            akun_terbuat.append({'nama': row_siswa['nama'], 'user': username_ortu, 'pass': password_ortu})
            
    conn.commit()
    conn.close()
    return jsonify({'status': 'success', 'data': akun_terbuat})

# ========================================================
# 3. KELOLA KELOMPOK DENGAN MASKING PASSWORD SECURITY
# ========================================================
@manajemen_bp.route('/api/manajemen/get_binaan_lengkap', methods=['GET'])
def get_binaan_lengkap():
    conn = get_db_connection()
    query = '''SELECT s.id, s.nama, s.kelas, s.username_ortu, s.tanggal_masuk, u.password 
               FROM siswa s LEFT JOIN users u ON s.username_ortu = u.username 
               WHERE s.id_guru = ? AND (s.id_guru_asli = '' OR s.id_guru_asli IS NULL)'''
    rows = conn.execute(query, (session.get('username'),)).fetchall()
    conn.close()
    
    # AMAN: Lakukan transformasi data untuk menyembunyikan string hash mentah dari UI guru
    data_bersih = []
    for r in rows:
        item = dict(r)
        if item['password']:
            item['password'] = '••••••••'  # Masking visual agar UI "White Canvas" Anda tetap rapi & estetik
        else:
            item['password'] = '-'
        data_bersih.append(item)
        
    return jsonify(data_bersih)

# FIX REVISI UTAMA: Logika pelepasan kelompok & penghapusan token ortu secara aman
@manajemen_bp.route('/api/manajemen/hapus_dari_kelompok', methods=['POST'])
def hapus_dari_kelompok():
    if 'username' not in session:
        return jsonify({'status': 'error', 'pesan': 'Sesi habis'}), 403
        
    id_siswa = request.form.get('id_siswa')
    if not id_siswa:
        return jsonify({'status': 'error', 'pesan': 'ID siswa tidak valid'}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. Ambil username ortu terlebih dahulu untuk dihapus dari tabel users
        cursor.execute("SELECT username_ortu FROM siswa WHERE id = ?", (id_siswa,))
        siswa = cursor.fetchone()
        
        if siswa and siswa['username_ortu']:
            cursor.execute("DELETE FROM users WHERE username = ? AND role = 'ortu'", (siswa['username_ortu'],))
        
        # 2. Kembalikan siswa ke pool Data Dasar tanpa menghapus riwayat progres mutaba'ah
        cursor.execute('''
            UPDATE siswa 
            SET id_guru = '', 
                id_guru_asli = '', 
                username_ortu = '', 
                tanggal_masuk = '' 
            WHERE id = ?
        ''', (id_siswa,))
        
        conn.commit()
        return jsonify({'status': 'success', 'pesan': 'Siswa berhasil dilepas dari kelompok. Data mutabaah historis dijamin tetap aman.'})
    except Exception as e:
        return jsonify({'status': 'error', 'pesan': str(e)})
    finally:
        conn.close()

@manajemen_bp.route('/api/manajemen/transfer_inval', methods=['POST'])
def transfer_inval():
    conn = get_db_connection()
    conn.execute("UPDATE siswa SET id_guru_asli = id_guru, id_guru = ? WHERE id = ?", (request.form.get('guru_tujuan'), request.form.get('id_siswa')))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})

@manajemen_bp.route('/api/manajemen/get_inval_saya', methods=['GET'])
def get_inval_saya():
    conn = get_db_connection()
    data = [dict(r) for r in conn.execute("SELECT id, nama, kelas, id_guru_asli FROM siswa WHERE id_guru = ? AND id_guru_asli != ''", (session.get('username'),)).fetchall()]
    conn.close()
    return jsonify(data)

@manajemen_bp.route('/api/manajemen/kembalikan_inval', methods=['POST'])
def kembalikan_inval():
    conn = get_db_connection()
    conn.execute("UPDATE siswa SET id_guru = id_guru_asli, id_guru_asli = '' WHERE id = ?", (request.form.get('id_siswa'),))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})

@manajemen_bp.route('/api/manajemen/izin_guru', methods=['POST'])
def izin_guru():
    kode = f"IZN-{generate_random_token(4)}"
    conn = get_db_connection()
    conn.execute("INSERT INTO izin_guru (tanggal, alasan, guru_pengganti, kode_izin, username_guru) VALUES (?, ?, ?, ?, ?)", 
                 (request.form.get('tanggal'), request.form.get('alasan'), request.form.get('guru_pengganti'), kode, session.get('username')))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success', 'kode': kode})

@manajemen_bp.route('/api/manajemen/get_riwayat_izin', methods=['GET'])
def get_riwayat_izin():
    conn = get_db_connection()
    data = [dict(r) for r in conn.execute("SELECT * FROM izin_guru WHERE username_guru = ? ORDER BY id DESC", (session.get('username'),)).fetchall()]
    conn.close()
    return jsonify(data)