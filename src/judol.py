"""Normalisasi, sembilan fitur, aturan awal, dan keputusan akhir deteksi judol."""
import re
import sys
import unicodedata

import paths

AMBANG = 0.5
KATA_KUNCI = {
    "gacor", "maxwin", "slot", "depo", "deposit", "wd", "withdraw", "jp",
    "jackpot", "scatter", "rtp", "zeus", "olympus", "mahjong", "situs",
    "cuan", "bonus", "receh", "petir", "spin", "bandar", "togel", "toto",
}
KATA_SPESIFIK = {"slot", "maxwin", "jackpot", "rtp", "scatter", "togel", "wd", "depo", "withdraw"}
LEET = str.maketrans("4013$5", "aoiess")

# Contoh pola nama dan angka adalah pulau777 atau aero 88.
MEREK_ANGKA = re.compile(r"\b[a-z]{3,}\s?\d{2,3}\b")
# Hindari nama akun yang diawali @ dan deretan angka murni.
MEREK_KAPITAL = re.compile(
    r"(?<![@\w])(?=[A-Z0-9]*[A-Z])[A-Z0-9]{3,}"
    r"(?:WIN|4D|BET|TOTO|SLOT|GACOR|HOKI|JP|TOGEL|SGP|88|77|99|777)\b"
)
URL = re.compile(r"https?://|www\.|\.(?:com|net|xyz|vip|id)\b")
EMOJI = re.compile(r"[\U0001F300-\U0001FAFF☀-➿]")
LARANGAN = re.compile(
    r"\b(?:jangan\s+(?:pernah\s+)?(?:main\w*|bermain|coba\w*|ikut\w*|tergiur|percaya|"
    r"daftar|akses|klik|deposit|depo|judi|berjudi|slot|togel)|jauhi|hindari|bahaya|"
    r"stop|(?<!gak )(?<!tidak )berhenti|blokir|awas|anti|dilarang|gak usah|tidak boleh)\b"
)
DAMPAK_BURUK = re.compile(r"\b(?:berbahaya|bikin bangkrut|merusak hidup|penipuan|menipu|bikin rugi)\b")
ISTILAH_JUDI = re.compile(r"\b(?:judi|judol|slot|togel|gacor|depo|maxwin)\b")


def rapatkan_huruf(teks):
    """Satukan huruf tunggal berurutan, misalnya P U L A U menjadi PULAU."""
    pola = r"(?<!\w)(?:\w ){2,}\w(?!\w)"
    return re.sub(pola, lambda kecocokan: kecocokan.group().replace(" ", ""), teks)


def normalisasi(teks):
    """Ubah bentuk Unicode yang setara sambil mempertahankan huruf kapital."""
    return rapatkan_huruf(unicodedata.normalize("NFKC", str(teks)))


def clean(teks):
    """Teks untuk TF-IDF dan pencarian kata kunci."""
    return normalisasi(teks).lower()


def baca_kata(teks):
    """Baca penyamaran seperti g4c0r hanya saat mencari kata dan konteks."""
    kumpulan_kata = re.findall(r"[a-z0-9$]+", teks.lower())
    return [kata.translate(LEET) for kata in kumpulan_kata]


def cari_kata_kunci(teks_bersih):
    return [kata for kata in baca_kata(teks_bersih) if kata in KATA_KUNCI]


def huruf_hias(karakter):
    """Rentang huruf matematika, karakter lebar penuh dan simbol berbingkai."""
    kode = ord(karakter)
    return (0x1D400 <= kode <= 0x1D7FF or 0xFF01 <= kode <= 0xFF5E
            or 0x2460 <= kode <= 0x24FF or 0x1F130 <= kode <= 0x1F189)


def panjang_hias(teks):
    """Panjang bagian hias terpanjang. Digit ikut dihitung, spasi diabaikan."""
    teks = str(teks)
    jumlah_huruf = sum(karakter.isalpha() for karakter in teks)
    if sum(huruf_hias(karakter) for karakter in teks) >= 0.8 * jumlah_huruf:
        # Jika hampir semua huruf dihias, gaya itu mungkin berlaku untuk seluruh kalimat.
        return 0

    terpanjang = 0
    panjang = 0
    for karakter in teks:
        if huruf_hias(karakter) or (panjang and karakter.isdigit()):
            panjang += 1
            terpanjang = max(terpanjang, panjang)
        elif karakter != " ":
            panjang = 0
    return terpanjang


