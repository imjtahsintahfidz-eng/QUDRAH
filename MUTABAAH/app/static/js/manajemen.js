// app/static/js/manajemen.js

let globalSiswaData = [];
let globalBinaanData = []; // Menampung list kelompok binaan secara terpusat
let daftarCalonBinaan = []; 
let daftarGuru = [];

document.addEventListener("DOMContentLoaded", () => {
    loadDataSiswaDasar();
    loadDaftarGuru();

    // ─── UTAMA: DETEKTOR OTOMATIS UPLOAD FILE CSV ───
    const csvInput = document.getElementById("csv-file-input");
    if (csvInput) {
        csvInput.addEventListener("change", function(e) {
            const file = e.target.files[0];
            if (!file) return;

            const formData = new FormData();
            formData.append('file', file);

            // Memberikan notifikasi awal agar pengguna tahu proses sedang berjalan
            alert("Sedang memproses file CSV, mohon tunggu...");

            fetch("/api/manajemen/upload_csv", {
                method: "POST",
                body: formData
            })
            .then(res => res.json())
            .then(data => {
                alert(data.pesan);
                loadDataSiswaDasar(); // Memperbarui daftar murid di kolom kiri otomatis
                csvInput.value = "";  // Meriset form input agar bisa dipakai kembali
            })
            .catch(err => {
                console.error("Upload error:", err);
                alert("Gagal terhubung dengan server. Periksa terminal Flask Anda.");
            });
        });
    }

    const formTambah = document.getElementById("form-tambah-siswa");
    if(formTambah) {
        formTambah.addEventListener("submit", (e) => {
            e.preventDefault();
            fetch("/api/manajemen/tambah_siswa", { method: "POST", body: new FormData(formTambah) })
            .then(res => res.json()).then(() => { 
                alert("Siswa sukses ditambah manual!"); 
                formTambah.reset(); 
                formTambah.style.display = "none";
                loadDataSiswaDasar(); 
            });
        });
    }

    const formEdit = document.getElementById("form-edit-siswa");
    if(formEdit) {
        formEdit.addEventListener("submit", (e) => {
            e.preventDefault();
            fetch("/api/manajemen/edit_siswa", { method: "POST", body: new FormData(formEdit) })
            .then(res => res.json()).then((data) => {
                alert("Data siswa berhasil diperbarui di database!");
                loadDataSiswaDasar();
            });
        });
    }

    const formIzin = document.getElementById("form-izin");
    if(formIzin) {
        formIzin.addEventListener("submit", (e) => {
            e.preventDefault();
            fetch("/api/manajemen/izin_guru", { method: "POST", body: new FormData(formIzin) })
            .then(res => res.json()).then(data => { 
                alert(`Izin diajukan! Kode Anda: ${data.kode}`); 
                formIzin.reset(); 
                loadIzinHistory(); 
            });
        });
    }
});

// Control display panel menu utama manajemen
function showPanel(panelId) {
    document.querySelectorAll('.action-panel').forEach(p => p.style.display = 'none');
    if (panelId !== 'none') {
        const panel = document.getElementById(panelId);
        if (panelId === 'panel-izin-guru') { panel.style.display = 'flex'; } else { panel.style.display = 'block'; }
        
        if(panelId === 'panel-buat-kelompok') {
            loadBinaanLengkap();
            loadInvalSiswa();
        }
        if(panelId === 'panel-izin-guru') loadIzinHistory();
    }
}

// --- BAGIAN 1: SISTEM DASAR (Kiri & Tengah) ---
function loadDataSiswaDasar() {
    fetch("/api/manajemen/get_siswa").then(res => res.json()).then(data => { globalSiswaData = data; renderStudentList(data); });
}

function renderStudentList(data) {
    const listContainer = document.getElementById("student-list");
    if(data.length === 0) {
        listContainer.innerHTML = '<li style="text-align:center; padding:15px; color:#888;">Data tidak ditemukan/sudah dibina.</li>';
        return;
    }
    listContainer.innerHTML = data.map(s => `
        <li onclick="selectSiswa('${s.id}')">
            <div class="siswa-name">${s.nama}</div>
            <div class="siswa-meta">Kelas: ${s.kelas} ${s.nis_nisn ? '| NISN: '+s.nis_nisn : ''}</div>
        </li>
    `).join('');
}

