# app/routes/dashboard_ringkasan.py
from flask import Blueprint, render_template, session, redirect, url_for, request, jsonify
import sqlite3
import random # BARU: Untuk acak kalimat motivasi
from datetime import datetime
from app.data.kalimat_motivasi import DAFTAR_MOTIVASI # BARU: Impor daftar 50 nasihat

dashboard_ringkasan_bp = Blueprint('dashboard_ringkasan', __name__)

def get_db_connection():
    conn = sqlite3.connect('rapor.db')
    conn.row_factory = sqlite3.Row
    return conn

@dashboard_ringkasan_bp.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('auth.login'))
        
    username_guru = session['username']
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        user = cursor.execute("SELECT * FROM users WHERE username = ?", (username_guru,)).fetchone()
        
        buka_modal_institusi = False
        if user and not user['nama_kelompok']:
            buka_modal_institusi = True
            
        # 1. PROSES KALKULASI DATA WIDGET STATISTIK
        total_siswa = cursor.execute('''
            SELECT COUNT(*) as count FROM siswa 
            WHERE id_guru = ? AND (id_guru_asli = '' OR id_guru_asli IS NULL)
        ''', (username_guru,)).fetchone()['count']
        
        total_inval = cursor.execute('''
            SELECT COUNT(*) as count FROM siswa 
            WHERE id_guru = ? AND id_guru_asli != '' AND id_guru_asli IS NOT NULL
        ''', (username_guru,)).fetchone()['count']
        
        hari_ini = datetime.now().strftime("%Y-%m-%d")
        setoran_hari_ini = cursor.execute('''
            SELECT COUNT(*) as count FROM progres_tahsin 
            WHERE id_guru = ? AND tanggal = ?
        ''', (username_guru, hari_ini)).fetchone()['count']
        
        siswa_binaan = cursor.execute("SELECT id FROM siswa WHERE id_guru = ?", (username_guru,)).fetchall()
        siswa_perhatian_count = 0
        
        for s in siswa_binaan:
            jurnal_terakhir = cursor.execute('''
                SELECT nilai_tahsin FROM progres_tahsin 
                WHERE siswa_id = ? 
                ORDER BY tanggal DESC, id DESC LIMIT 3
            ''', (s['id'],)).fetchall()
            
            if not jurnal_terakhir: 
                continue
                
            hitung_rasib = 0
            for j in jurnal_terakhir:
                txt_nilai = j['nilai_tahsin'] or ""
                if any(x in txt_nilai for x in ['Hasbuk', 'Maqbul', 'Naqish', 'Rasib']): 
                    hitung_rasib += 1
                    
            is_darurat = (hitung_rasib >= 3 and len(jurnal_terakhir) == 3)
            txt_nilai_terbaru = jurnal_terakhir[0]['nilai_tahsin'] or ""
            if is_darurat or any(x in txt_nilai_terbaru for x in ['Hasbuk', 'Maqbul', 'Naqish', 'Rasib']):
                siswa_perhatian_count += 1
                
        stats = {
            'total_siswa': total_siswa,
            'total_inval': total_inval,
            'setoran_hari_ini': setoran_hari_ini,
            'siswa_perhatian': siswa_perhatian_count
        }
        
    except Exception as e:
        print(f"❌ EROR MODUL DASHBOARD RINGKASAN BACKEND: {e}")
        stats = {'total_siswa': 0, 'total_inval': 0, 'setoran_hari_ini': 0, 'siswa_perhatian': 0}
    finally:
        conn.close()
        
    # BARU: Ambil satu kalimat motivasi islami secara acak dari database array
    kata_motivasi_pilihan = random.choice(DAFTAR_MOTIVASI)
        
    return render_template(
        'guru/dashboard_ringkasan.html', 
        user=user, 
        buka_modal_institusi=buka_modal_institusi,
        stats=stats,
        kata_motivasi=kata_motivasi_pilihan, # BARU: Disuntikkan ke HTML
        active_page='dashboard_ringkasan'
    )