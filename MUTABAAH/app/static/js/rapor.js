// app/static/js/rapor.js

let idSiswaTerpilihRapor = null;
let namaSiswaTerpilihRapor = "";
let kelasSiswaTerpilihRapor = "";
let nisnSiswaTerpilihRapor = "";
let raporZoomFactor = 0.55;

// Variabel Penjaga Index Slider Carousel Monitor
let activeSlideIndex = 0;
let totalSlidesCount = 0;

function filterSiswaRapor() {
    const query = document.getElementById("search-rapor-siswa").value.toLowerCase();
    const rumpunKelas = document.getElementById("filter-rumpun-kelas").value; 
    const items = document.querySelectorAll("#ul-siswa-rapor li");
    
    items.forEach(item => {
        const text = item.textContent.toLowerCase();
        const subKelasText = item.querySelector(".siswa-meta").textContent.toLowerCase(); 
        
        const cocokQuery = text.includes(query);
        let cocokRumpun = true;
        if (rumpunKelas) {
            cocokRumpun = subKelasText.includes("kelas " + rumpunKelas);
        }
        item.style.display = (cocokQuery && cocokRumpun) ? "flex" : "none";
    });
}

function pilihSiswaRapor(id, nama, kelas, nisn) {
    idSiswaTerpilihRapor = id;
    namaSiswaTerpilihRapor = nama;
    kelasSiswaTerpilihRapor = kelas;
    nisnSiswaTerpilihRapor = nisn;

    document.querySelectorAll("#ul-siswa-rapor li").forEach(li => li.classList.remove("active"));
    const liAktif = document.getElementById(`li-siswa-${id}`);
    if(liAktif) liAktif.classList.add("active");

    document.getElementById("input-rapor-jenis").disabled = false;
    document.getElementById("input-rapor-tanggal").disabled = false;
    document.getElementById("btn-buat-rapor").disabled = false;

    document.getElementById("info-siswa-rapor-box").innerHTML = `
        <div style="margin-bottom:2px;"><strong>Nama Santri:</strong> <span style="color:#2D4262;">${nama}</span></div>
        <div style="margin-bottom:2px;"><strong>Kelas Aktif:</strong> Kelas ${kelas}</div>
        <div><strong>Nomor NIS / NISN:</strong> ${nisn}</div>
    `;

    const namaBulan = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"];
    const d = new Date();
    document.getElementById("input-rapor-tanggal").value = `Jakarta, ${d.getDate()} ${namaBulan[d.getMonth()]} ${d.getFullYear()}`;

    muatListArsipRaporKanan();
}

function muatListArsipRaporKanan() {
    if (!idSiswaTerpilihRapor) return;
    const ulArsip = document.getElementById("ul-arsip-rapor-siswa");
    ulArsip.innerHTML = '<li style="color:#64748b; font-size:0.75rem;">Memuat daftar arsip...</li>';

    fetch(`/api/rapor/list?siswa_id=${idSiswaTerpilihRapor}`)
    .then(res => res.json())
    .then(data => {
        if (!data || data.length === 0) {
            ulArsip.innerHTML = '<li style="border-left:3px solid #73605B; color:#73605B; font-size:0.74rem; font-weight:600;">Belum ada arsip rapor untuk siswa ini.</li>';
            return;
        }

        ulArsip.innerHTML = data.map(item => `
            <li style="border-left:3px solid #2D4262; padding:8px 10px; margin-bottom:6px; display:flex; justify-content:space-between; align-items:center; background:#ffffff; border:1px solid #e2e8f0; border-left:4px solid #2D4262; border-radius:4px;">
                <div style="flex:1; min-width:0; padding-right:8px;">
                    <div style="font-weight:700; color:#363237; font-size:0.78rem;">${item.jenis_rapor}</div>
                    <div style="font-size:0.65rem; color:#73605B; font-weight:600;"><i class="far fa-calendar-alt"></i> Tgl Cetak: ${item.tanggal_cetak}</div>
                </div>
                <div style="display:flex; gap:4px; flex-shrink:0;">
                    <button type="button" class="btn-glass-small" style="background:#2D4262; padding:2px 6px; font-size:0.68rem;" onclick="bukaPopupCetakTunggalDirect('${item.jenis_rapor}', '${item.tanggal_cetak}')">
                        <i class="fas fa-eye"></i> Lihat / Print
                    </button>
                    <button type="button" class="btn-glass-small" style="background:#73605B; padding:2px 6px; font-size:0.68rem;" onclick="eksekusiHapusRapor('${item.id}')">
                        <i class="fas fa-trash-alt"></i> Hapus
                    </button>
                </div>
            </li>
        `).join('');
    });
}

