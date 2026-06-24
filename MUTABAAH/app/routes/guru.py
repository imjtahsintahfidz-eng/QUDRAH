# app/routes/guru.py
import sqlite3
import os
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, session, request, redirect, url_for, flash, current_app

guru_bp = Blueprint('guru', __name__)

def get_db_connection():
    conn = sqlite3.connect('rapor.db')
    conn.row_factory = sqlite3.Row
    
    # AUTOMATION SCHEMA: Menyisipkan kolom nama_kelompok ke tabel users jika belum ada
    try:
        conn.execute("ALTER TABLE users ADD COLUMN nama_kelompok TEXT DEFAULT ''")
        conn.commit()
    except sqlite3.OperationalError:
        pass
        
    return conn

@guru_bp.app_context_processor
def inject_user_photo_global():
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

@guru_bp.route('/manajemen')
def manajemen():
    if 'username' not in session:
        return redirect(url_for('auth.login'))
    return render_template('guru/manajemen.html', active_page='manajemen')

@guru_bp.route('/mutabaah')
def mutabaah():
    if 'username' not in session:
        return redirect(url_for('auth.login'))
    return redirect(url_for('mutabaah.index'))

@guru_bp.route('/profil')
def profil():
    username_guru = session.get('username')
    if not username_guru: return redirect(url_for('auth.login'))
    conn = get_db_connection()
    user_data = conn.execute("SELECT username, email, tanggal_mengajar, foto_profil, nama_kelompok FROM users WHERE username = ?", (username_guru,)).fetchone()
    siswa_binaan = conn.execute("SELECT id, nama, kelas, nis_nisn, kelompok FROM siswa WHERE id_guru = ? ORDER BY nama ASC", (username_guru,)).fetchall()
    conn.close()
    return render_template('guru/profil.html', user=user_data, siswa_binaan=siswa_binaan, active_page='profil')

@guru_bp.route('/update_profil', methods=['POST'])
def update_profil():
    if 'username' not in session: return redirect(url_for('auth.login'))
    
    nama_kelompok_baru = request.form.get('nama_kelompok')
    email_baru = request.form.get('email')
    tanggal_baru = request.form.get('tanggal_mengajar')
    foto = request.files.get('foto_profil')
    nama_file_foto = None

    if foto and foto.filename != '':
        filename_aman = secure_filename(foto.filename)
        nama_file_foto = f"{session['username']}_{filename_aman}"
        upload_folder = os.path.join(current_app.static_folder, 'uploads')
        if not os.path.exists(upload_folder): os.makedirs(upload_folder)
        foto.save(os.path.join(upload_folder, nama_file_foto))

    conn = get_db_connection()
    if nama_file_foto:
        conn.execute('''
            UPDATE users SET email = ?, tanggal_mengajar = ?, foto_profil = ?, nama_kelompok = ? 
            WHERE username = ?
        ''', (email_baru, tanggal_baru, nama_file_foto, nama_kelompok_baru, session['username']))
    else:
        conn.execute('''
            UPDATE users SET email = ?, tanggal_mengajar = ?, nama_kelompok = ? 
            WHERE username = ?
        ''', (email_baru, tanggal_baru, nama_kelompok_baru, session['username']))
    conn.commit()
    conn.close()
    
    # FIX REVISI: Mengubah fallback redirect dari guru.dashboard ke dashboard_ringkasan.dashboard
    ref_url = request.referrer or url_for('dashboard_ringkasan.dashboard')
    return redirect(ref_url)

@guru_bp.route('/hapus_akun', methods=['GET', 'POST'])
def hapus_akun():
    if 'username' not in session: return redirect(url_for('auth.login'))
    conn = get_db_connection()
    conn.execute('DELETE FROM users WHERE username = ?', (session['username'],))
    conn.commit()
    conn.close()
    session.clear()
    return redirect(url_for('auth.login'))