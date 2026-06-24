document.addEventListener('DOMContentLoaded', function() {
    const modalEdit = document.getElementById('modalEditProfil');
    const btnBukaEdit = document.getElementById('btnBukaEdit');
    const btnTutupEdit = document.getElementById('btnTutupEdit');

    const modalHapus = document.getElementById('modalHapusAkunEx');
    const btnBukaHapus = document.getElementById('btnBukaHapus');
    const btnTutupHapus = document.getElementById('btnTutupHapus');
    const btnBatalHapus = document.getElementById('btnBatalHapus');
    const btnEksekusiHapus = document.getElementById('btnEksekusiHapus');
    const inputVerifikasi = document.getElementById('inputVerifikasiHapus');

    if (btnBukaEdit && modalEdit) {
        btnBukaEdit.addEventListener('click', function() {
            modalEdit.classList.add('active');
        });
    }

    if (btnTutupEdit && modalEdit) {
        btnTutupEdit.addEventListener('click', function() {
            modalEdit.classList.remove('active');
        });
    }

    if (btnBukaHapus && modalHapus) {
        btnBukaHapus.addEventListener('click', function() {
            modalHapus.classList.add('active');
            if (inputVerifikasi) inputVerifikasi.value = ""; 
            if (btnEksekusiHapus) {
                btnEksekusiHapus.disabled = true;
                btnEksekusiHapus.style.opacity = "0.5";
                btnEksekusiHapus.style.cursor = "not-allowed";
            }
        });
    }

    function tutupModalHapusAkun() {
        if (modalHapus) {
            modalHapus.classList.remove('active');
        }
    }

    if (btnTutupHapus) btnTutupHapus.addEventListener('click', tutupModalHapusAkun);
    if (btnBatalHapus) btnBatalHapus.addEventListener('click', tutupModalHapusAkun);

    if (inputVerifikasi && btnEksekusiHapus) {
        inputVerifikasi.addEventListener('input', function() {
            if (inputVerifikasi.value === "HAPUS AKUN SAYA") {
                btnEksekusiHapus.disabled = false;
                btnEksekusiHapus.style.opacity = "1";
                btnEksekusiHapus.style.cursor = "pointer";
            } else {
                btnEksekusiHapus.disabled = true;
                btnEksekusiHapus.style.opacity = "0.5";
                btnEksekusiHapus.style.cursor = "not-allowed";
            }
        });
    }

    if (btnEksekusiHapus) {
        btnEksekusiHapus.addEventListener('click', function() {
            window.location.href = "/hapus_akun";
        });
    }

    const inputFoto = document.getElementById('foto_profil');
    const previewFoto = document.getElementById('previewFoto');
    const ikonDefault = document.getElementById('ikonDefault');

    if (inputFoto) {
        inputFoto.addEventListener('change', function(event) {
            const file = event.target.files[0];
            if (file) {
                if (file.type.startsWith('image/')) {
                    const reader = new FileReader();
                    reader.onload = function(e) {
                        if (previewFoto) {
                            previewFoto.src = e.target.result;
                            previewFoto.style.display = 'block'; 
                        }
                        if (ikonDefault) {
                            ikonDefault.style.display = 'none'; 
                        }
                    }
                    reader.readAsDataURL(file); 
                } else {
                    alert("Mohon pilih file dengan format gambar (JPG, PNG, dll).");
                    inputFoto.value = ""; 
                }
            }
        });
    }

    window.addEventListener('click', function(e) {
        if (e.target === modalEdit) {
            modalEdit.classList.remove('active');
        }
        if (e.target === modalHapus) {
            tutupModalHapusAkun();
        }
    });
});