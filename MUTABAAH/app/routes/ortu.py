# app/routes/ortu.py
from flask import Blueprint, render_template, session, redirect, url_for, request, jsonify
import sqlite3
import re

ortu_bp = Blueprint('ortu', __name__)

def get_db_connection():
    conn = sqlite3.connect('rapor.db')
    conn.row_factory = sqlite3.Row
    return conn

@ortu_bp.route('/ortu/dashboard')
def dashboard():
    username_ortu = session.get('username')
    if not username_ortu or session.get('role') != 'ortu':
        return redirect(url_for('auth.login'))
        
    conn = get_db_connection()
    try:
        anak = conn.execute("SELECT * FROM siswa WHERE username_ortu = ?", (username_ortu,)).fetchone()
        
        progres = []
        guru_pembina = None
        list_kelas_history = []
        list_tingkat_sekolah = []
        stats_hafalan = {'total_ayat': 0, 'total_surah': 0}
        radar_darurat = {'perlu_perhatian': False, 'materi_bermasalah': []}
        
        if anak:
            guru_pembina = conn.execute(
                "SELECT username, email, nama_kelompok FROM users WHERE username = ?", 
                (anak['id_guru'],)
            ).fetchone()
            
            # 1. Mengambil sejarah kelas historis milik anak sendiri
            kelas_rows = conn.execute(
                "SELECT DISTINCT kelas_rekam FROM progres_tahsin WHERE siswa_id = ? AND kelas_rekam != '' AND kelas_rekam IS NOT NULL",
                (anak['id'],)
            ).fetchall()
            list_kelas_history = [r['kelas_rekam'] for r in kelas_rows]
            if anak['kelas'] not in list_kelas_history:
                list_kelas_history.append(anak['kelas'])
            
            # 2. BARU: Ekstraksi angka tingkatan murni (e.g., "4" dari "4 Huzaifah") untuk filter komparasi sekelas
            all_kelas_siswa = conn.execute("SELECT DISTINCT kelas FROM siswa WHERE kelas != '' AND kelas IS NOT NULL").fetchall()
            for r in all_kelas_siswa:
                txt_kelas = r['kelas'].strip()
                match = re.match(r'^(\d+)', txt_kelas) # Ambil angka di depan string
                tingkat = match.group(1) if match else txt_kelas.split()[0]
                if tingkat and tingkat not in list_tingkat_sekolah:
                    list_tingkat_sekolah.append(tingkat)
            # Urutkan tingkatan kelas secara sekuensial
            list_tingkat_sekolah.sort(key=lambda x: int(x) if x.isdigit() else x)
            
            # Kalkulasi akumulasi hafalan
            total_ayat_row = conn.execute('''
                SELECT SUM(jumlah_ayat) as total FROM progres_tahsin 
                WHERE siswa_id = ? AND kategori = "Mutaba'ah Tahfidz"
            ''', (anak['id'],)).fetchone()
            stats_hafalan['total_ayat'] = total_ayat_row['total'] if total_ayat_row['total'] else 0
            
            total_surah_row = conn.execute('''
                SELECT COUNT(DISTINCT capaian_hafalan) as total FROM progres_tahsin 
                WHERE siswa_id = ? AND kategori = "Mutaba'ah Tahfidz"
            ''', (anak['id'],)).fetchone()
            stats_hafalan['total_surah'] = total_surah_row['total'] if total_surah_row['total'] else 0
            
            # Radar evaluasi berkala
            jurnal_terakhir = conn.execute('''
                SELECT tanggal, kategori, capaian_hafalan, nilai_tahsin, catatan 
                FROM progres_tahsin WHERE siswa_id = ? 
                ORDER BY tanggal DESC, id DESC LIMIT 3
            ''', (anak['id'],)).fetchall()
            
            if jurnal_terakhir:
                hitung_rasib = 0
                for j in jurnal_terakhir:
                    txt_nilai = j['nilai_tahsin'] or ""
                    if any(x in txt_nilai for x in ['Hasbuk', 'Maqbul', 'Naqish', 'Rasib']):
                        hitung_rasib += 1
                        
                is_darurat = (hitung_rasib >= 3 and len(jurnal_terakhir) == 3)
                txt_nilai_terbaru = jurnal_terakhir[0]['nilai_tahsin'] or ""
                
                if is_darurat or any(x in txt_nilai_terbaru for x in ['Hasbuk', 'Maqbul', 'Naqish', 'Rasib']):
                    radar_darurat['perlu_perhatian'] = True
                    for j in jurnal_terakhir:
                        t_nilai = j['nilai_tahsin'] or ""
                        if any(x in t_nilai for x in ['Hasbuk', 'Maqbul', 'Naqish', 'Rasib']):
                            radar_darurat['materi_bermasalah'].append({
                                'tanggal': j['tanggal'],
                                'jenis': j['kategori'],
                                'materi': j['capaian_hafalan'],
                                'nilai': j['nilai_tahsin'].split('|')[0],
                                'catatan': j['catatan']
                            })

            progres = conn.execute('''
                SELECT capaian_hafalan AS capaian, nilai_tahsin AS nilai, catatan, tanggal, kelas_rekam AS kelas, kategori AS tipe_jurnal 
                FROM progres_tahsin WHERE siswa_id = ? ORDER BY id DESC
            ''', (anak['id'],)).fetchall()
            
        return render_template(
            'ortu/dashboard_ortu.html', 
            anak=anak, 
            progres=progres, 
            guru=guru_pembina,
            list_kelas=list_kelas_history,
            list_tingkat=list_tingkat_sekolah, # Kirim list angka murni ke drop-down modal
            stats=stats_hafalan,
            radar=radar_darurat
        )
    except Exception as e:
        print(f"❌ Error dashboard ortu: {e}")
        return redirect(url_for('auth.login'))
    finally:
        conn.close()