function filterSiswa() {
    const q = document.getElementById("search-siswa").value.toLowerCase();
    renderStudentList(globalSiswaData.filter(s => s.nama.toLowerCase().includes(q) || (s.nis_nisn && s.nis_nisn.toLowerCase().includes(q))));
}

function selectSiswa(id) {
    const s = globalSiswaData.find(x => String(x.id) === String(id));
    if(s) {
        document.getElementById("edit-id-siswa").value = s.id;
        document.getElementById("edit-nama").value = s.nama;
        document.getElementById("edit-kelas").value = s.kelas;
        document.getElementById("edit-nis").value = s.nis_nisn || "";
        document.getElementById("empty-state-edit").style.display = "none";
        document.getElementById("form-edit-siswa").style.display = "block";
    }
}

function konfirmasiHapus() {
    const id = document.getElementById("edit-id-siswa").value;
    const nama = document.getElementById("edit-nama").value;
    if(!id) return;
    if(confirm(`⚠️ PERINGATAN KRITIS:\nApakah Anda yakin ingin menghapus "${nama}" secara permanen?`)) {
        const fd = new FormData(); fd.append('id_siswa', id);
        fetch("/api/manajemen/hapus_siswa", { method: "POST", body: fd })
        .then(res => res.json()).then(() => {
            alert("Data terhapus dari database.");
            document.getElementById("form-edit-siswa").style.display = "none";
            document.getElementById("empty-state-edit").style.display = "block";
            loadDataSiswaDasar();
        });
    }
}

// --- BAGIAN 2: SELEKSI CALON BINAAN BARU (Kanan) ---
function tambahKeCalonBinaan() {
    const id = document.getElementById("edit-id-siswa").value;
    const nama = document.getElementById("edit-nama").value;
    if(daftarCalonBinaan.find(x => x.id === id)) { alert("Siswa sudah ada di daftar!"); return; }
    daftarCalonBinaan.push({id, nama});
    renderCalonBinaan();
}

// Menampilkan list siswa calon binaan yang akan diconfirm ke kelompok
function renderCalonBinaan() {
    document.getElementById("calon-binaan-list").innerHTML = daftarCalonBinaan.map((s, i) => `
        <li><span>${s.nama}</span> <button class="btn-remove-siswa" onclick="daftarCalonBinaan.splice(${i},1); renderCalonBinaan();"><i class="fas fa-times-circle"></i></button></li>
    `).join('');
    document.getElementById("btn-konfirmasi-binaan").disabled = daftarCalonBinaan.length === 0;
}

function prosesKonfirmasiBinaan() {
    fetch("/api/manajemen/konfirmasi_binaan", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ siswa_ids: daftarCalonBinaan.map(s => s.id) })
    }).then(res => res.json()).then(data => {
        let text = "🎉 AKUN ORANG TUA BERHASIL DI-GENERATE:\n\n";
        data.data.forEach(ak => text += `Siswa: ${ak.nama}\nID: ${ak.user}\nPass: ${ak.pass}\n-------------------------\n`);
        alert(text);
        daftarCalonBinaan = []; renderCalonBinaan();
        document.getElementById("form-edit-siswa").style.display = "none";
        document.getElementById("empty-state-edit").style.display = "block";
        loadDataSiswaDasar();
    });
}

// --- BAGIAN 3: INTERAKSI KELOLA KELOMPOK, SEARCH & FILTER UTAMA ---
function loadDaftarGuru() {
    fetch("/api/manajemen/get_guru_list").then(res => res.json()).then(data => {
        daftarGuru = data;
        let options = '<option value="">--Pilih Guru--</option>' + data.map(g => `<option value="${g.username}">${g.username}</option>`).join('');
        document.getElementById("select-guru-izin").innerHTML = options;
    });
}

