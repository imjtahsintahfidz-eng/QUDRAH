// app/static/js/analisis.js

let instanceChartHafalan = null;
let instanceChartSiswa = null; 
let idSiswaTerpilihSoreIni = null;
let memoriDetailRekorAktif = [];

document.addEventListener("DOMContentLoaded", () => {
    setBulanPresensiHariIni();
});

function tukarPanelAnalisis(panelId) {
    document.querySelectorAll('.panel-analisis-sub').forEach(p => p.style.display = 'none');
    
    if (panelId !== 'none') {
        const target = document.getElementById(panelId);
        if (target) target.style.display = 'block';
        
        if (panelId === 'panel-grafi-hafalan') loadDataGrafikHafalan();
        if (panelId === 'panel-grafik-siswa') pemicuKlikSiswaPertamaSidebarKiri();
        if (panelId === 'panel-ranking-siswa') loadDataTierListRanking();
        if (panelId === 'panel-kehadiran-siswa') loadDataKehadiranOtotmatis();
        if (panelId === 'panel-siswa-perhatian') loadDataSiswaPerluPerhatian();
    }
}

function setBulanPresensiHariIni() {
    const hariIni = new Date();
    const yyyy = hariIni.getFullYear();
    const mm = String(hariIni.getMonth() + 1).padStart(2, '0');
    const inputDate = document.getElementById("input-kehadiran-tanggal");
    if (inputDate) inputDate.value = `${yyyy}-${mm}`;
}

function getEstetisColorPalette(index) {
    const presetWarna = ['#4f46e5', '#eab308', '#ef4444', '#10b981', '#f97316', '#a855f7', '#06b6d4'];
    return presetWarna[index % presetWarna.length];
}

// ==========================================================================
// 1. RENDER MULTI-LINE DATA COMPONEN NAMA KELOMPOK
// ==========================================================================
function loadDataGrafikHafalan() {
    const timeframe = document.getElementById("filter-timeframe-grafik").value;
    const metric = document.getElementById("filter-metric-grafik").value;
    
    fetch(`/api/analisis/grafik-hafalan?timeframe=${timeframe}&metric=${metric}`)
    .then(res => res.json())
    .then(data => {
        const ctx = document.getElementById('chartHafalanSiswa').getContext('2d');
        if (instanceChartHafalan) instanceChartHafalan.destroy();
        if (data.labels.length === 0) return;

        const susunanDatasets = data.datasets.map((grupObj, idx) => {
            const warnaLini = getEstetisColorPalette(idx);
            return {
                label: `Kelompok ${grupObj.group_name}`,
                data: grupObj.data,
                borderColor: warnaLini,
                backgroundColor: 'transparent',
                borderWidth: 2,
                tension: 0.15,
                pointRadius: 3
            };
        });

        instanceChartHafalan = new Chart(ctx, {
            type: 'line',
            data: { labels: data.labels, datasets: susunanDatasets },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: { y: { beginAtZero: true } }
            }
        });
    });
}

// ==========================================================================
// 2. RENDER TIPE DIAGRAM INTERVAL GARIS SISWA INDIVIDUAL
// ==========================================================================
function filterTeksSiswaSidebarKiri() {
    const kataKunci = document.getElementById("siswa-search-input-box").value.toLowerCase().trim();
    document.querySelectorAll(".siswa-search-item").forEach(item => {
        const namaSiswa = item.getAttribute("data-nama");
        item.style.display = namaSiswa.includes(kataKunci) ? "block" : "none";
    });
}

function pemicuKlikSiswaPertamaSidebarKiri() {
    const itemPertama = document.querySelector(".siswa-search-item");
    if (itemPertama) itemPertama.click();
}

function pilihTargetSiswaGrafikLive(idSiswa, elemenKlik) {
    document.querySelectorAll(".siswa-search-item").forEach(i => i.classList.remove("active-target"));
    if (elemenKlik) elemenKlik.classList.add("active-target");
    
    idSiswaTerpilihSoreIni = idSiswa;
    loadDataGrafikPerSiswa();
}

