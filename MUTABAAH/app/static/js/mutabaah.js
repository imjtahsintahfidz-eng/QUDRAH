// app/static/js/mutabaah.js

let databaseMateriRef = { tahsin: [], quran: [], quran_meta: {} };
let memoriJurnalSiswa = {}; 
let globalRekapData = []; 
let targetSiswaIdAktif = null;

document.addEventListener("DOMContentLoaded", () => {
    loadMetadataMateriDariPython();
    loadSeluruhRiwayatRekap();
    setOtomatisTanggalHariIni();
    buildJurnalTingkatClassDropdown();
});

function tukarMenuUtamaMutabaah(panelId) {
    document.querySelectorAll('.main-panel-mutabaah').forEach(p => p.style.display = 'none');
    if (panelId !== 'none') {
        const targetPanel = document.getElementById(panelId);
        if (targetPanel) targetPanel.style.display = 'block';
    }
}

function setOtomatisTanggalHariIni() {
    const hariIni = new Date().toISOString().split('T')[0];
    const inputMaster = document.getElementById("jurnal-tanggal-master");
    if (inputMaster) inputMaster.value = hariIni;
}

function loadMetadataMateriDariPython() {
    fetch("/api/mutabaah/metadata")
    .then(res => res.json())
    .then(data => {
        databaseMateriRef = data;
        document.querySelectorAll(".baris-jurnal-siswa").forEach(row => {
            const sId = row.getAttribute("data-siswa-id");
            memoriJurnalSiswa[sId] = { materi: [], kesalahan: {}, jumlah_ayat: {} };
        });
    });
}

function resetPilihanSiswaLokal(idSiswa) {
    if (memoriJurnalSiswa[idSiswa]) {
        memoriJurnalSiswa[idSiswa].materi = [];
        memoriJurnalSiswa[idSiswa].kesalahan = {};
        memoriJurnalSiswa[idSiswa].jumlah_ayat = {};
        document.getElementById(`label-materi-btn-${idSiswa}`).innerText = "Pilih Materi (0)";
    }
}

// ==========================================================================
// MODAL 1: SELEKSI CHECKBOX MATERI BERDASARKAN FILTER VALIDASI
// ==========================================================================
function bukaModalMateri(idSiswa) {
    const row = document.querySelector(`tr[data-siswa-id="${idSiswa}"]`);
    const tipeJurnal = row.querySelector(".jurnal-tipe").value;
    const namaSiswa = row.querySelector(".nama-label-siswa").innerText;

    if (!tipeJurnal) {
        alert("⚠️ Silakan pilih 'Tipe Jurnal' terlebih dahulu pada baris siswa ini!");
        return;
    }

    const siswaObj = dataSiswaBinaanGuru.find(s => String(s.id) === String(idSiswa));
    const listSurahSelesai = (siswaObj && siswaObj.surahSelesai) ? siswaObj.surahSelesai : [];
    const listSurahTasmi = (siswaObj && siswaObj.surahTasmi) ? siswaObj.surahTasmi : [];

    targetSiswaIdAktif = idSiswa;
    document.getElementById("modal-materi-nama-siswa").innerText = namaSiswa;
    const container = document.getElementById("modal-materi-checkbox-container");
    container.innerHTML = "";

    let arrayReferensi = [];

    if (tipeJurnal === "Tasmi' Surat") {
        if (listSurahSelesai.length === 0) {
            alert(`⚠️ AKSES BLOKIR TASMI':\nMurid "${namaSiswa}" belum menyelesaikan 100% target ayat pada surah apa pun dalam jurnal harian Mutaba'ah Tahfidz.`);
            return;
        }
        arrayReferensi = listSurahSelesai; 
    } 
    else if (["Penilaian Harian", "PTS Semester 1", "PTS Semester 2", "PAS Semester 1", "PAT Semester 2"].includes(tipeJurnal)) {
        if (listSurahTasmi.length === 0) {
            alert(`⚠️ AKSES BLOKIR UJIAN:\nMurid "${namaSiswa}" belum menuntaskan sidang 'Tasmi' Surat Tertentu' untuk surah yang telah dihafalnya.`);
            return;
        }
        arrayReferensi = listSurahTasmi; 
    } 
    else if (tipeJurnal === "Mutaba'ah Tahsin") {
        arrayReferensi = databaseMateriRef.tahsin;
    } 
    else {
        arrayReferensi = databaseMateriRef.quran; 
    }

    const itemTerpilihSoreIni = memoriJurnalSiswa[idSiswa].materi;

    container.innerHTML = arrayReferensi.map((m) => {
        const sudahDicentang = itemTerpilihSoreIni.includes(m) ? "checked" : "";
        return `
            <label style="display:block; padding:4px 0; border-bottom:1px solid #f1f5f9; cursor:pointer; font-size:0.82rem;">
                <input type="checkbox" value="${m}" ${sudahDicentang} class="check-item-modal-materi" style="margin-right:6px; width:13px; height:13px;"> ${m}
            </label>
        `;
    }).join('');

    document.getElementById("modal-materi-master").style.display = "flex";
}