function loadBinaanLengkap() {
    fetch("/api/manajemen/get_binaan_lengkap").then(res => res.json()).then(data => {
        globalBinaanData = data;
        buildBinaanClassDropdown(data); 
        filterBinaan(); 
    });
}

function buildBinaanClassDropdown(data) {
    const dropdown = document.getElementById("filter-binaan-kelas");
    if(!dropdown) return;
    const listKelasUnik = [...new Set(data.map(s => s.kelas))].sort();
    dropdown.innerHTML = '<option value="all">Semua Kelas ▼</option>' + 
                          listKelasUnik.map(k => `<option value="${k}">Kelas ${k}</option>`).join('');
}

function filterBinaan() {
    const keyword = document.getElementById("search-binaan").value.toLowerCase();
    const kelasPilihan = document.getElementById("filter-binaan-kelas").value;
    const tipeSort = document.getElementById("sort-binaan").value;

    let hasilFilter = globalBinaanData.filter(s => {
        const cocokNama = s.nama.toLowerCase().includes(keyword);
        const cocokKelas = (kelasPilihan === "all" || String(s.kelas) === String(kelasPilihan));
        return cocokNama && cocokKelas;
    });

    if (tipeSort === "nama-asc") {
        hasilFilter.sort((a, b) => a.nama.localeCompare(b.nama));
    } else if (tipeSort === "nama-desc") {
        hasilFilter.sort((a, b) => b.nama.localeCompare(a.nama));
    } else if (tipeSort === "tanggal-desc") {
        hasilFilter.sort((a, b) => (b.tanggal_masuk || "").localeCompare(b.tanggal_masuk || ""));
    } else if (tipeSort === "tanggal-asc") {
        hasilFilter.sort((a, b) => (a.tanggal_masuk || "").localeCompare(b.tanggal_masuk || ""));
    }

    renderBinaanLengkapTable(hasilFilter);
}

function renderBinaanLengkapTable(data) {
    const tbody = document.getElementById("tbody-binaan-lengkap");
    if(!tbody) return;

    if(data.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:12px; color:#888; font-style:italic;">Tidak ada data siswa kelompok binaan yang cocok.</td></tr>';
        return;
    }

    let optionsGuruInval = '<option value="">-Pilih Inval-</option>' + daftarGuru.map(g => `<option value="${g.username}">${g.username}</option>`).join('');
    
    tbody.innerHTML = data.map(s => `
        <tr>
            <td style="font-weight:600; padding: 4px 8px !important;">${s.nama} <span style="color:#64748b; font-size: 0.72rem; font-weight:500; margin-left:4px;">(${s.kelas})</span></td>
            <td style="padding: 4px 8px !important;"><span style="background:#e0f2fe; color:#0369a1; padding:1px 5px; border-radius:4px; font-weight:600; font-size:0.75rem;">${s.username_ortu}</span></td>
            <td style="padding: 4px 8px !important;"><span style="background:#fef08a; color:#a16207; padding:1px 5px; border-radius:4px; font-weight:600; font-family:monospace; font-size:0.75rem;">${s.password || '-'}</span></td>
            <td style="padding: 4px 8px !important; color:#475569; font-size:0.75rem;"><i class="far fa-calendar-alt"></i> ${s.tanggal_masuk || '-'}</td>
            <td style="padding: 4px 8px !important;">
                <div style="display:flex; align-items:center; justify-content:center; gap:5px; flex-wrap: nowrap;">
                    <button class="btn-glass-small" style="background:#ef4444; padding: 2px 6px; height: 22px; margin:0; font-size:0.7rem;" onclick="hapusDariKelompok('${s.id}')">Keluarkan</button>
                    <div style="display:inline-flex; align-items:center; gap:2px; background:#f8fafc; border:1px solid #cbd5e1; padding:1px 3px; border-radius:4px;">
                        <select id="inval-sel-${s.id}" style="padding:1px; border:none; background:transparent; font-size:0.7rem; height:18px; outline:none; max-width:90px; color:#334155; font-weight:600;">${optionsGuruInval}</select>
                        <button class="btn-glass-small" style="background:#f59e0b; padding: 2px 5px; height: 18px; margin:0; font-size:0.68rem;" onclick="transferInval('${s.id}')">Titip</button>
                    </div>
                </div>
            </td>
        </tr>
    `).join('');
}