function loadDataGrafikPerSiswa() {
    if (!idSiswaTerpilihSoreIni) return;
    
    const timeframe = document.getElementById("filter-siswa-timeframe").value;
    const ctx = document.getElementById('chartSiswaIndividual').getContext('2d');
    
    if (instanceChartSiswa) instanceChartSiswa.destroy();

    fetch(`/api/analisis/grafik-siswa?siswa_id=${idSiswaTerpilihSoreIni}&timeframe=${timeframe}`)
    .then(res => res.json())
    .then(data => {
        
        // ─── KUNCI PERBAIKAN: Paksa wadah rekor agar tampil di layar pembina ───
        const boxRekor = document.getElementById("box-rekor-puncak-siswa");
        if (boxRekor) boxRekor.style.display = "block";

        // RENDERING TEKS REKOR CAPAIAN PUNCAK
        if (data.rekor) {
            document.getElementById("rekor-text-container").innerHTML = `
                <span><strong>Pencapaian Terbaik:</strong> Menghafal sebanyak ${data.rekor.ayat} ayat per setoran</span>
                <button type="button" class="btn-glass-small" style="background:#0284c7; color:white; margin-left:8px; padding:2px 8px; font-size:0.7rem; height:22px;" onclick="tampilkanModalDetailRekorSurat()">
                    <i class="fas fa-eye"></i> Lihat Surat
                </button>
            `;
            memoriDetailRekorAktif = data.rekor.details || [];
        } else {
            document.getElementById("rekor-text-container").innerHTML = "Belum ada riwayat rekor setoran.";
            memoriDetailRekorAktif = [];
        }

        // Menggambar ulang grafik performa siswa (Line Chart)
        if (data.labels && data.totals) {
            instanceChartSiswa = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.labels,
                    datasets: [{
                        label: 'Perkembangan Ayat Dihafal',
                        data: data.totals,
                        borderColor: '#0284c7',
                        backgroundColor: 'rgba(2, 132, 199, 0.08)',
                        borderWidth: 2,
                        tension: 0.15,
                        fill: true,
                        pointRadius: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: { y: { beginAtZero: true } }
                }
            });
        }
    }); 
}

// PERBAIKAN: Fungsi Modal sekarang berdiri sendiri secara global di luar fungsi manapun
function tampilkanModalDetailRekorSurat() {
    const tbody = document.getElementById("tbody-modal-rekor-surat");
    if (!tbody) return;

    if (memoriDetailRekorAktif.length === 0) {
        tbody.innerHTML = '<tr><td colspan="2" style="text-align:center; color:#888; padding:10px;">Tidak ada rincian data.</td></tr>';
    } else {
        tbody.innerHTML = memoriDetailRekorAktif.map(item => `
            <tr>
                <td style="padding:6px; font-weight:600; color:#334155;">${item.surgh || item.surah}</td>
                <td style="padding:6px; text-align:center;"><span style="background:#e0f2fe; color:#0369a1; padding:2px 6px; border-radius:4px; font-weight:700;">${item.max_ayat_surah} Ayat</span></td>
            </tr>
        `).join('');
    }

    document.getElementById("modal-rekor-surat-master").style.display = "flex";
}

// ==========================================================================
// 3. TIER LIST SEJAJAR MENAMPILKAN AKUMULASI JUMLAH AYAT DIHAFAL
// ==========================================================================
function loadDataTierListRanking() {
    const tipe = document.getElementById("filter-tipe-ranking").value;
    const scope = document.getElementById("filter-scope-ranking").value;
    const limit = document.getElementById("filter-limit-ranking").value;
    const tbody = document.getElementById("tbody-ranking-siswa");
    const thDinamis = document.getElementById("th-ranking-metrik-dinamis");
    
    if (!tbody) return;

    if (tipe === "surah_terbanyak") {
        thDinamis.innerText = "Total Surat Khatam";
    } else {
        thDinamis.innerText = "Rata-rata Ayat / Setor";
    }

    fetch(`/api/analisis/ranking-siswa?scope=${scope}&limit=${limit}&tipe=${tipe}`)
    .then(res => res.json())
    .then(data => {
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:15px; color:#888;">Belum ada data setoran tahfidz untuk merakit tabel peringkat.</td></tr>';
            return;
        }

        tbody.innerHTML = data.map((item, index) => {
            const rankNum = index + 1;
            let badgeMedal = `<span style="font-weight:700;">${rankNum}</span>`;
            if (rankNum === 1) badgeMedal = `<span style="background:#fef08a; color:#a16207; padding:2px 8px; border-radius:50%; font-weight:800;"><i class="fas fa-medal"></i> 1</span>`;
            if (rankNum === 2) badgeMedal = `<span style="background:#e2e8f0; color:#475569; padding:2px 8px; border-radius:50%; font-weight:800;"><i class="fas fa-medal"></i> 2</span>`;
            if (rankNum === 3) badgeMedal = `<span style="background:#ffedd5; color:#9a3412; padding:2px 8px; border-radius:50%; font-weight:800;"><i class="fas fa-medal"></i> 3</span>`;

            const unitSuffix = (tipe === "surah_terbanyak") ? "Surat" : "Ayat";

            return `
                <tr>
                    <td style="text-align:center; padding:6px 0;">${badgeMedal}</td>
                    <td><strong>${item.nama}</strong></td>
                    <td>${item.kelas}</td>
                    <td style="text-align:center; font-weight:700; color:#4338ca;">${item.kolom_metrik_utama} ${unitSuffix}</td>
                    <td style="text-align:center;"><span style="background:#f0fdf4; color:#16a34a; border:1px solid #bbf7d0; padding:2px 6px; border-radius:4px; font-weight:800;">${item.total_ayat_dihafal} Ayat</span></td>
                </tr>
            `;
        }).join('');
    });
}

