const el = id => document.getElementById(id);
const angka = n => n.toLocaleString('id-ID');
const form = el('form');

function pesan(teks, galat=false) {
  el('pesan').textContent = teks;
  el('pesan').classList.toggle('galat', galat);
}

async function baca(url, opsi) {
  const respons = await fetch(url, opsi);
  if (!respons.headers.get('Content-Type')?.includes('application/json')) {
    throw Error('Data belum bisa dibaca. Coba ulangi atau gunakan contoh offline.');
  }
  const data = await respons.json();
  if (!respons.ok) throw Error(data.galat);
  return data;
}

function tampilkan(data, sumber) {
  const offline = sumber === 'contoh';
  el('hasil').hidden = data.mentah === 0;
  if (!data.mentah) return;
  el('judul').textContent = offline ? 'Contoh offline' : 'Hasil dari ' + angka(data.video) + ' video';
  el('awal').textContent = angka(data.mentah);
  el('jumlah').textContent = angka(data.unik);
  el('positif').textContent = angka(data.positif);
  const disaring = [];
  if (data.kosong) disaring.push(angka(data.kosong) + ' komentar kosong');
  if (data.sama) disaring.push(angka(data.sama) + ' duplikat persis');
  if (data.setara) disaring.push(angka(data.setara) + ' duplikat setelah normalisasi');
  const rincian = new Intl.ListFormat('id-ID').format(disaring);
  el('alur').textContent = disaring.length
    ? 'Data bersih tidak menyertakan ' + rincian + '.'
    : 'Semua komentar berisi teks dan tidak ada yang sama.';
  for (const jenis of ['mentah','unik']) {
    el(jenis).href = '/dataset/hasil/' + sumber + '?csv=' + jenis;
  }
  let keterangan = offline ? 'Komentar berikut dibuat untuk latihan.' : 'Hasil disimpan di data/pratinjau/scraping/comments.csv.';
  if (!data.unik) keterangan += ' Semua komentar kosong.';
  if (data.unik > data.baris.length) keterangan += ' Tabel menampilkan 50 teks terakhir. Unduh CSV untuk melihat semuanya.';
  el('lokasi').textContent = keterangan;
  el('baris').replaceChildren();
  for (const item of data.baris) {
    const baris = el('baris').insertRow();
    for (const [kolom,nilai] of Object.entries({'Asli':item.text,'Bersih':item.clean,'Label aturan':item.auto_label})) {
      const sel = baris.insertCell();
      sel.dataset.kolom = kolom;
      sel.textContent = nilai;
    }
    if (item.auto_label) baris.lastChild.classList.add('positif');
  }
}

async function proses(jenis) {
  const langsung = jenis === 'youtube';
  const masukan = {jenis:el('jenis').value, sumber:el('sumber').value.trim(),
                   video:Number(el('video').value), batas:Number(el('batas').value)};
  if (langsung && !masukan.sumber) {
    pesan('Isi tautan atau kata kunci dahulu.', true);
    el('sumber').focus();
    return;
  }
  const tombol = form.querySelectorAll('button');
  tombol.forEach(b => b.disabled = true);
  el('jenis').disabled = true;
  form.setAttribute('aria-busy','true');
  el('hasil').hidden = true;
  pesan(langsung ? 'Mengambil komentar terbaru. Proses dibatasi hingga 45 detik.' : 'Membaca data…');
  try {
    if (langsung) {
      const data = await baca('/dataset/ambil', {method:'POST',headers:{'Content-Type':'application/json'},
                                               body:JSON.stringify(masukan)});
      tampilkan(data.hasil,'tersimpan');
      const jumlah = data.diterima ? angka(data.tambahan) + ' komentar baru disimpan.' +
        (data.diterima > data.tambahan ? ' Sebanyak ' + angka(data.diterima-data.tambahan) + ' komentar sudah pernah diambil.' : '') : 'Tidak ada komentar baru.';
      pesan([jumlah,...data.catatan].join(' '), !data.diterima);
    } else {
      const data = await baca('/dataset/hasil/' + jenis);
      tampilkan(data,jenis);
      pesan(data.mentah ? '' : 'Belum ada hasil tersimpan. Masukkan video atau pilih Contoh offline.');
    }
  } catch (galat) {
    pesan(galat instanceof TypeError ? 'Koneksi ke demo terputus. Periksa server lokal dan coba lagi.' : galat.message,true);
  } finally {
    tombol.forEach(b => b.disabled = false);
    el('jenis').disabled = false;
    form.setAttribute('aria-busy','false');
    if (!el('ambil').hidden && el('pesan').getBoundingClientRect().top > innerHeight * .6)
      el('pesan').scrollIntoView({block:'start'});
  }
}