function hapusDariKelompok(id) {
    if(!confirm("Keluarkan siswa ini? Akun Token Ortu nya akan dihapus permanen.")) return;
    const fd = new FormData(); fd.append('id_siswa', id);
    fetch("/api/manajemen/hapus_dari_kelompok", { method: "POST", body: fd }).then(() => { loadBinaanLengkap(); loadDataSiswaDasar(); });
}

function transferInval(id) {
    const guru = document.getElementById(`inval-sel-${id}`).value;
    if(!guru) { alert("Pilih guru tujuan inval!"); return; }
    const fd = new FormData(); fd.append('id_siswa', id); fd.append('guru_tujuan', guru);
    fetch("/api/manajemen/transfer_inval", { method: "POST", body: fd }).then(() => { alert("Siswa dititipkan sementara!"); loadBinaanLengkap(); });
}

// --- BAGIAN 4: RIWAYAT IZIN GURU ---
let riwayatIzinGlobal = [];
function loadIzinHistory() {
    fetch("/api/manajemen/get_riwayat_izin").then(res => res.json()).then(data => { riwayatIzinGlobal = data; renderIzinHistory(data); });
}

function renderIzinHistory(data) {
    document.getElementById("riwayat-izin-container").innerHTML = data.map(iz => `
        <div style="background:#f8fafc; padding:12px; border-radius:8px; border-left:4px solid #3b82f6; margin-bottom:10px;">
            <div style="display:flex; justify-content:space-between;"><strong>${iz.tanggal}</strong><span style="background:#1e293b; color:white; padding:2px 8px; border-radius:12px; font-size:0.75rem;">${iz.kode_izin}</span></div>
            <p style="margin:5px 0; font-size:0.9rem;">${iz.alasan}</p><small style="color:#64748b;">Pengganti: ${iz.guru_pengganti}</small>
        </div>
    `).join('');
}

function filterIzin() {
    const q = document.getElementById("search-izin").value.toLowerCase();
    renderIzinHistory(riwayatIzinGlobal.filter(i => i.alasan.toLowerCase().includes(q) || i.kode_izin.toLowerCase().includes(q)));
}

// --- BAGIAN 5: PANEL INVAL (RENDERING DI BAWAH KELOLA KELOMPOK) ---
function loadInvalSiswa() {
    fetch("/api/manajemen/get_inval_saya").then(res => res.json()).then(data => {
        const tbody = document.getElementById("tbody-inval-siswa");
        if(!tbody) return;

        if(data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" style="text-align:center; color:#94a3b8; font-style:italic; padding:12px;">Tidak ada siswa titipan untuk Anda saat ini.</td></tr>';
            return;
        }

        tbody.innerHTML = data.map(s => `
            <tr>
                <td style="font-weight:600; color:#1e293b; padding: 4px 8px !important;">${s.nama}</td>
                <td style="padding: 4px 8px !important;">${s.kelas}</td>
                <td style="padding: 4px 8px !important;"><span style="background:#e0e7ff; color:#4f46e5; padding:2px 6px; border-radius:4px; font-weight:600; font-size:0.72rem;">${s.id_guru_asli}</span></td>
                <td style="text-align:center; padding: 4px 8px !important;">
                    <button class="btn-glass-small" style="background:#10b981; color:white; padding: 2px 8px; height: 22px; font-size:0.7rem; margin:0;" onclick="kembalikanInval('${s.id}')">
                        <i class="fas fa-undo"></i> Kembalikan
                    </button>
                </td>
            </tr>
        `).join('');
    });
}

function kembalikanInval(id) {
    if(!confirm("Kembalikan pengawasan siswa ke guru asli?")) return;
    const fd = new FormData(); fd.append('id_siswa', id);
    fetch("/api/manajemen/kembalikan_inval", { method: "POST", body: fd }).then(() => loadInvalSiswa());
}