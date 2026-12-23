const el = id => document.getElementById(id);
const contoh = ['lagunya enak banget', 'Jangan coba judi di PULAUWIN', 'main di pulau777 auto maxwin'];
function ubah() {
  document.querySelectorAll('.contoh button').forEach((tombol,i) =>
    tombol.setAttribute('aria-pressed',String(el('teks').value===contoh[i])));
  el('panjang').textContent = el('teks').value.length + ' / 1.500';
  el('hasil').hidden = true;
  el('galat').textContent = '';
}
el('teks').oninput = ubah;
document.querySelectorAll('.contoh button').forEach((tombol,i) => {
  tombol.onclick = () => { el('teks').value = contoh[i]; ubah(); el('teks').focus(); };
});
el('demo').onsubmit = async e => {
  e.preventDefault();
  ubah();
  const teks = el('teks').value;
  el('periksa').disabled = true;
  el('periksa').textContent = 'Memeriksa…';
  try {
    const respons = await fetch('/prediksi', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({teks})});
    const hasil = await respons.json();
    if(teks !== el('teks').value) return;
    if(!respons.ok) { el('galat').textContent = hasil.galat; return; }
    el('kelas').textContent = hasil.akhir ? 'Terindikasi promosi' : 'Tidak ditandai';
    el('kelas').classList.toggle('tanda',Boolean(hasil.akhir));
    const penjelasan = {
      'mengikuti skor model': 'Tidak ada aturan khusus yang cocok. Sistem mengikuti prediksi model.',
      'ada peringatan atau larangan terkait judi': 'Komentar ini berisi peringatan atau larangan berjudi. Sistem tidak menandainya sebagai promosi.',
      'istilah spesifik disertai pola nama-angka atau kata kunci lain': 'Ada istilah khas judi yang muncul bersama nama berangka atau kata kunci lain. Kombinasi ini membuat sistem menandai komentar.',
      'kata umum atau pengulangan tanpa bukti tambahan': 'Kata yang muncul masih terlalu umum atau hanya diulang. Petunjuknya belum cukup untuk menandai komentar sebagai promosi.'
    };
    el('alasan').textContent = penjelasan[hasil.alasan] || hasil.alasan;
    el('angka').textContent = 'Skor ' + hasil.skor.replace('.',',') + ' · Kelas model ' + hasil.model + ' · Kelas akhir ' + hasil.akhir;
    el('hasil').hidden = false;
    el('hasil').scrollIntoView({block:'nearest'});
  } catch { el('galat').textContent = 'Server belum dapat dihubungi. Coba lagi.'; }
  finally { el('periksa').disabled = false; el('periksa').textContent = 'Periksa komentar'; }
};
