# app/routes/analisis.py
from flask import Blueprint, render_template, session, redirect, url_for, jsonify, request
import sqlite3
from datetime import datetime
from app.data.referensi_materi import QURAN_SURAHS

analisis_bp = Blueprint('analisis', __name__)

def get_db_connection():
    conn = sqlite3.connect('rapor.db')
    conn.row_factory = sqlite3.Row
    return conn

@analisis_bp.context_processor
def inject_user_photo_analisis():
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
            print(f"Error context processor: {e}")
    return dict(foto_profil_url=foto_profil_url)

@analisis_bp.route('/analisis-perkembangan')
def index():
    if 'username' not in session:
        return redirect(url_for('auth.login'))
    
    username_guru = session['username']
    conn = get_db_connection()
    # KUNCI SEJARAH & INVALID: Membuka akses untuk siswa kandung maupun siswa titipan (inval)
    semua_siswa = conn.execute(
        "SELECT id, nama, kelas FROM siswa WHERE id_guru = ? ORDER BY nama ASC",
        (username_guru,)
    ).fetchall()
    conn.close()
    
    return render_template('guru/analisis.html', active_page='analisis', quran_surahs=QURAN_SURAHS, semua_siswa=semua_siswa)

@analisis_bp.route('/api/analisis/grafik-hafalan')
def api_grafik_hafalan():
    timeframe = request.args.get('timeframe', 'hari')     
    metric = request.args.get('metric', 'ayat')           
    
    conn = get_db_connection()
    col_select = "SUM(p.jumlah_ayat)" if metric == "ayat" else "COUNT(p.id)"
    
    if timeframe == 'pekan':
        time_select = "strftime('%Y-W%W', p.tanggal)"
    elif timeframe == 'bulan':
        time_select = "strftime('%Y-%m', p.tanggal)"
    else:
        time_select = "p.tanggal"
        
    query = f'''
        SELECT COALESCE(u.nama_kelompok, 'Tanpa Nama') as nama_grup,
               {time_select} as periode, 
               {col_select} as total
        FROM progres_tahsin p 
        JOIN users u ON p.id_guru = u.username
        WHERE p.kategori = "Mutaba'ah Tahfidz"
        GROUP BY periode, nama_grup 
        ORDER BY periode ASC
    '''
    rows = conn.execute(query).fetchall()
    conn.close()
    
    set_labels_unik = sorted(list(set([r['periode'] for r in rows])))
    set_grup_unik = list(set([r['nama_grup'] for r in rows]))
    
    peta_matriks = {g: {l: 0 for l in set_labels_unik} for g in set_grup_unik}
    for r in rows:
        peta_matriks[r['nama_grup']][r['periode']] = r['total']
        
    datasets_output = []
    for grup in set_grup_unik:
        datasets_output.append({
            'group_name': grup,
            'data': [peta_matriks[grup][lbl] for lbl in set_labels_unik]
        })
        
    return jsonify({'labels': set_labels_unik, 'datasets': datasets_output})

# ==========================================================================
# REVISI UTAMA: DETAIL BREAKDOWN REKOR PER-SURAT GURU
# ==========================================================================
@analisis_bp.route('/api/analisis/grafik-siswa')
def api_grafik_siswa():
    siswa_id = request.args.get('siswa_id')
    timeframe = request.args.get('timeframe', 'hari') 
    if not siswa_id: 
        return jsonify({'labels': [], 'totals': [], 'rekor': None})
        
    conn = get_db_connection()
    
    if timeframe == 'pekan':
        time_select = "strftime('%Y-W%W', tanggal)"
    elif timeframe == 'bulan':
        time_select = "strftime('%Y-%m', tanggal)"
    else:
        time_select = "tanggal"
        
    query = f'''
        SELECT {time_select} as periode, SUM(jumlah_ayat) as total_ayat
        FROM progres_tahsin 
        WHERE siswa_id = ? AND kategori = "Mutaba'ah Tahfidz" 
        GROUP BY periode ORDER BY periode ASC LIMIT 30
    '''
    rows = conn.execute(query, (siswa_id,)).fetchall()
    
    # 1. Cari angka mutlak jumlah ayat terbanyak dalam sekali setoran
    rekor_row = conn.execute('''
        SELECT jumlah_ayat 
        FROM progres_tahsin 
        WHERE siswa_id = ? AND kategori = "Mutaba'ah Tahfidz"
        ORDER BY jumlah_ayat DESC LIMIT 1
    ''', (siswa_id,)).fetchone()
    
    rekor_data = None
    if rekor_row and rekor_row['jumlah_ayat'] > 0:
        max_ayat = rekor_row['jumlah_ayat']
        
        # 2. Ambil daftar seluruh surat beserta JUMLAH AYAT TERTINGGI yang pernah dicapai pada surat tersebut
        detail_rows = conn.execute('''
            SELECT capaian_hafalan as surah, MAX(jumlah_ayat) as max_ayat_surah
            FROM progres_tahsin
            WHERE siswa_id = ? AND kategori = "Mutaba'ah Tahfidz" AND jumlah_ayat > 0
            GROUP BY capaian_hafalan
            ORDER BY max_ayat_surah DESC, capaian_hafalan ASC
        ''', (siswa_id,)).fetchall()
        
        detail_list = [dict(r) for r in detail_rows]
        
        rekor_data = {
            'ayat': max_ayat,
            'details': detail_list
        }
        
    conn.close()
    return jsonify({
        'labels': [r['periode'] for r in rows], 
        'totals': [r['total_ayat'] for r in rows],
        'rekor': rekor_data
    })

