from flask import Blueprint, render_template, session, request, redirect, url_for, jsonify
import sqlite3
from datetime import datetime

# Impor data referensi terupdate
from app.data.referensi_materi import TAHSIN_MATERIALS, QURAN_SURAHS, QURAN_SURAHS_META

mutabaah_bp = Blueprint('mutabaah', __name__)

def get_db_connection():
    conn = sqlite3.connect('rapor.db')
    conn.row_factory = sqlite3.Row
    
    # PROTEKSI DATABASE AUTOMATION: Menambahkan kolom jumlah_ayat jika belum tersedia
    try:
        conn.execute("ALTER TABLE progres_tahsin ADD COLUMN jumlah_ayat INTEGER DEFAULT 0")
        conn.commit()
    except sqlite3.OperationalError:
        pass # Kolom sudah terbentuk sebelumnya, abaikan rintangan
        
    # KUNCI SEJARAH AUTOMATION: Menambahkan kolom id_guru (TEXT) untuk merekam username ustadz/ah pencatat
    try:
        conn.execute("ALTER TABLE progres_tahsin ADD COLUMN id_guru TEXT;")
        conn.commit()
    except sqlite3.OperationalError:
        pass # Kolom sudah ada, abaikan rintangan
        
    return conn

@mutabaah_bp.context_processor
def inject_user_photo_mutabaah():
    foto_profil_url = None
    if 'username' in session:
        username = session['username']
        try:
            conn = get_db_connection()
            user_data = conn.execute("SELECT foto_profil FROM users WHERE username = ?", (username,)).fetchone()
            conn.close()
            if user_data and user_data['foto_profil']:
                foto_profil_url = url_for('static', filename='uploads/' + user_data['foto_profil'])
            else:
                foto_profil_url = f'https://ui-avatars.com/api/?name={username}&background=random'
        except Exception as e:
            print(f"Error context processor mutabaah: {e}")
    return dict(foto_profil_url=foto_profil_url)

@mutabaah_bp.route('/jurnal-mutabaah')
def index():
    if 'username' not in session:
        return redirect(url_for('auth.login'))
        
    username_guru = session['username']
    conn = get_db_connection()
    
    # REVISI: Menghapus filter id_guru_asli agar siswa titipan (inval) yang 
    # memiliki id_guru = username_guru saat ini otomatis ikut muncul di lembar jurnal
    daftar_siswa = conn.execute(
        "SELECT id, nama, kelas, id_guru_asli FROM siswa WHERE id_guru = ? ORDER BY nama ASC", 
        (username_guru,)
    ).fetchall()
    
    conn.close()
    return render_template('guru/mutabaah.html', active_page='mutabaah', daftar_siswa=daftar_siswa)

# ==========================================================================
# UPDATE: MENYEDIAKAN METADATA BATAS AYAT SURAH KE JAVASCRIPT FRONTEND
# ==========================================================================
@mutabaah_bp.route('/api/mutabaah/metadata', methods=['GET'])
def get_metadata_materi():
    return jsonify({
        'tahsin': TAHSIN_MATERIALS,
        'quran': QURAN_SURAHS,
        'quran_meta': QURAN_SURAHS_META # Dikirim agar JS tahu batas max ayat
    })

# ==========================================================================
# UPDATE API: PROSES SIMPAN MASSAL MENDUKUNG INPUT KOLOM JUMLAH AYAT HARIAN
# ==========================================================================
@mutabaah_bp.route('/api/mutabaah/simpan_jurnal', methods=['POST'])
def simpan_jurnal():
    username_guru = session.get('username')
    if not username_guru: return jsonify({'status': 'error', 'pesan': 'Sesi habis'})

    data_json = request.json
    jurnal_data = data_json.get('jurnal_data', [])

    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        guru = cursor.execute("SELECT id FROM users WHERE username = ?", (username_guru,)).fetchone()
        if not guru: return jsonify({'status': 'error', 'pesan': 'Otoritas guru tidak dikenali'})
        guru_id_int = guru['id']
        
        for item in jurnal_data:
            s_id = item.get('siswa_id')
            tanggal = item.get('tanggal')
            tipe = item.get('tipe')
            materi = item.get('materi')
            kesalahan = int(item.get('kesalahan', 0))
            jml_ayat = int(item.get('jumlah_ayat', 0)) # Menangkap parameter jumlah ayat baru
            saran = item.get('saran')

            # Rumus Kalkulasi Kuantitas Predikat Evaluasi
            if kesalahan <= 1:
                predikat = "Mumtaz (ممتاز)"
            elif 2 <= kesalahan <= 3:
                predikat = "Jayyid Jiddan (جيد جداً)"
            elif kesalahan == 4:
                predikat = "Jayyid (جيد)"
            elif kesalahan == 5:
                predikat = "Hasbuk / Maqbul (مقبول)"
            else:
                predikat = "Naqish / Rasib (راسب)"

            siswa = cursor.execute("SELECT kelas FROM siswa WHERE id = ?", (s_id,)).fetchone()
            kelas_rekam = siswa['kelas'] if siswa else ''

            # Penyusunan visual string riwayat nilai kombinasi
            if tipe == "Mutaba'ah Tahfidz":
                nilai_final_str = f"{predikat} | {jml_ayat} Ayat | {kesalahan}x Salah"
            else:
                nilai_final_str = f"{predikat} | {kesalahan}x Salah"

            # KUNCI SEJARAH: Memasukkan data username_guru ke kolom id_guru sebagai jejak rekam permanen pengajar
            cursor.execute('''
                INSERT INTO progres_tahsin (
                    siswa_id, tanggal, capaian_hafalan, nilai_tahsin, catatan, guru_id, kelas_rekam, tahun_ajaran, kategori, jumlah_ayat, id_guru
                ) VALUES (?, ?, ?, ?, ?, ?, ?, '2026/2027', ?, ?, ?)
            ''', (s_id, tanggal, materi, nilai_final_str, saran, guru_id_int, kelas_rekam, tipe, jml_ayat, username_guru))
            
        conn.commit()
        return jsonify({'status': 'success', 'pesan': '✅ Lembar Kerja Jurnal Berhasil Dikunci Ke Database!'})
    except Exception as e:
        conn.rollback()
        return jsonify({'status': 'error', 'pesan': str(e)})
    finally:
        conn.close()

