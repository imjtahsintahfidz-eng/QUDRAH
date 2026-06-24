import os
from flask import Flask
from dotenv import load_dotenv

# Memuat variabel lingkungan dari berkas .env secara otomatis
load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # AMANKAN SECRET_KEY: Mengambil nilai dari Environment Variable
    # Jika tidak diatur di sistem atau berkas .env, sistem akan menggunakan fallback teks default (hanya aman untuk development lokal)
    app.config['SECRET_KEY'] = os.environ.get(
        'SECRET_KEY', 
        'default_secret_key_lokal_jangan_gunakan_di_production_12345'
    )

    # Import Blueprint Lama & Baru
    from app.routes.auth import auth_bp
    from app.routes.guru import guru_bp
    from app.routes.manajemen import manajemen_bp
    from app.routes.ortu import ortu_bp
    from app.routes.mutabaah import mutabaah_bp
    from app.routes.analisis import analisis_bp  # Baru
    from app.routes.rapor import rapor_bp        # Baru
    from app.routes.dashboard_ringkasan import dashboard_ringkasan_bp

    # Registrasi Blueprint ke Core Flask
    app.register_blueprint(auth_bp)
    app.register_blueprint(guru_bp)
    app.register_blueprint(manajemen_bp)
    app.register_blueprint(ortu_bp)
    app.register_blueprint(mutabaah_bp)
    app.register_blueprint(analisis_bp)          # Baru
    app.register_blueprint(rapor_bp)             # Baru
    app.register_blueprint(dashboard_ringkasan_bp)

    return app