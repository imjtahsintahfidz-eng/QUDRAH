// app/static/js/ortu.js

let instanceChartOrtuSiswa = null;
let memoriDetailRekorOrtu = []; // Menampung data breakdown rekor per-surat ananda

document.addEventListener("DOMContentLoaded", () => {
    dekorasiLencanaNilaiOrangTua();
});

function dekorasiLencanaNilaiOrangTua() {
    const daftarPill = document.querySelectorAll(".badge-predikat-pill");
    daftarPill.forEach(pill => {
        let teksNilai = pill.textContent.trim().split('|')[0].toLowerCase();
        
        if (teksNilai.includes("mumtaz") || teksNilai.includes("jayyid jiddan") || teksNilai.includes("a")) {
            pill.style.background = "#dcfce7"; pill.style.color = "#15803d"; pill.style.borderColor = "#bbf7d0";
        } else if (teksNilai.includes("jayyid") || teksNilai.includes("b")) {
            pill.style.background = "#fef9c3"; pill.style.color = "#a16207"; pill.style.borderColor = "#fef08a";
        } else if (teksNilai.includes("maqbul") || teksNilai.includes("hasan") || teksNilai.includes("hasbuk") || teksNilai.includes("c")) {
            pill.style.background = "#ffedd5"; pill.style.color = "#c2410c"; pill.style.borderColor = "#fed7aa";
        } else if (teksNilai.includes("rasib") || teksNilai.includes("naqish") || teksNilai.includes("d")) {
            pill.style.background = "#fee2e2"; pill.style.color = "#b91c1c"; pill.style.borderColor = "#fca5a5";
        }
    });
}