@ortu_bp.route('/api/ortu/filter-riwayat')
def filter_riwayat():
    username_ortu = session.get('username')
    if not username_ortu: return jsonify({'error': 'Unauthorized'}), 401
        
    kelas_opt = request.args.get('kelas', '').strip()
    tgl_opt = request.args.get('tanggal', '').strip()
    tipe_opt = request.args.get('tipe', '').strip()
    
    conn = get_db_connection()
    try:
        anak = conn.execute("SELECT id FROM siswa WHERE username_ortu = ?", (username_ortu,)).fetchone()
        if not anak: return jsonify([])
            
        query = '''
            SELECT capaian_hafalan AS capaian, nilai_tahsin AS nilai, catatan, tanggal, kelas_rekam AS kelas, kategori AS tipe_jurnal 
            FROM progres_tahsin WHERE siswa_id = ?
        '''
        params = [anak['id']]
        
        if kelas_opt:
            query += " AND kelas_rekam = ?"
            params.append(kelas_opt)
        if tgl_opt:
            query += " AND tanggal = ?"
            params.append(tgl_opt)
        if tipe_opt:
            query += " AND kategori = ?"
            params.append(tipe_opt)
            
        query += " ORDER BY id DESC"
        rows = conn.execute(query, params).fetchall()
        return jsonify([dict(r) for r in rows])
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

# ==========================================================================
# REVISI: API LEADERBOARD DENGAN MATCHING STRIC OPERATOR LIKE TINGKATAN MURNI
# ==========================================================================
@ortu_bp.route('/api/ortu/ranking-leaderboard')
def api_ranking_leaderboard():
    username_ortu = session.get('username')
    if not username_ortu: return jsonify([])
    scope = request.args.get('scope', 'kelompok')
    kelas_opt = request.args.get('kelas', '').strip() 
    
    conn = get_db_connection()
    try:
        anak = conn.execute("SELECT id, id_guru FROM siswa WHERE username_ortu = ?", (username_ortu,)).fetchone()
        if not anak: return jsonify([])
            
        where_clause = "WHERE p.kategori = 'Mutaba''ah Tahfidz'"
        params = []
        
        if scope == 'kelompok':
            where_clause += " AND p.id_guru = ?"
            params.append(anak['id_guru'])
            
        if kelas_opt: 
            # REVISI UTAMA: Menggunakan LIKE agar kelas 4 Ahmad, 4 Huzaifah, 4 Ali digabung menjadi satu tingkatan
            where_clause += " AND s.kelas LIKE ?"
            params.append(f"{kelas_opt}%")
            
        query = f'''
            SELECT s.id AS siswa_id, s.nama, s.kelas, 
                   COUNT(DISTINCT p.capaian_hafalan) as total_surah,
                   SUM(p.jumlah_ayat) as total_ayat_dihafal
            FROM progres_tahsin p JOIN siswa s ON p.siswa_id = s.id
            {where_clause}
            GROUP BY p.siswa_id
            ORDER BY total_surah DESC, total_ayat_dihafal DESC
        '''
        rows = conn.execute(query, params).fetchall()
        
        output = []
        for r in rows:
            d = dict(r)
            d['is_anak'] = (r['siswa_id'] == anak['id'])
            output.append(d)
            
        return jsonify(output)
    except Exception as e:
        return jsonify([])
    finally:
        conn.close()