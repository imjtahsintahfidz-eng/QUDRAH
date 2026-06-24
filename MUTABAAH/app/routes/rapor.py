# app/routes/rapor.py
from flask import Blueprint, render_template, session, redirect, url_for, request, jsonify
import sqlite3
from datetime import datetime

rapor_bp = Blueprint('rapor', __name__)

def get_db_connection():
    conn = sqlite3.connect('rapor.db')
    conn.row_factory = sqlite3.Row
    return conn

# Fungsi otomatisasi pembuatan tabel riwayat rapor arsip sekolah
def inisialisasi_tabel_rapor():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS riwayat_rapor (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            siswa_id INTEGER,
            jenis_rapor TEXT,
            tanggal_cetak TEXT,
            tanggal_dibuat TEXT,
            FOREIGN KEY(siswa_id) REFERENCES siswa(id) ON DELETE CASCADE
        )
    ''')
    conn.commit()
    conn.close()

inisialisasi_tabel_rapor()

@rapor_bp.context_processor
def inject_user_photo_rapor():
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
            print(f"Error context processor rapor: {e}")
    return dict(foto_profil_url=foto_profil_url)

@rapor_bp.route('/rapor-madrasah')
def index():
    if 'username' not in session:
        return redirect(url_for('auth.login'))
        
    username_guru = session['username']
    conn = get_db_connection()
    
    daftar_siswa = conn.execute(
        "SELECT id, nama, kelas, nis_nisn FROM siswa WHERE id_guru = ? ORDER BY nama ASC", 
        (username_guru,)
    ).fetchall()
    
    conn.close()
    return render_template('guru/rapor.html', active_page='rapor', daftar_siswa=daftar_siswa)

# ─── API 1: SIMPAN ARSIP REKAMAN RAPOR BARU ───
@rapor_bp.route('/api/rapor/simpan', methods=['POST'])
def simpan_rapor():
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    siswa_id = data.get('siswa_id')
    jenis_rapor = data.get('jenis_rapor')
    tanggal_cetak = data.get('tanggal_cetak')
    tanggal_dibuat = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    if not siswa_id or not jenis_rapor or not tanggal_cetak:
        return jsonify({'error': 'Parameter tidak lengkap'}), 400

    conn = get_db_connection()
    try:
        # Cek apakah tipe rapor yang sama sudah pernah dibuat untuk siswa ini
        ada = conn.execute('SELECT id FROM riwayat_rapor WHERE siswa_id = ? AND jenis_rapor = ?', (siswa_id, jenis_rapor)).fetchone()
        if ada:
            return jsonify({'error': f'Rapor {jenis_rapor} untuk siswa ini sudah ada di dalam list kanan. Silakan hapus terlebih dahulu jika ingin membuat ulang.'}), 400

        conn.execute('''
            INSERT INTO riwayat_rapor (siswa_id, jenis_rapor, tanggal_cetak, tanggal_dibuat)
            VALUES (?, ?, ?, ?)
        ''', (siswa_id, jenis_rapor, tanggal_cetak, tanggal_dibuat))
        conn.commit()
        return jsonify({'success': True, 'message': 'Dokumen rapor berhasil dibuat dan diarsipkan!'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

# ─── API 2: AMBIL DAFTAR RIWAYAT RAPOR PER SISWA ───
@rapor_bp.route('/api/rapor/list', methods=['GET'])
def list_riwayat_rapor():
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    siswa_id = request.args.get('siswa_id')
    if not siswa_id:
        return jsonify([])

    conn = get_db_connection()
    rows = conn.execute('''
        SELECT id, jenis_rapor, tanggal_cetak, tanggal_dibuat 
        FROM riwayat_rapor WHERE siswa_id = ? ORDER BY id DESC
    ''', (siswa_id,)).fetchall()
    conn.close()
    
    return jsonify([dict(r) for r in rows])

# ─── API 3: HAPUS ARSIP RAPOR TERTENTU ───
@rapor_bp.route('/api/rapor/hapus/<int:rapor_id>', methods=['DELETE'])
def hapus_rapor(rapor_id):
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM riwayat_rapor WHERE id = ?', (rapor_id,))
        conn.commit()
        return jsonify({'success': True, 'message': 'Arsip dokumen rapor berhasil dihapus.'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

# ─── API 4: RENDER DATA NILAI KHUSUS UNTUK LEMBAR CETAK PRINT ───
@rapor_bp.route('/api/rapor/generate-lembar', methods=['GET'])
def generate_lembar_rapor():
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    siswa_id = request.args.get('siswa_id')
    jenis_rapor = request.args.get('jenis_rapor')
    
    if not siswa_id or not jenis_rapor:
        return jsonify({'error': 'Missing parameters'}), 400
        
    conn = get_db_connection()
    try:
        siswa = conn.execute('SELECT s.*, u.nama_kelompok, u.username AS nama_guru FROM siswa s JOIN users u ON s.id_guru = u.username WHERE s.id = ?', (siswa_id,)).fetchone()
        if not siswa: return jsonify({'error': 'Siswa tidak ditemukan'}), 404

        logs = conn.execute('''
            SELECT capaian_hafalan, nilai_tahsin, catatan, tanggal, kategori, jumlah_ayat
            FROM progres_tahsin WHERE siswa_id = ? AND kategori = ?
            ORDER BY tanggal ASC, id ASC
        ''', (siswa_id, jenis_rapor)).fetchall()

        tahsin_list = []
        tahfidz_list = []
        total_ayat_dihafal = 0
        surah_unik_set = set()

        for log in logs:
            entry = {
                'tanggal': log['tanggal'],
                'materi': log['capaian_hafalan'] or '-',
                'nilai': log['nilai_tahsin'].split('|')[0].strip() if log['nilai_tahsin'] else '-',
                'catatan': log['catatan'] or '-'
            }
            
            materi_lower = (log['capaian_hafalan'] or "").lower()
            
            # Deteksi ketat kata kunci khas pembelajaran dasar/Tahsin
            is_materi_tahsin = any(keyword in materi_lower for keyword in ["tahsin", "jilid", "jild", "iqro", "iqra", "halaman", "hal", "tajwid", "ghorib"])
            
            if is_materi_tahsin:
                tahsin_list.append(entry)
            else:
                # REVISI LURUS: Jika tidak mengandung unsur kata kunci Tahsin, otomatis masuk ke kelompok Tahfidz
                tahfidz_list.append(entry)
                total_ayat_dihafal += int(log['jumlah_ayat'] or 0)
                if log['capaian_hafalan']:
                    surah_unik_set.add(log['capaian_hafalan'].strip())

        return jsonify({
            'meta': {
                'nama': siswa['nama'], 'kelas': siswa['kelas'], 'nis_nisn': siswa['nis_nisn'] or '-',
                'halaqoh': siswa['nama_kelompok'] or '-', 'guru': siswa['nama_guru'].capitalize(),
                'semester': jenis_rapor, 'tahun_ajaran': '2026/2027'
            },
            'statistik': { 'total_ayat': total_ayat_dihafal, 'total_surah': len(surah_unik_set) },
            'tahsin': tahsin_list, 'tahfidz': tahfidz_list
        })
    except Exception as e: return jsonify({'error': str(e)}), 500
    finally: conn.close()

# Tambahkan rute baru ini di bagian bawah file app/routes/rapor.py

@rapor_bp.route('/api/rapor/generate-batch', methods=['POST'])
def generate_batch_rapor():
    if 'username' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    siswa_ids = data.get('siswa_ids', [])
    jenis_rapor = data.get('jenis_rapor')
    tanggal_cetak = data.get('tanggal_cetak')
    
    if not siswa_ids or not jenis_rapor or not tanggal_cetak:
        return jsonify({'error': 'Parameter pencetakan massal tidak lengkap.'}), 400
        
    conn = get_db_connection()
    batch_data_result = []
    
    try:
        for s_id in siswa_ids:
            # 1. VALIDASI KETAT: Cek apakah siswa ini punya dokumen di tipe & tanggal cetak yang SAMA
            arsip = conn.execute('''
                SELECT id FROM riwayat_rapor 
                WHERE siswa_id = ? AND jenis_rapor = ? AND tanggal_cetak = ?
            ''', (s_id, jenis_rapor, tanggal_cetak)).fetchone()
            
            if not arsip:
                # Jika tidak cocok, tarik nama siswa untuk memberikan notifikasi error spesifik
                info_siswa = conn.execute('SELECT nama FROM siswa WHERE id = ?', (s_id,)).fetchone()
                nama_siswa = info_siswa['nama'] if info_siswa else f"ID {s_id}"
                return jsonify({
                    'error': f'Gagal Cetak Bersamaan! Siswa bernama "{nama_siswa}" belum memiliki arsip dokumen untuk kategori "{jenis_rapor}" dengan tanggal pembuatan "${tanggal_cetak}". Pastikan anak ini dibuatkan dan disimpan rapornya terlebih dahulu pada list tengah.'
                }), 400
            
            # 2. Jika validasi lolos, kumpulkan data nilai untuk dimasukkan ke antrean print
            siswa = conn.execute('''
                SELECT s.*, u.nama_kelompok, u.username AS nama_guru 
                FROM siswa s JOIN users u ON s.id_guru = u.username 
                WHERE s.id = ?
            ''', (s_id,)).fetchone()
            
            logs = conn.execute('''
                SELECT capaian_hafalan, nilai_tahsin, catatan, tanggal, kategori, jumlah_ayat
                FROM progres_tahsin WHERE siswa_id = ? AND kategori = ?
                ORDER BY tanggal ASC, id ASC
            ''', (s_id, jenis_rapor)).fetchall()
            
            tahsin_list = []
            tahfidz_list = []
            total_ayat_dihafal = 0
            surah_unik_set = set()
            
            for log in logs:
                entry = {
                    'tanggal': log['tanggal'],
                    'materi': log['capaian_hafalan'] or '-',
                    'nilai': log['nilai_tahsin'].split('|')[0].strip() if log['nilai_tahsin'] else '-',
                    'catatan': log['catatan'] or '-'
                }
                materi_lower = (log['capaian_hafalan'] or "").lower()
                is_materi_tahsin = any(k in materi_lower for k in ["tahsin", "jilid", "jild", "iqro", "iqra", "halaman", "hal", "tajwid", "ghorib"])
                
                if is_materi_tahsin:
                    tahsin_list.append(entry)
                else:
                    tahfidz_list.append(entry)
                    total_ayat_dihafal += int(log['jumlah_ayat'] or 0)
                    if log['capaian_hafalan']:
                        surah_unik_set.add(log['capaian_hafalan'].strip())
                        
            batch_data_result.append({
                'meta': {
                    'nama': siswa['nama'], 'kelas': siswa['kelas'], 'nis_nisn': siswa['nis_nisn'] or '-',
                    'halaqoh': siswa['nama_kelompok'] or '-', 'guru': siswa['nama_guru'].capitalize(),
                    'semester': jenis_rapor, 'tahun_ajaran': '2026/2027', 'tanggal_cetak': tanggal_cetak
                },
                'statistik': { 'total_ayat': total_ayat_dihafal, 'total_surah': len(surah_unik_set) },
                'tahsin': tahsin_list, 'tahfidz': tahfidz_list
            })
            
        return jsonify({'success': True, 'batch_data': batch_data_result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()