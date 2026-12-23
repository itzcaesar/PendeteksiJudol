"""Perlihatkan pengaruh tiap kelompok fitur terhadap skor dan keputusan akhir."""
import sys

import joblib

import paths
from judol import NAMA_FITUR, AMBANG, clean, ambil_fitur, label_aturan, keputusan_akhir, format_skor


CONTOH = [
    "lagunya enak banget",
    "𝘿𝙊𝙍𝘼𝟳𝟳 bikin hari ini cerah",
    "jangan main slot gacor, uangmu bisa habis",
    "Jangan coba judi di PULAUWIN",
    "main di pulau777 auto maxwin",
    "situs resmi kampus ada bonus beasiswa",
]


def kontribusi_fitur(model, teks):
    """Nilai yang masuk ke regresi dikali bobot masing-masing fitur."""
    gabungan, regresi = model[0], model[1]
    vektor = gabungan.transform([teks])
    kontribusi = vektor.multiply(regresi.coef_[0]).toarray()[0]
    konstanta = float(regresi.intercept_[0])
    nilai_z = float(konstanta + kontribusi.sum())
    skor = float(model.predict_proba([teks])[0, 1])
    return konstanta, kontribusi, nilai_z, skor


def jelaskan(model, teks):
    konstanta, kontribusi, nilai_z, skor = kontribusi_fitur(model, teks)
    print(f"\nKomentar   {teks}\nTeks bersih   {clean(teks)}")
    print(f"Label aturan   {label_aturan(teks)}")
    print("Kontribusi terhadap z sebelum fungsi sigmoid")
    print(f"  {'Konstanta':<20} {konstanta:+9.4f}")

    # Urutan kolom mengikuti buat_model di train.py.
    karakter, kata, _ = model[0].transformer_list
    akhir_karakter = len(karakter[1].vocabulary_)
    akhir_kata = akhir_karakter + len(kata[1].vocabulary_)
    print(f"  {'TF-IDF karakter':<20} {kontribusi[:akhir_karakter].sum():+9.4f}")
    print(f"  {'TF-IDF kata':<20} {kontribusi[akhir_karakter:akhir_kata].sum():+9.4f}")
    print("  Fitur buatan           Nilai asli     Kontribusi")
    for nama, asli, nilai in zip(NAMA_FITUR, ambil_fitur(teks), kontribusi[akhir_kata:], strict=True):
        print(f"    {nama:<18} {asli:12.4f}     {nilai:+9.4f}")

    keputusan, alasan = keputusan_akhir(teks, skor)
    print(f"z = {nilai_z:+.4f}    skor = {format_skor(skor)}    kelas model = {int(skor >= AMBANG)}")
    print(f"Keputusan akhir = {keputusan} ({alasan})")


def utama():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")
    model = joblib.load(paths.model_demo())
    print("Sumber model:", paths.model_demo().name)
    print("Nilai positif menaikkan z, nilai negatif menurunkannya.")
    print("Ambang skor 0,5. Skor belum divalidasi sebagai peluang nyata.")
    for komentar in sys.argv[1:] or CONTOH:
        jelaskan(model, komentar)


if __name__ == "__main__":
    utama()