function eksekusiFilterOrtu() {
    const kelas = document.getElementById("filter-ortu-kelas").value;
    const tanggal = document.getElementById("filter-ortu-tanggal").value;
    const tipe = document.getElementById("filter-ortu-tipe").value;
    const tbody = document.getElementById("tbody-riwayat-ortu");
    
    if (!tbody) return;

    fetch(`/api/ortu/filter-riwayat?kelas=${kelas}&tanggal=${tanggal}&tipe=${tipe}`)
    .then(res => res.json())
    .then(data => {
        if (!data || data.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="6" class="table-empty-state-row">
                        <i class="fa-solid fa-folder-open"></i>
                        <p>Tidak ditemukan data riwayat mutaba'ah yang cocok dengan kombinasi filter pilihan Anda.</p>
                    </td>
                </tr>`;
            return;
        }

        tbody.innerHTML = data.map(item => {
            return `
                <tr>
                    <td class="td-date"><i class="far fa-calendar"></i> ${item.tanggal}</td>
                    <td style="text-align: center;"><span style="font-weight: 700; color: #475569; font-size: 0.72rem;">${item.kelas || '-'}</span></td>
                    <td style="text-align: center;"><span style="font-size: 0.68rem; font-weight: 800; padding: 2px 6px; border-radius: 4px; background: #f1f5f9; color: #475569;">${item.tipe_jurnal || "Mutaba'ah Tahfidz"}</span></td>
                    <td class="td-achievement">${item.capaian}</td>
                    <td style="text-align: center;">
                        <span class="badge-predikat-pill">${item.nilai}</span>
                    </td>
                    <td class="td-note">${item.catatan || '-'}</td>
                </tr>
            `;
        }).join('');

        dekorasiLencanaNilaiOrangTua();
    })
    .catch(err => console.error("Gagal memfilter data progres wali murid: ", err));
}

function bukaModalRankingOrtu() {
    document.getElementById("modal-ranking-ortu-master").style.display = "flex";
    loadDataLeaderboardOrtu();
    loadChartAnandaIndividual();
}

function tutupModalRankingOrtu() {
    document.getElementById("modal-ranking-ortu-master").style.display = "none";
}

function loadDataLeaderboardOrtu() {
    const scope = document.getElementById("filter-scope-ranking-ortu").value;
    const kelas = document.getElementById("filter-kelas-ranking-ortu").value;
    const tbody = document.getElementById("tbody-modal-ranking-ortu");
    if (!tbody) return;

    tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:15px; color:#64748b;">Membuka pusat data peringkat...</td></tr>';

    fetch(`/api/ortu/ranking-leaderboard?scope=${scope}&kelas=${kelas}`)
    .then(res => res.json())
    .then(data => {
        if (!data || data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:15px; color:#94a3b8;">Belum ada rekam peringkat hafalan.</td></tr>';
            return;
        }

        tbody.innerHTML = data.map((item, index) => {
            const rankNum = index + 1;
            let badgeMedal = `<span style="font-weight:700; color:#475569;">${rankNum}</span>`;
            if (rankNum === 1) badgeMedal = `<span style="background:#fef08a; color:#a16207; padding:2px 6px; border-radius:50%; font-weight:800; font-size:0.68rem;"><i class="fas fa-medal"></i> 1</span>`;
            if (rankNum === 2) badgeMedal = `<span style="background:#e2e8f0; color:#475569; padding:2px 6px; border-radius:50%; font-weight:800; font-size:0.68rem;"><i class="fas fa-medal"></i> 2</span>`;
            if (rankNum === 3) badgeMedal = `<span style="background:#ffedd5; color:#9a3412; padding:2px 6px; border-radius:50%; font-weight:800; font-size:0.68rem;"><i class="fas fa-medal"></i> 3</span>`;

            const styleHighlight = item.is_anak 
                ? 'id="row-target-anak-kandung" style="background:#e0f2fe; font-weight:700; border-left:4px solid #0284c7;"' 
                : 'style="border-bottom: 1px solid #f1f5f9;"';

            const namaDisplay = item.is_anak 
                ? `<strong style="color:#0369a1;">${item.nama} (Ananda) <i class="fas fa-star" style="color:#eab308;"></i></strong>` 
                : `<span style="color:#1e293b;">${item.nama}</span>`;

            return `
                <tr ${styleHighlight}>
                    <td style="text-align:center; padding:6px 2px;">${badgeMedal}</td>
                    <td style="padding:6px 2px;">${namaDisplay}</td>
                    <td style="text-align:center; padding:6px 2px; color:#64748b; font-weight:600;">${item.kelas}</td>
                    <td style="text-align:center; padding:6px 2px;"><span style="background:#e0e7ff; color:#4338ca; padding:1px 5px; border-radius:4px; font-weight:700;">${item.total_surah} Surat</span></td>
                    <td style="text-align:center; padding:6px 2px;"><span style="background:#f0fdf4; color:#16a34a; border:1px solid #bbf7d0; padding:1px 5px; border-radius:4px; font-weight:800;">${item.total_ayat_dihafal} Ayat</span></td>
                </tr>
            `;
        }).join('');

        setTimeout(() => {
            const rowAnak = document.getElementById("row-target-anak-kandung");
            if (rowAnak) {
                rowAnak.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
        }, 80);
    })
    .catch(err => {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:15px; color:#dc2626;">Gagal memuat tabel peringkat.</td></tr>';
    });
}

function loadChartAnandaIndividual() {
    if (!idAnakKandung) return;
    const canvas = document.getElementById('chartSiswaIndividualOrtu');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    
    if (instanceChartOrtuSiswa) instanceChartOrtuSiswa.destroy();

    fetch(`/api/analisis/grafik-siswa?siswa_id=${idAnakKandung}&timeframe=hari`)
    .then(res => res.json())
    .then(data => {
        // ─── REVISI: PROSES RENDERING TEKS REKOR DI BAWAH GRAFIK ANANDA ───
        const boxRekor = document.getElementById("box-rekor-puncak-ortu");
        const textContainer = document.getElementById("rekor-text-container-ortu");

        if (data.rekor && boxRekor && textContainer) {
            boxRekor.style.display = "block";
            textContainer.innerHTML = `
                <span><strong>Pencapaian Terbaik:</strong> Menghafal sebanyak ${data.rekor.ayat} ayat per setoran</span>
                <button type="button" class="btn-glass-small" style="background:#0284c7; color:white; margin-left:8px; padding:2px 6px; font-size:0.7rem; height:20px; border:none; border-radius:4px; cursor:pointer;" onclick="tampilkanModalDetailRekorSuratOrtu()">
                    <i class="fas fa-eye"></i> Lihat Surat
                </button>
            `;
            memoriDetailRekorOrtu = data.rekor.details || [];
        } else if (boxRekor && textContainer) {
            boxRekor.style.display = "block";
            textContainer.innerHTML = "Belum ada catatan rekor setoran puncak harian.";
            memoriDetailRekorOrtu = [];
        }

        if (!data.labels || data.labels.length === 0) {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.font = "12px sans-serif"; ctx.fillStyle = "#94a3b8"; ctx.textAlign = "center";
            ctx.fillText("Belum ada riwayat grafik perkembangan.", canvas.width / 2, canvas.height / 2);
            return;
        }

        instanceChartOrtuSiswa = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Jumlah Setoran Ayat',
                    data: data.totals,
                    borderColor: '#0284c7', backgroundColor: 'rgba(2, 132, 199, 0.05)',
                    borderWidth: 2.5, tension: 0.15, fill: true, pointRadius: 3
                }]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: { 
                    y: { beginAtZero: true, ticks: { font: { size: 9 }, color: '#64748b' }, grid: { color: '#f1f5f9' } },
                    x: { ticks: { font: { size: 8 }, color: '#64748b' }, grid: { display: false } }
                }
            }
        });
    });
}

// BARU: FUNGSI MEMBUKA MODAL BREAKDOWN REKOR SURAH ANANDA KHUSUS ORANG TUA
function tampilkanModalDetailRekorSuratOrtu() {
    const tbody = document.getElementById("tbody-modal-rekor-surat-ortu");
    if (!tbody) return;

    if (memoriDetailRekorOrtu.length === 0) {
        tbody.innerHTML = '<tr><td colspan="2" style="text-align:center; color:#888; padding:10px;">Tidak ada rincian capaian rekor per surat.</td></tr>';
    } else {
        tbody.innerHTML = memoriDetailRekorOrtu.map(item => `
            <tr>
                <td style="padding:6px; font-weight:600; color:#334155;">${item.surgh || item.surah}</td>
                <td style="padding:6px; text-align:center;"><span style="background:#e0f2fe; color:#0369a1; padding:2px 6px; border-radius:4px; font-weight:700;">${item.max_ayat_surah} Ayat</span></td>
            </tr>
        `).join('');
    }

    document.getElementById("modal-rekor-surat-ortu-master").style.display = "flex";
}