// ==========================================================================
// 4. DETAIL PRESENSI KEHADIRAN PERSENTASE BULANAN
// ==========================================================================
function loadDataKehadiranOtotmatis() {
    const bulan = document.getElementById("input-kehadiran-tanggal").value;
    const tbody = document.getElementById("tbody-kehadiran-siswa");
    if (!tbody || !bulan) return;

    fetch(`/api/analisis/kehadiran-harian?bulan=${bulan}`)
    .then(res => res.json())
    .then(data => {
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; color:#94a3b8; font-style:italic;">Anda belum menyetel kelompok binaan di Manajemen.</td></tr>';
            return;
        }

        tbody.innerHTML = data.map(item => {
            const intPersen = parseInt(item.persentase) || 0;
            let warnaPersen = "#16a34a"; 
            if (intPersen < 80) warnaPersen = "#ea580c"; 
            if (intPersen < 60) warnaPersen = "#dc2626"; 

            return `
                <tr>
                    <td><strong>${item.nama}</strong></td>
                    <td>${item.kelas}</td>
                    <td style="text-align:center; font-weight:600;">${item.hadir} Hari</td>
                    <td style="text-align:center; color:#64748b;">${item.total_hari} Hari</td>
                    <td style="text-align:center; font-weight:800; color:${warnaPersen}; font-size:0.85rem;">${item.persentase}</td>
                </tr>
            `;
        }).join('');
    });
}

// ==========================================================================
// 5. RADAR EVALUASI DENGAN HIGHLIGHT 3X RASIB CONSECUTIVE
// ==========================================================================
function loadDataSiswaPerluPerhatian() {
    const tbody = document.getElementById("tbody-siswa-perhatian");
    if (!tbody) return;

    fetch("/api/analisis/siswa-perhatian")
    .then(res => res.json())
    .then(data => {
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; color:#16a34a; font-weight:700; padding:15px;">🎉 Alhamdulillah! Seluruh siswa binaan Anda berada pada grafik predikat memuaskan.</td></tr>';
            return;
        }

        tbody.innerHTML = data.map(item => {
            const classDarurat = item.is_consecutive_rasib ? 'class="row-consecutive-danger"' : '';

            return `
                <tr ${classDarurat}>
                    <td>
                        <strong>${item.nama}</strong>
                        ${item.is_consecutive_rasib ? '<br><span style="background:#dc2626; color:white; padding:1px 4px; border-radius:3px; font-size:0.65rem; font-weight:800;"><i class="fas fa-bell"></i> 3x RASIB BERTURUT!</span>' : ''}
                        <br><small style="color:#64748b;">${item.kelas}</small>
                    </td>
                    <td><span style="font-weight:600;">${item.tanggal}</span></td>
                    <td><span style="font-weight:600; color:#4338ca;">${item.kategori}</span><br><small style="color:#1e293b;">${item.capaian_hafalan}</small></td>
                    <td><span style="background:#fff; color:#dc2626; padding:2px 6px; border-radius:4px; font-weight:700; font-size:0.75rem; border:1px solid #fee2e2;">${item.nilai_tahsin}</span></td>
                    <td class="saran-intervensi-text">${item.catatan ? item.catatan : '-'}</td>
                </tr>
            `;
        }).join('');
    });
}

function loadDataKetuntasanSurah() {
    const surah = document.getElementById("select-ketuntasan-surah").value;
    const tbody = document.getElementById("tbody-ketuntasan-surah");
    if (!tbody) return;
    if (!surah) {
        tbody.innerHTML = '<tr><td colspan="4" style="text-align:center; color:#94a3b8; font-style:italic;">Silakan pilih surah terlebih dahulu.</td></tr>';
        return;
    }
    fetch(`/api/analisis/ketuntasan-surah?surah=${encodeURIComponent(surah)}`)
    .then(res => res.json())
    .then(data => {
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" style="text-align:center; color:#dc2626; font-weight:500; padding:12px;">Belum ada santri yang menuntaskan Tasmi\' surah ini.</td></tr>';
            return;
        }
        tbody.innerHTML = data.map(item => `
            <tr>
                <td><strong>${item.nama}</strong></td>
                <td>${item.kelas}</td>
                <td><i class="far fa-calendar-check" style="color:#16a34a;"></i> ${item.tanggal}</td>
                <td><span style="background:#e0f2fe; color:#0369a1; padding:2px 6px; border-radius:4px; font-weight:700;">${item.nilai_tahsin.split('|')[0]}</span></td>
            </tr>
        `).join('');
    });
}