function simpanPilihanMateriModal() {
    if (!targetSiswaIdAktif) return;
    
    let listChecked = [];
    document.querySelectorAll(".check-item-modal-materi:checked").forEach(cb => {
        listChecked.push(cb.value);
    });

    memoriJurnalSiswa[targetSiswaIdAktif].materi = listChecked;
    document.getElementById(`label-materi-btn-${targetSiswaIdAktif}`).innerText = `Pilih Materi (${listChecked.length})`;
    
    let kesalahanBaru = {};
    let ayatBaru = {};
    listChecked.forEach(m => {
        kesalahanBaru[m] = memoriJurnalSiswa[targetSiswaIdAktif].kesalahan[m] || 0;
        ayatBaru[m] = memoriJurnalSiswa[targetSiswaIdAktif].jumlah_ayat[m] || 0;
    });
    memoriJurnalSiswa[targetSiswaIdAktif].kesalahan = kesalahanBaru;
    memoriJurnalSiswa[targetSiswaIdAktif].jumlah_ayat = ayatBaru;

    tutupModalJurnal('modal-materi-master');
}

// ==========================================================================
// MODAL 2: HITUNG SKOR ANGKA KESALAHAN & JUMLAH AYAT
// ==========================================================================
function bukaModalKesalahan(idSiswa) {
    const row = document.querySelector(`tr[data-siswa-id="${idSiswa}"]`);
    const namaSiswa = row.querySelector(".nama-label-siswa").innerText;
    const tipeJurnal = row.querySelector(".jurnal-tipe").value;
    const materiTerpilih = memoriJurnalSiswa[idSiswa].materi;

    if (materiTerpilih.length === 0) {
        alert("⚠️ Anda belum menentukan cakupan materi siswa ini. Klik tombol 'Pilih Materi' terlebih dahulu!");
        return;
    }

    targetSiswaIdAktif = idSiswa;
    document.getElementById("modal-salah-nama-siswa").innerText = namaSiswa;
    const container = document.getElementById("modal-kesalahan-form-container");
    container.innerHTML = "";

    const isTahfidzHarian = (tipeJurnal === "Mutaba'ah Tahfidz");

    let htmlForm = `
        <table class="rekap-table" style="width:100%;">
            <thead>
                <tr style="background:#f8fafc;">
                    <th style="padding:4px; text-align:left;">Materi Terpilih</th>
                    ${isTahfidzHarian ? '<th style="padding:4px; width:110px; text-align:center;">Jumlah Ayat</th>' : ''}
                    <th style="padding:4px; width:100px; text-align:center;">Jumlah Salah</th>
                </tr>
            </thead>
            <tbody>
    `;

    materiTerpilih.forEach((m) => {
        const skorLama = memoriJurnalSiswa[idSiswa].kesalahan[m] || 0;
        const ayatLama = memoriJurnalSiswa[idSiswa].jumlah_ayat[m] || 0;
        const maxBatasAyat = databaseMateriRef.quran_meta[m] || 286; 

        htmlForm += `
            <tr>
                <td style="padding:4px; font-weight:500; color:#334155;">${m} ${isTahfidzHarian ? `<br><small style="color:#2563eb;">(Maksimal: ${maxBatasAyat} Ayat)</small>` : ''}</td>
                ${isTahfidzHarian ? `
                    <td style="padding:4px; text-align:center;">
                        <input type="number" data-materi-key="${m}" class="input-jumlah-ayat-modal" min="1" max="${maxBatasAyat}" value="${ayatLama || ''}" placeholder="Batas ${maxBatasAyat}" oninput="if(parseInt(this.value) > ${maxBatasAyat}) { alert('⚠️ Angka melebihi total ayat surah!'); this.value = ${maxBatasAyat}; }" style="width:85px; text-align:center; font-weight:700; border:1px solid #3b82f6;">
                    </td>
                ` : ''}
                <td style="padding:4px; text-align:center;">
                    <input type="number" data-materi-key="${m}" class="input-skor-kesalahan-modal" min="0" value="${skorLama}" style="width:65px; text-align:center; font-weight:700;">
                </td>
            </tr>
        `;
    });

    htmlForm += `</tbody></table>`;
    container.innerHTML = htmlForm;
    document.getElementById("modal-kesalahan-master").style.display = "flex";
}