function eksekusiSimpanRapor() {
    if (!idSiswaTerpilihRapor) return;
    const jenis = document.getElementById("input-rapor-jenis").value;
    const tanggal = document.getElementById("input-rapor-tanggal").value.trim();

    if (!tanggal) {
        alert("⚠️ Kolom tanggal pembuatan rapor tidak boleh kosong!");
        return;
    }

    fetch('/api/rapor/simpan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ siswa_id: idSiswaTerpilihRapor, jenis_rapor: jenis, tanggal_cetak: tanggal })
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) { alert(data.error); return; }
        alert("🎉 " + data.message);
        muatListArsipRaporKanan();
    })
    .catch(err => alert("Gagal menyimpan dokumen rapor: " + err));
}

function bukaPopupCetakBersamaan() {
    const chks = document.querySelectorAll(".chk-batch-print-siswa:checked");
    if (chks.length === 0) {
        alert("⚠️ Mohon centang beberapa santri terlebih dahulu pada kotak sebelah kanan nama!");
        return;
    }
    const ulList = document.getElementById("lbl-batch-nama-siswa-list");
    ulList.innerHTML = "";
    chks.forEach(chk => { ulList.innerHTML += `<li>${chk.getAttribute('data-nama')}</li>`; });

    const namaBulan = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"];
    const d = new Date();
    document.getElementById("batch-input-tanggal").value = `Jakarta, ${d.getDate()} ${namaBulan[d.getMonth()]} ${d.getFullYear()}`;
    document.getElementById("modal-popup-batch-config").classList.add("active");
}

function tutupPopupBatchConfig() { document.getElementById("modal-popup-batch-config").classList.remove("active"); }

function eksekusiValidasiDanCetakBatch() {
    const chks = document.querySelectorAll(".chk-batch-print-siswa:checked");
    const arrIds = Array.from(chks).map(c => parseInt(c.value));
    const jenis = document.getElementById("batch-input-jenis").value;
    const tanggal = document.getElementById("batch-input-tanggal").value.trim();

    if(!tanggal) { alert("⚠️ Tanggal pencocokan arsip tidak boleh kosong!"); return; }

    fetch('/api/rapor/generate-batch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ siswa_ids: arrIds, jenis_rapor: jenis, tanggal_cetak: tanggal })
    })
    .then(res => res.json())
    .then(resData => {
        if (resData.error) { alert(resData.error); return; }

        tutupPopupBatchConfig();
        document.getElementById("modal-popup-print-rapor").style.display = "flex";
        document.getElementById("modal-popup-print-rapor").classList.add("active");
        
        const container = document.getElementById("rapor-viewport-container");
        container.innerHTML = "";

        resData.batch_data.forEach(data => {
            container.innerHTML += buatTemplateHtmlLembarFolio(data, tanggal);
        });

        activeSlideIndex = 0;
        manajemenKontrolSlideCarousel();
    })
    .catch(err => alert("Gagal memproses validasi batch: " + err));
}

function bukaPopupCetakTunggalDirect(jenisRapor, tanggalCetak) {
    if (!idSiswaTerpilihRapor) return;

    fetch(`/api/rapor/generate-lembar?siswa_id=${idSiswaTerpilihRapor}&jenis_rapor=${encodeURIComponent(jenisRapor)}`)
    .then(res => res.json())
    .then(data => {
        if(data.error) { alert(data.error); return; }
        
        document.getElementById("modal-popup-print-rapor").style.display = "flex";
        document.getElementById("modal-popup-print-rapor").classList.add("active");
        
        const container = document.getElementById("rapor-viewport-container");
        container.innerHTML = buatTemplateHtmlLembarFolio(data, tanggalCetak);

        activeSlideIndex = 0;
        manajemenKontrolSlideCarousel();
    })
    .catch(err => alert("Gagal memuat dokumen: " + err));
}