@analisis_bp.route('/api/analisis/ranking-siswa')
def api_ranking_siswa():
    username_guru = session.get('username')
    filter_scope = request.args.get('scope', 'kelompok')
    limit_val = request.args.get('limit', 'all')
    tipe_ranking = request.args.get('tipe', 'avg_ayat') 
    
    conn = get_db_connection()
    where_clause = "WHERE p.kategori = 'Mutaba''ah Tahfidz'"
    params = []
    if filter_scope == 'kelompok':
        where_clause += " AND p.id_guru = ?"
        params.append(username_guru)
        
    if tipe_ranking == 'surah_terbanyak':
        query = f'''
            SELECT s.nama, s.kelas, 
                   COUNT(DISTINCT p.capaian_hafalan) as kolom_metrik_utama,
                   SUM(p.jumlah_ayat) as total_ayat_dihafal
            FROM progres_tahsin p JOIN siswa s ON p.siswa_id = s.id
            {where_clause} 
            GROUP BY p.siswa_id 
            ORDER BY kolom_metrik_utama DESC, total_ayat_dihafal DESC
        '''
    else:
        query = f'''
            SELECT s.nama, s.kelas, 
                   ROUND(AVG(p.jumlah_ayat), 1) as kolom_metrik_utama,
                   SUM(p.jumlah_ayat) as total_ayat_dihafal
            FROM progres_tahsin p JOIN siswa s ON p.siswa_id = s.id
            {where_clause} 
            GROUP BY p.siswa_id 
            ORDER BY kolom_metrik_utama DESC, total_ayat_dihafal DESC
        '''
        
    if limit_val != 'all':
        query += f" LIMIT {int(limit_val)}"
        
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@analisis_bp.route('/api/analisis/kehadiran-harian')
def api_kehadiran_harian():
    username_guru = session.get('username')
    bulan_pilihan = request.args.get('bulan', datetime.now().strftime("%Y-%m"))
    conn = get_db_connection()
    semua_siswa = conn.execute("SELECT id, nama, kelas FROM siswa WHERE id_guru = ? ORDER BY nama ASC", (username_guru,)).fetchall()
    total_hari_halaqoh_row = conn.execute("SELECT COUNT(DISTINCT p.tanggal) as total_hari FROM progres_tahsin p WHERE p.id_guru = ? AND strftime('%Y-%m', p.tanggal) = ?", (username_guru, bulan_pilihan)).fetchone()
    total_hari_halaqoh = total_hari_halaqoh_row['total_hari'] if total_hari_halaqoh_row else 0
    hasil_presensi = []
    for s in semua_siswa:
        hari_hadir_row = conn.execute("SELECT COUNT(DISTINCT tanggal) as hadir FROM progres_tahsin WHERE siswa_id = ? AND strftime('%Y-%m', tanggal) = ?", (s['id'], bulan_pilihan)).fetchone()
        hadir_count = hari_hadir_row['hadir'] if hari_hadir_row else 0
        persentase = round((hadir_count / total_hari_halaqoh) * 100) if total_hari_halaqoh > 0 else 100
        hasil_presensi.append({'nama': s['nama'], 'kelas': s['kelas'], 'hadir': hadir_count, 'total_hari': total_hari_halaqoh, 'persentase': f"{persentase}%"})
    conn.close()
    return jsonify(hasil_presensi)

@analisis_bp.route('/api/analisis/siswa-perhatian')
def api_siswa_perhatian():
    username_guru = session.get('username')
    conn = get_db_connection()
    siswa_binaan = conn.execute("SELECT id, nama, kelas FROM siswa WHERE id_guru = ?", (username_guru,)).fetchall()
    data_output = []
    for s in siswa_binaan:
        jurnal_terakhir = conn.execute("SELECT id, tanggal, kategori, capaian_hafalan, nilai_tahsin, catatan FROM progres_tahsin WHERE siswa_id = ? ORDER BY tanggal DESC, id DESC LIMIT 3", (s['id'],)).fetchall()
        if not jurnal_terakhir: continue
        hitung_rasib = 0
        for j in jurnal_terakhir:
            txt_nilai = j['nilai_tahsin'] or ""
            if any(x in txt_nilai for x in ['Hasbuk', 'Maqbul', 'Naqish', 'Rasib']): hitung_rasib += 1
        is_darurat = (hitung_rasib >= 3 and len(jurnal_terakhir) == 3)
        j_terbaru = jurnal_terakhir[0]
        txt_nilai_terbaru = j_terbaru['nilai_tahsin'] or ""
        if is_darurat or any(x in txt_nilai_terbaru for x in ['Hasbuk', 'Maqbul', 'Naqish', 'Rasib']):
            data_output.append({'nama': s['nama'], 'kelas': s['kelas'], 'tanggal': j_terbaru['tanggal'], 'kategori': j_terbaru['kategori'], 'capaian_hafalan': j_terbaru['capaian_hafalan'], 'nilai_tahsin': j_terbaru['nilai_tahsin'], 'catatan': j_terbaru['catatan'], 'is_consecutive_rasib': is_darurat})
    conn.close()
    return jsonify(sorted(data_output, key=lambda k: k['tanggal'], reverse=True))

@analisis_bp.route('/api/analisis/ketuntasan-surah')
def api_ketuntasan_surah():
    surah_pilihan = request.args.get('surah', '').strip()
    conn = get_db_connection()
    query = 'SELECT s.nama, s.kelas, p.tanggal, p.nilai_tahsin FROM progres_tahsin p JOIN siswa s ON p.siswa_id = s.id WHERE p.kategori = "Tasmi\' Surat" AND p.capaian_hafalan = ? ORDER BY p.tanggal DESC'
    rows = conn.execute(query, (surah_pilihan,)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])