function simpanAngkaKesalahanModal() {
    if (!targetSiswaIdAktif) return;

    document.querySelectorAll(".input-skor-kesalahan-modal").forEach(input => {
        const keyMateri = input.getAttribute("data-materi-key");
        memoriJurnalSiswa[targetSiswaIdAktif].kesalahan[keyMateri] = parseInt(input.value) || 0;
    });

    document.querySelectorAll(".input-jumlah-ayat-modal").forEach(input => {
        const keyMateri = input.getAttribute("data-materi-key");
        memoriJurnalSiswa[targetSiswaIdAktif].jumlah_ayat[keyMateri] = parseInt(input.value) || 0;
    });

    tutupModalJurnal('modal-kesalahan-master');
}

function tutupModalJurnal(idModal) {
    document.getElementById(idModal).style.display = "none";
    targetSiswaIdAktif = null;
}

function eksekusiSimpanJurnal() {
    const barisSiswa = document.querySelectorAll(".baris-jurnal-siswa");
    const tanggalMaster = document.getElementById("jurnal-tanggal-master").value;
    let paketJurnalMassal = [];

    if (!tanggalMaster) {
        alert("Mohon tentukan Hari & Tanggal Jurnal terlebih dahulu di bagian atas!");
        return;
    }

    barisSiswa.forEach(row => {
        const idSiswa = row.getAttribute("data-siswa-id");
        const vTipe = row.querySelector(".jurnal-tipe").value;
        const vSaran = row.querySelector(".jurnal-saran").value.trim();
        
        const listMateriSiswa = memoriJurnalSiswa[idSiswa].materi;
        const petaKesalahan = memoriJurnalSiswa[idSiswa].kesalahan;
        const petaAyat = memoriJurnalSiswa[idSiswa].jumlah_ayat;

        if (vTipe !== "" && listMateriSiswa.length > 0) {
            listMateriSiswa.forEach(materiSingle => {
                const jumlahSalah = petaKesalahan[materiSingle] || 0;
                const nilaiAyat = petaAyat[materiSingle] || 0;

                if (vTipe === "Mutaba'ah Tahfidz" && nilaiAyat <= 0) {
                    alert(`⚠️ Kolom 'Jumlah Ayat' pada materi ${materiSingle} belum ditentukan!`);
                    return;
                }

                paketJurnalMassal.push({
                    siswa_id: idSiswa,
                    tanggal: tanggalMaster,
                    tipe: vTipe,
                    materi: materiSingle,
                    kesalahan: jumlahSalah,
                    jumlah_ayat: nilaiAyat,
                    saran: vSaran
                });
            });
        }
    });

    if (paketJurnalMassal.length === 0) {
        alert("Mohon isi pilihan 'Tipe Jurnal' dan isi 'Pilih Materi' minimal pada salah satu siswa!");
        return;
    }

    fetch("/api/mutabaah/simpan_jurnal", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ jurnal_data: paketJurnalMassal })
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            alert(data.pesan);
            document.querySelectorAll(".jurnal-saran").forEach(input => input.value = "");
            document.querySelectorAll(".jurnal-tipe").forEach(select => select.value = "");
            
            Object.keys(memoriJurnalSiswa).forEach(sId => {
                memoriJurnalSiswa[sId] = { materi: [], kesalahan: {}, jumlah_ayat: {} };
                document.getElementById(`label-materi-btn-${sId}`).innerText = "Pilih Materi (0)";
            });

            loadSeluruhRiwayatRekap();
        } else {
            alert("Gagal memproses jurnal: " + data.pesan);
        }
    });
}

