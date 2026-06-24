# app/routes/auth.py
import sqlite3
from flask import Blueprint, render_template, request, flash, redirect, url_for, session
# BARU: Mengimpor modul enkripsi bawaan Flask
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        role = request.form['role']

        try:
            conn = sqlite3.connect('rapor.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # AMAN: Kueri hanya memfilter berdasarkan username dan role saja
            cursor.execute("SELECT * FROM users WHERE username=? AND role=?", (username, role))
            user = cursor.fetchone()
            conn.close()

            # AMAN: Memverifikasi password teks polos dengan kode hash di database
            if user and check_password_hash(user['password'], password):
                session['username'] = username
                session['role'] = role
                if role == 'guru':
                    return redirect(url_for('dashboard_ringkasan.dashboard'))
                elif role == 'ortu':
                    return redirect(url_for('ortu.dashboard'))
            else:
                flash('Username, Password, atau Peran tidak sesuai.', 'error')
        except sqlite3.Error as e:
             flash('Terjadi kesalahan pada database.', 'error')

    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        kode_rahasia = request.form['kode_rahasia']

        if kode_rahasia != 'TAHSIN-2026':
            flash('❌ Kode Pendaftaran Sekolah tidak valid!', 'error')
            return render_template('register.html')

        try:
            # AMAN: Mengubah password guru menjadi hash sebelum disimpan
            hashed_password = generate_password_hash(password)
            
            conn = sqlite3.connect('rapor.db')
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, 'guru')", 
                (username, email, hashed_password)
            )
            conn.commit()
            conn.close()
            flash('✅ Akun Guru berhasil dibuat!', 'success')
            return redirect(url_for('auth.login'))
        except sqlite3.IntegrityError:
            flash('Username atau Email sudah digunakan.', 'error')
            
    return render_template('register.html')

@auth_bp.route('/hapus-akun')
def hapus_akun():
    if 'username' not in session: return redirect(url_for('auth.login'))
    
    conn = sqlite3.connect('rapor.db')
    conn.execute("DELETE FROM users WHERE username = ?", (session['username'],))
    conn.commit()
    conn.close()
    session.pop('username', None)
    flash('Akun berhasil dihapus.', 'success')
    return redirect(url_for('auth.login'))

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))