# Urutan kolom ini juga digunakan oleh model yang tersimpan.
NAMA_FITUR = [
    "fancy", "brand_num", "keywords", "caps_ratio", "digit_ratio",
    "emoji", "length", "url", "caps_brand",
]


def ambil_fitur(teks):
    teks_normal = normalisasi(teks)
    teks_bersih = teks_normal.lower()
    panjang = max(len(teks), 1)
    jumlah_kapital = sum(karakter.isupper() for karakter in teks)
    jumlah_angka = sum(karakter.isdigit() for karakter in teks)
    return [
        panjang_hias(teks),
        len(MEREK_ANGKA.findall(teks_bersih)),
        len(cari_kata_kunci(teks_bersih)),
        jumlah_kapital / panjang,
        jumlah_angka / panjang,
        len(EMOJI.findall(teks)),
        len(teks),
        int(bool(URL.search(teks_bersih))),
        len(MEREK_KAPITAL.findall(teks_normal)),
    ]


def feature_matrix(daftar_teks):
    """Satu baris berisi sembilan angka untuk satu komentar."""
    import numpy as np
    return np.array([ambil_fitur(teks) for teks in daftar_teks], dtype=float)


def ada_peringatan(teks_normal):
    """Cari peringatan dan petunjuk judi dalam bagian kalimat yang sama."""
    for bagian in re.split(r"[.!?;\n]+", teks_normal):
        kumpulan_kata = " ".join(baca_kata(bagian))
        ada_merek = MEREK_KAPITAL.search(bagian) or MEREK_ANGKA.search(bagian.lower())
        membahas_judi = ISTILAH_JUDI.search(kumpulan_kata) or ada_merek
        if membahas_judi and (LARANGAN.search(kumpulan_kata) or DAMPAK_BURUK.search(kumpulan_kata)):
            return True
    return False


def aturan_konteks(teks):
    """Kembalikan keputusan khusus beserta alasan. None berarti belum ada keputusan."""
    teks_normal = normalisasi(teks)
    if ada_peringatan(teks_normal):
        return 0, "ada peringatan atau larangan terkait judi"

    kata_kunci = cari_kata_kunci(teks_normal)
    merek_angka = MEREK_ANGKA.search(teks_normal.lower())
    ada_kata_spesifik = bool(KATA_SPESIFIK.intersection(kata_kunci))
    if ada_kata_spesifik and (merek_angka or len(set(kata_kunci)) >= 2):
        return 1, "istilah spesifik disertai pola nama-angka atau kata kunci lain"

    indikasi_lemah = len(kata_kunci) >= 2 or (kata_kunci and merek_angka)
    if indikasi_lemah and not MEREK_KAPITAL.search(teks_normal) and panjang_hias(teks) < 5:
        return 0, "kata umum atau pengulangan tanpa bukti tambahan"
    return None, "mengikuti skor model"


def label_aturan(teks):
    """Label awal untuk pelatihan. Hanya menggunakan aturan."""
    keputusan, _ = aturan_konteks(teks)
    if keputusan is not None:
        return keputusan
    return int(panjang_hias(teks) >= 5 or bool(MEREK_KAPITAL.search(normalisasi(teks))))


def keputusan_akhir(teks, skor):
    """Saat prediksi, gunakan skor model jika tidak ada keputusan khusus."""
    keputusan, alasan = aturan_konteks(teks)
    if keputusan is None:
        keputusan = int(skor >= AMBANG)
    return keputusan, alasan


def format_skor(skor):
    if skor < AMBANG and round(skor, 6) == AMBANG:
        return "<0.500000"
    return f"{skor:.6f}"


def utama():
    if len(sys.argv) == 1:
        print('Masukkan komentar, misalnya python src/judol.py "lagunya bagus"')
        return

    import joblib
    model = joblib.load(paths.model_demo())
    print("Sumber model:", paths.model_demo().name)
    for teks in sys.argv[1:]:
        skor = model.predict_proba([teks])[0, 1]
        label, alasan = keputusan_akhir(teks, skor)
        status = "TERINDIKASI" if label else "tidak ditandai"
        print(f"Skor model {format_skor(skor)} | {status} | {alasan} | {teks}")


if __name__ == "__main__":
    utama()