// ==========================================================================
// REVISI: PENYESUAIAN LOAD REKAP DENGAN FILTER AKTUAL VS ARSIP KATEGORI
// ==========================================================================
function loadSeluruhRiwayatRekap() {
    const filterTipeEl = document.getElementById("filter-tipe-riwayat");
    const tipeRiwayat = filterTipeEl ? filterTipeEl.value : 'aktual';

    // Menembak endpoint dengan parameter tipe (aktual atau arsip)
    fetch(`/api/mutabaah/get_rekap_all?tipe=${tipeRiwayat}`)
    .then(res => res.json())
    .then(data => {
        globalRekapData = data;
        renderTabelRiwayatBawah(data);
        reaktualisasiMemoriMateriSiswa(); 
    });
}

function reaktualisasiMemoriMateriSiswa() {
    if (typeof dataSiswaBinaanGuru === 'undefined') return;

    dataSiswaBinaanGuru.forEach(siswa => {
        siswa.petaAkumulasiAyat = {}; 
        siswa.surahSelesai = [];      
        siswa.surahTasmi = [];        
    });

    globalRekapData.forEach(item => {
        const sId = String(item.siswa_id);
        const tipe = item.kategori || "";
        const surahName = item.capaian_hafalan ? item.capaian_hafalan.trim() : "";
        const ayatInput = parseInt(item.jumlah_ayat) || 0;

        const siswaObj = dataSiswaBinaanGuru.find(s => String(s.id) === sId);
        if (siswaObj && surahName) {
            if (tipe === "Mutaba'ah Tahfidz") {
                siswaObj.petaAkumulasiAyat[surahName] = (siswaObj.petaAkumulasiAyat[surahName] || 0) + ayatInput;
            }
            if (tipe === "Tasmi' Surat") {
                if (!siswaObj.surahTasmi.includes(surahName)) {
                    siswaObj.surahTasmi.push(surahName);
                }
            }
        }
    });

    dataSiswaBinaanGuru.forEach(siswa => {
        Object.keys(siswa.petaAkumulasiAyat).forEach(surah => {
            const totalAkumulasiMilikSiswa = siswa.petaAkumulasiAyat[surah];
            const targetBatasResmiSurah = databaseMateriRef.quran_meta[surah] || 999;

            if (totalAkumulasiMilikSiswa >= targetBatasResmiSurah) {
                siswa.surahSelesai.push(surah);
            }
        });
    });
}