# ==========================================================================
# KUNCI SEJARAH: Mengambil rekapitulasi murni berdasarkan guru pencatat riil
# ==========================================================================
@mutabaah_bp.route('/api/mutabaah/get_rekap_all', methods=['GET'])
def get_rekap_all():
    username_guru = session.get('username')
    if not username_guru: return jsonify([])
    
    # Menangkap parameter tipe (default adalah 'aktual')
    tipe_rekap = request.args.get('tipe', 'aktual')
    conn = get_db_connection()
    
    if tipe_rekap == 'arsip':
        # 🗂️ ARSIP RIWAYAT: Record dibuat oleh Anda, tapi siswanya sudah pindah ke guru lain / keluar kelompok
        query = '''
            SELECT p.id, p.siswa_id, s.nama, s.kelas, p.tanggal, p.kategori, p.capaian_hafalan, p.nilai_tahsin, p.catatan, p.jumlah_ayat
            FROM progres_tahsin p JOIN siswa s ON p.siswa_id = s.id
            WHERE p.id_guru = ? AND (s.id_guru != ? OR s.id_guru IS NULL OR s.id_guru = '')
            ORDER BY p.id DESC
        '''
        data = [dict(r) for r in conn.execute(query, (username_guru, username_guru)).fetchall()]
    else:
        # 📊 RIWAYAT AKTUAL: Record dari seluruh siswa yang SAAT INI resmi berada di bawah binaan Anda
        query = '''
            SELECT p.id, p.siswa_id, s.nama, s.kelas, p.tanggal, p.kategori, p.capaian_hafalan, p.nilai_tahsin, p.catatan, p.jumlah_ayat
            FROM progres_tahsin p JOIN siswa s ON p.siswa_id = s.id
            WHERE s.id_guru = ? ORDER BY p.id DESC
        '''
        data = [dict(r) for r in conn.execute(query, (username_guru,)).fetchall()]
        
    conn.close()
    return jsonify(data)

@mutabaah_bp.route('/api/mutabaah/hapus_riwayat', methods=['POST'])
def hapus_riwayat():
    username_guru = session.get('username')
    if not username_guru: return jsonify({'status': 'error', 'pesan': 'Sesi habis'})
    
    id_progres = request.form.get('id_progres')
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # OTORITAS GANDA: 
        # Guru lama bisa menghapus jika p.id_guru == username_guru (di Arsip)
        # Guru baru bisa menghapus jika s.id_guru == username_guru (di Rekap Aktual)
        check_query = '''
            SELECT p.id 
            FROM progres_tahsin p JOIN siswa s ON p.siswa_id = s.id
            WHERE p.id = ? AND (p.id_guru = ? OR s.id_guru = ?)
        '''
        allowed = cursor.execute(check_query, (id_progres, username_guru, username_guru)).fetchone()
        
        if allowed:
            cursor.execute("DELETE FROM progres_tahsin WHERE id = ?", (id_progres,))
            conn.commit()
            return jsonify({'status': 'success', 'pesan': '✅ Riwayat mutabaah berhasil dihapus secara permanen!'})
        return jsonify({'status': 'error', 'pesan': 'Otoritas tidak valid untuk menghapus data ini.'})
    except Exception as e:
        return jsonify({'status': 'error', 'pesan': str(e)})
    finally:
        conn.close()