// ─── REVISI MUTLAK: KONTROL KLASIFIKASI MEDIA DENGAN CLASSLIST (ANTI GAGAL PRINT) ───
function manajemenKontrolSlideCarousel() {
    const canvases = document.querySelectorAll(".folio-paper-preview-canvas");
    const navBox = document.getElementById("nav-carousel-rapor");
    const lblIndex = document.getElementById("lbl-carousel-index");
    
    totalSlidesCount = canvases.length;
    
    if (totalSlidesCount > 1) {
        navBox.style.display = "flex";
        lblIndex.innerText = `Siswa ${activeSlideIndex + 1} dari ${totalSlidesCount}`;
    } else {
        navBox.style.display = "none";
    }

    // Menggunakan classList (bukan inline style) agar aturan @media print bisa membatalkan penyembunyian saat dicetak!
    canvases.forEach((canvas, idx) => {
        if (idx === activeSlideIndex) {
            canvas.classList.add("active-slide");
        } else {
            canvas.classList.remove("active-slide");
        }
    });

    eksekusiFitLayar();
}

function slideSebelumnya() {
    if (activeSlideIndex > 0) {
        activeSlideIndex--;
        manajemenKontrolSlideCarousel();
    }
}

function slideBerikutnya() {
    if (activeSlideIndex < totalSlidesCount - 1) {
        activeSlideIndex++;
        manajemenKontrolSlideCarousel();
    }
}