el('pakai').onclick = async () => {
  el('pakai').disabled = true;
  try {
    const data = await baca('/dataset/video-contoh');
    if (el('jenis').value !== 'url') return;
    el('sumber').value = 'https://youtu.be/' + data.video;
    el('petunjuk').textContent = 'Contoh memakai video pengembangan dengan komentar terbanyak di dataset awal. Klik Ambil komentar untuk membaca komentar terbaru.';
    el('mulai').focus();
  } catch { pesan('Video contoh tidak tersedia. Masukkan tautan sendiri atau pilih Contoh offline.',true); }
  finally { el('pakai').disabled = false; }
};
el('sumber').oninput = () => {
  if (el('jenis').value === 'url') el('petunjuk').textContent = 'Satu tautan untuk satu video. Alat membaca komentar terbaru, maksimal 100 per video.';
};
el('jenis').onchange = () => {
  const kata = el('jenis').value === 'kata';
  el('pakai').hidden = kata;
  el('video').disabled = !kata;
  el('video').value = 1;
  el('labelSumber').textContent = kata ? 'Kata kunci pencarian' : 'Tautan atau ID YouTube';
  el('sumber').placeholder = kata ? 'Misalnya, podcast Indonesia' : 'https://youtu.be/…';
  el('sumber').value = '';
  el('petunjuk').textContent = kata ? 'Ambil 1–3 video dari hasil pencarian. Batas komentar berlaku untuk setiap video.' :
    'Satu tautan untuk satu video. Alat membaca komentar terbaru, maksimal 100 per video.';
};
form.onsubmit = e => { e.preventDefault(); proses('youtube'); };
el('contoh').onclick = () => proses('contoh');
el('tersimpan').onclick = () => proses('tersimpan');

async function pilih(proyek) {
  el('tabAmbil').setAttribute('aria-pressed',String(!proyek));
  el('tabProyek').setAttribute('aria-pressed',String(proyek));
  el('ambil').hidden = proyek;
  el('proyek').hidden = !proyek;
  if (!proyek) return;
  el('tunggu').hidden = false;
  el('tunggu').textContent = 'Membaca data proyek…';
  el('statistik').hidden = true;
  try {
    const d = await baca('/dataset/proyek');
    const tahap = [
      [d.awal,'komentar dalam comments.csv dari ' + angka(d.video) + ' video YouTube.'],
      [d.terisi,'komentar tersisa setelah memeriksa ID dan membuang teks kosong.'],
      [d.berbeda,'teks berbeda setelah ' + angka(d.terisi - d.berbeda) + ' pengulangan persis disisihkan.'],
      [d.unik,'teks unik setelah normalisasi menyatukan ' + angka(d.berbeda - d.unik) + ' variasi tulisan.']
    ];
    el('tahap').replaceChildren();
    for(const [jumlah,penjelasan] of tahap) {
      const item = document.createElement('li');
      const angkaTahap = document.createElement('strong');
      angkaTahap.textContent = angka(jumlah);
      item.append(angkaTahap,' ' + penjelasan);
      el('tahap').append(item);
    }
    const bagian = n => d.unik ? 100*n/d.unik : 0;
    const rincian = n => angka(n) + ' · ' + bagian(n).toLocaleString('id-ID',{maximumFractionDigits:1}) + '%';
    el('nLatih').textContent = rincian(d.pengembangan);
    el('nUji').textContent = rincian(d.uji);
    el('bagianLatih').style.width = bagian(d.pengembangan) + '%';
    const pembagian = angka(d.video_latih) + ' video untuk pengembangan dan ' + angka(d.video_uji) + ' video untuk pengujian.';
    el('bagi').textContent = pembagian + ' Komentar dari video uji tidak digunakan untuk melatih model.';
    el('naskah').textContent = '“Saya mengumpulkan ' + angka(d.awal) + ' komentar. Setelah penyaringan, tersisa ' +
      angka(d.unik) + ' teks unik. Saya membagi data berdasarkan sumbernya, yaitu ' + pembagian + '”';
    el('tunggu').hidden = true;
    el('statistik').hidden = false;
  } catch {
    el('tunggu').textContent = 'Data belum bisa dibaca. Periksa comments.csv dan labeled.csv, lalu pilih tab ini lagi.';
  }
}
el('tabAmbil').onclick = () => pilih(false);
el('tabProyek').onclick = () => pilih(true);