function renderTabelRiwayatBawah(data) {
    const tbody = document.getElementById("tbody-rekap-all");
    if (!tbody) return;

    if (data.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding:15px; color:#888; font-style:italic;">Tidak ada data riwayat mutabaah pada kategori ini.</td></tr>';
        return;
    }

    tbody.innerHTML = data.map(item => {
        let warnaBadge = "#16a34a"; 
        if (item.nilai_tahsin && item.nilai_tahsin.includes("Rasib")) warnaBadge = "#dc2626"; 
        if (item.nilai_tahsin && item.nilai_tahsin.includes("Maqbul")) warnaBadge = "#ea580c"; 

        return `
            <tr>
                <td><span style="font-weight:600; color:#475569;"><i class="far fa-calendar-alt"></i> ${item.tanggal}</span></td>
                <td><strong>${item.nama}</strong><br><small style="color:#64748b; font-weight:500;">${item.kelas}</small></td>
                <td><span style="background:#e0e7ff; color:#4338ca; padding:2px 6px; border-radius:12px; font-size:0.72rem; font-weight:700;">${item.kategori || 'Jurnal'}</span></td>
                <td>
                    <div style="font-weight:600; color:#1e293b; margin-bottom:2px; word-break: break-all; white-space: normal;">${item.capaian_hafalan}</div>
                    ${item.catatan ? `
                        <div class="saran-box-histori" style="background:#f8fafc; border-left:3px solid #3b82f6; line-height: 1.3; word-break: break-word; white-space: normal;">
                            <strong>Saran Guru:</strong> ${item.catatan}
                        </div>
                    ` : '<span style="color:#cbd5e1;">-</span>'}
                </td>
                <td>
                    <span style="background:#f8fafc; color:${warnaBadge}; border:1px solid ${warnaBadge}; padding:2px 4px; border-radius:4px; font-size:0.75rem; font-weight:700; display:block; text-align:center;">
                         ${item.nilai_tahsin || '0x Salah'}
                    </span>
                </td>
                <td style="text-align:center;">
                    <button type="button" class="btn-glass-small" style="background:#ef4444; color:white; padding: 2px 6px;" onclick="hapusRiwayatJurnal('${item.id}', '${item.nama}')">
                        <i class="fas fa-trash-alt"></i>
                    </button>
                </td>
            </tr>
        `;
    }).join('');
}

function filterRiwayatBawah() {
    const keyword = document.getElementById("search-riwayat").value.toLowerCase();
    const tanggalPilihan = document.getElementById("filter-riwayat-tanggal").value;

    let hasilFilter = globalRekapData.filter(item => {
        const cocokSearch = item.nama.toLowerCase().includes(keyword) || 
                              item.capaian_hafalan.toLowerCase().includes(keyword) || 
                              (item.catatan && item.catatan.toLowerCase().includes(keyword));
        const cocokTanggal = (tanggalPilihan === "" || item.tanggal === tanggalPilihan);
        return cocokSearch && cocokTanggal;
    });
    renderTabelRiwayatBawah(hasilFilter);
}

function resetFilterTanggalRiwayat() {
    document.getElementById("filter-riwayat-tanggal").value = "";
    filterRiwayatBawah();
}

function hapusRiwayatJurnal(idProgres, namaSiswa) {
    if (!confirm(`⚠️ PERINGATAN KELOLA DATA:\nApakah Anda yakin ingin menghapus data riwayat milik "${namaSiswa}"?`)) return;

    const fd = new FormData();
    fd.append('id_progres', idProgres);

    fetch("/api/mutabaah/hapus_riwayat", { method: "POST", body: fd })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            alert(data.pesan);
            loadSeluruhRiwayatRekap(); 
        } else {
            alert("Gagal: " + data.pesan);
        }
    });
}

function buildJurnalTingkatClassDropdown() {
    const dropdown = document.getElementById("filter-jurnal-kelas");
    if (!dropdown) return;
    const barisSiswa = document.querySelectorAll(".baris-jurnal-siswa");
    let listAngkaTingkat = [];
    barisSiswa.forEach(row => {
        const kelasFull = row.getAttribute("data-kelas") || "";
        const matchAngka = kelasFull.trim().match(/^\d+/);
        if (matchAngka) listAngkaTingkat.push(matchAngka[0]);
    });
    const tingkatUnik = [...new Set(listAngkaTingkat)].sort();
    dropdown.innerHTML = '<option value="all">Semua Tingkat Kelas ▼</option>' + 
                          tingkatUnik.map(t => `<option value="${t}">Kelas ${t}</option>`).join('');
}

function filterJurnalPerTingkatKelas() {
    const tingkatPilihan = document.getElementById("filter-jurnal-kelas").value;
    document.querySelectorAll(".baris-jurnal-siswa").forEach(row => {
        const kelasFull = row.getAttribute("data-kelas") || "";
        const matchAngka = kelasFull.trim().match(/^\d+/);
        const tingkatBaris = matchAngka ? matchAngka[0] : kelasFull.trim();
        row.style.display = (tingkatPilihan === "all" || tingkatBaris === tingkatPilihan) ? "" : "none";
    });
}