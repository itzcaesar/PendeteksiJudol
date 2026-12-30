const elemen = id => document.getElementById(id);
let sesi, sibuk = false, selesai = false;

function tampilkan(data, aksi) {
  sesi = data;
  elemen('jenis').textContent = data.jenis + ' · ' + data.berkas;
  elemen('jumlah').textContent = data.dinilai + ' / ' + data.total + ' dinilai';
  elemen('ringkasan').textContent = (data.dinilai - data.draf) + ' di CSV · ' +
    data.draf + ' dalam draf · ' + data.dilewati + ' dilewati';
  elemen('terapkan').disabled = !data.draf;
  elemen('keluar').disabled = false;
  elemen('keluar').textContent = data.draf || data.dilewati || data.nomor ? 'Simpan draf & keluar' : 'Keluar';
  elemen('progres').max = data.total || 1;
  elemen('progres').value = data.dinilai;
  const sisa = data.total - data.dinilai;
  const sesiKe = Math.floor(data.dinilai / 50) + 1;
  const target = Math.min(sesiKe * 50, data.total);
  elemen('target').textContent = sisa
    ? 'Bagian ' + sesiKe + ' dari ' + Math.ceil(data.total / 50) + ' · ' +
      (target - data.dinilai) + ' lagi di bagian ini · ' + sisa + ' tersisa'
    : 'Semua komentar sudah diberi label.';
  const habis = data.nomor === null;
  elemen('kartu').hidden = habis;
  elemen('akhir').hidden = !habis;
  elemen('lewati').hidden = habis;
  elemen('batal').disabled = !data.bisa_batal;
  elemen('nomor').textContent = '#' + data.nomor;
  const teks = elemen('teks');
  teks.textContent = data.teks;
  teks.classList.toggle('panjang', data.teks.length > 210);
  teks.scrollTop = 0;
  const pesan = {'0':'Bukan promosi · Draf tersimpan', '1':'Promosi · Draf tersimpan',
                 lewati:'Dilewati · Draf tersimpan', batal:'Langkah diurungkan', ulangi:'Tinjau kembali'};
  elemen('status').textContent = pesan[aksi] ||
    (data.draf || data.dilewati ? 'Melanjutkan draf terakhir' : 'Jawaban otomatis disimpan sebagai draf');
  if (habis) {
    elemen('judulAkhir').textContent = data.dilewati ? 'Ada komentar yang kamu lewati' : 'Semua komentar sudah dinilai';
    elemen('pesanAkhir').textContent = data.dilewati
      ? 'Masih ada ' + data.dilewati + ' komentar tanpa label. Tinjau sekarang atau lanjutkan lain waktu.'
      : data.draf ? 'Pilih Simpan label ke CSV jika kamu sudah yakin dengan jawabanmu.' : 'Semua jawaban sudah tersimpan di CSV.';
    elemen('ulangi').hidden = !data.dilewati;
  }
}

async function jalankan(aksi) {
  if (sibuk || selesai) return;
  sibuk = true;
  elemen('galat').textContent = '';
  try {
    const respons = aksi ? await fetch('/aksi', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({aksi, langkah:sesi?.langkah})
    }) : await fetch('/komentar');
    const data = await respons.json();
    if (!respons.ok) throw new Error(data.galat || 'Muat ulang halaman untuk melanjutkan.');
    if (data.selesai) {
      selesai = true;
      const diterapkan = aksi === 'terapkan';
      const adaDraf = sesi.draf || sesi.dilewati;
      const judul = diterapkan ? 'Label tersimpan' : adaDraf ? 'Draf tersimpan' : 'Sesi selesai';
      const pesan = diterapkan ? sesi.draf + ' label sudah tersimpan di CSV. Kamu bisa menutup tab ini.'
        : adaDraf ? 'Buka lagi lembar yang sama dari folder ini untuk melanjutkan draf.'
        : 'Kamu bisa menutup tab ini.';
      document.querySelector('main').innerHTML = '<article><h1>' + judul + '</h1><p>' + pesan + '</p></article>';
      elemen('keluar').disabled = true;
      elemen('bantuan').disabled = true;
    } else {
      tampilkan(data, aksi);
    }
  } catch (masalah) {
    elemen('status').textContent = 'Periksa status penyimpanan';
    elemen('galat').textContent = masalah instanceof TypeError
      ? 'Koneksi terputus. Buka lagi halaman labelling untuk melihat jawaban terakhir.'
      : masalah.message;
  } finally {
    sibuk = false;
  }
}
document.querySelectorAll('[data-aksi]').forEach(tombol => {
  tombol.onclick = e => { if (e.detail < 2) jalankan(tombol.dataset.aksi); };
});
elemen('bantuan').onclick = () => elemen('pedoman').showModal();
elemen('tutup').onclick = () => elemen('pedoman').close();
elemen('keluar').onclick = () => jalankan('keluar');
elemen('terapkan').onclick = () => {
  if (sibuk) return;
  const berkas = sesi.berkas;
  elemen('rincian').textContent = sesi.draf + ' label akan disimpan di ' + berkas +
    '. Komentar yang kamu lewati bisa dinilai nanti. Setelah disimpan, label tidak bisa dibatalkan dengan Ctrl + Z.';
  elemen('konfirmasi').showModal();
};
elemen('kembali').onclick = () => elemen('konfirmasi').close();
elemen('setuju').onclick = () => {
  elemen('konfirmasi').close();
  jalankan('terapkan');
};
document.addEventListener('keydown', e => {
  if (selesai || !sesi || elemen('pedoman').open || elemen('konfirmasi').open || e.altKey || e.repeat) return;
  const tombol = e.key.toLowerCase();
  if (e.ctrlKey || e.metaKey) {
    if (tombol === 'z' && sesi.bisa_batal) {
      e.preventDefault();
      jalankan('batal');
    }
  } else if (sesi.nomor && ['0','1','s'].includes(tombol)) {
    jalankan(tombol === 's' ? 'lewati' : tombol);
  }
});
jalankan();