function buatTemplateHtmlLembarFolio(data, tglCetak) {
    const rowsTahfidz = data.tahfidz.length === 0 
        ? '<tr><td colspan="4" style="text-align:center; color:#73605B; font-style:italic; padding:10px;">Tidak ada rekam progres ujian Tahfidz untuk kategori periode ini.</td></tr>'
        : data.tahfidz.map(row => `<tr><td style="font-weight:600; color:#73605B;">${row.tanggal}</td><td style="font-weight:700; color:#363237;">${row.materi}</td><td style="text-align:center; font-weight:800; color:#2D4262;">${row.nilai}</td><td>${row.catatan}</td></tr>`).join('');

    const rowsTahsin = data.tahsin.length === 0 
        ? '<tr><td colspan="4" style="text-align:center; color:#73605B; font-style:italic; padding:10px;">Tidak ada rekam progres ujian Tahsin untuk kategori periode ini.</td></tr>'
        : data.tahsin.map(row => `<tr><td style="font-weight:600; color:#73605B;">${row.tanggal}</td><td style="font-weight:700; color:#363237;">${row.materi}</td><td style="text-align:center; font-weight:800; color:#2D4262;">${row.nilai}</td><td>${row.catatan}</td></tr>`).join('');

    return `
        <div class="folio-paper-preview-canvas">
            <div class="rapor-kop-header">
                <h2>E-Rapor Smart Al-Qur'an Berkelanjutan</h2>
                <h3>Pusat Evaluasi Pendidikan Tahsin & Tahfidzul Qur'an</h3>
                <p>Sekretariat Administrasi Halaqoh Pusat Data Akademik Pendidikan Terpadu</p>
            </div>
            <div class="rapor-title-document"><h4>Laporan Capaian Hasil Belajar Santri (Rapor)</h4></div>
            <div class="rapor-meta-student-grid">
                <div>
                    <div class="meta-col-line"><span class="field-label">Nama Santri</span>: &nbsp;<span class="field-value">${data.meta.nama}</span></div>
                    <div class="meta-col-line"><span class="field-label">NIS / NISN</span>: &nbsp;<span class="field-value">${data.meta.nis_nisn}</span></div>
                    <div class="meta-col-line"><span class="field-label">Tingkat Kelas</span>: &nbsp;<span class="field-value">Kelas ${data.meta.kelas}</span></div>
                </div>
                <div>
                    <div class="meta-col-line"><span class="field-label">Grup Halaqoh</span>: &nbsp;<span class="field-value">${data.meta.halaqoh}</span></div>
                    <div class="meta-col-line"><span class="field-label">Periode Rapor</span>: &nbsp;<span class="field-value">${data.meta.semester}</span></div>
                    <div class="meta-col-line"><span class="field-label">Tahun Ajaran</span>: &nbsp;<span class="field-value">${data.meta.tahun_ajaran}</span></div>
                </div>
            </div>
            <div class="rapor-section-divider"><i class="fas fa-quran"></i> A. Perkembangan Kategori Tahfidzul Qur'an (Hafalan)</div>
            <table class="table-rapor-cetak"><thead><tr><th style="width:15%;">Tanggal</th><th style="width:40%;">Capaian Surah Setoran</th><th style="width:15%; text-align:center;">Predikat</th><th style="width:30%;">Catatan & Intervensi Guru</th></tr></thead><tbody>${rowsTahfidz}</tbody></table>
            <div class="rapor-section-divider"><i class="fas fa-book-open"></i> B. Perkembangan Kategori Tahsin Al-Qur'an</div>
            <table class="table-rapor-cetak"><thead><tr><th style="width:15%;">Tanggal</th><th style="width:40%;">Materi / Jilid Pembelajaran</th><th style="width:15%; text-align:center;">Predikat</th><th style="width:30%;">Catatan & Intervensi Guru</th></tr></thead><tbody>${rowsTahsin}</tbody></table>
            <div class="rapor-box-akumulasi-rekor"><i class="fas fa-star" style="color:#eab308; margin-right:4px;"></i> Total Akumulasi Progres Periode Ini: <strong>${data.statistik.total_surah}</strong> Surat Tercapai dengan Jumlah <strong>${data.statistik.total_ayat}</strong> Ayat Resmi Dihafal.</div>
            <div style="text-align: right; font-size: 0.78rem; margin-bottom: 12px; font-weight: 700; color: #363237;">${tglCetak}</div>
            <div class="rapor-signature-row-block">
                <div class="sig-box-space"><span>Orang Tua / Wali Murid,</span><span class="name-underline">........................................</span></div>
                <div class="sig-box-space"><span>Guru Halaqoh Pembimbing,</span><span class="name-underline">${data.meta.guru}</span></div>
                <div class="sig-box-space"><span>Kepala Madrasah / Sekolah,</span><span class="name-underline" style="font-weight:800;">Ustadz Pembina Utama, M.Pd.</span></div>
            </div>
        </div>
    `;
}

function tutupPopupPrintRapor() {
    document.getElementById("modal-popup-print-rapor").classList.remove("active");
    document.getElementById("modal-popup-print-rapor").style.display = "none";
}

function eksekusiHapor(idRapor) { eksekusiHapusRapor(idRapor); }
function eksekusiHapusRapor(idRapor) {
    if(!confirm("Apakah Anda yakin ingin menghapus arsip rapor ini secara permanen?")) return;
    fetch(`/api/rapor/hapus/${idRapor}`, { method: 'DELETE' }).then(() => { muatListArsipRaporKanan(); });
}

function eksekusiZoomIn() { if (raporZoomFactor >= 1.5) return; raporZoomFactor += 0.05; terapkanZoomFactorToCanvas(); }
function eksekusiZoomOut() { if (raporZoomFactor <= 0.3) return; raporZoomFactor -= 0.05; terapkanZoomFactorToCanvas(); }
function eksekusiFitLayar() {
    const availableHeight = window.innerHeight - 90; 
    raporZoomFactor = availableHeight / 1247;
    if (raporZoomFactor > 1) raporZoomFactor = 1;
    if (raporZoomFactor < 0.3) raporZoomFactor = 0.3;
    terapkanZoomFactorToCanvas();
}

function terapkanZoomFactorToCanvas() {
    document.querySelectorAll(".folio-paper-preview-canvas").forEach(canvas => {
        canvas.style.setProperty('--rapor-zoom-factor', raporZoomFactor);
    });
    document.getElementById("lbl-zoom-persen").innerText = Math.round(raporZoomFactor * 100) + "%";
}