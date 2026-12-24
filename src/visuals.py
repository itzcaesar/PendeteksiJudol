"""Grafik untuk notebook. Angka berasal dari evaluasi, bukan dari contoh demo."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

LATAR = "#152128"
TINTA = "#E4EDF2"
HIJAU = "#6BE1C3"
MERAH = "#FFAE88"


def persen(nilai):
    return f"{nilai:.2%}".replace(".", ",")


def angka(nilai):
    return f"{int(nilai):,}".replace(",", ".")


def gambar_matriks(sumbu, hasil):
    """Baris menunjukkan acuan dan kolom menunjukkan prediksi."""
    sumbu.set_xlim(-0.75, 2)
    sumbu.set_ylim(-0.1, 2.52)
    sumbu.axis("off")
    sumbu.text(1, 2.38, "Prediksi sistem", ha="center", color=TINTA, weight="bold", size=13)
    for indeks, label in enumerate(["0 · Negatif", "1 · Positif"]):
        sumbu.text(indeks + 0.5, 2.13, label, ha="center", color=TINTA, size=11)
        sumbu.text(-0.06, 1.5 - indeks, label, ha="right", va="center", color=TINTA, size=11)

    kotak = [
        (0, 1, "TN", "Negatif sesuai"),
        (1, 1, "FP", "Salah tanda"),
        (0, 0, "FN", "Terlewat"),
        (1, 0, "TP", "Positif sesuai"),
    ]
    for x, y, kode, label in kotak:
        sesuai = kode in ("TN", "TP")
        latar = "#153C36" if sesuai else "#412C28"
        warna = HIJAU if sesuai else MERAH
        sumbu.add_patch(Rectangle((x, y), 1, 1, facecolor=latar, edgecolor=LATAR, lw=3))
        sumbu.text(x + 0.5, y + 0.77, kode, ha="center", color=warna, weight="bold")
        sumbu.text(x + 0.5, y + 0.42, angka(hasil[kode.lower()]), ha="center",
                  color=TINTA, size=24, weight="bold")
        sumbu.text(x + 0.5, y + 0.16, label, ha="center", color=warna, size=10)


def grafik_evaluasi(hasil, metrik, acuan):
    gambar, (matriks, ringkasan) = plt.subplots(1, 2, figsize=(10, 4.5), dpi=120, facecolor=LATAR,
                                            gridspec_kw={"width_ratios": [1.4, 1]})
    gambar.subplots_adjust(top=0.82, bottom=0.04, left=0.02, right=0.98, wspace=0.12)
    gambar.suptitle(f"Confusion matrix   /   {acuan}", x=0.035, ha="left",
                    fontsize=16, weight="bold", color=TINTA)
    gambar_matriks(matriks, hasil)
    ringkasan.axis("off")
    penjelasan = ["Ketepatan tanda positif", "Positif yang ditemukan",
                    "Keseimbangan presisi dan recall", "Semua prediksi yang sesuai"]
    for indeks, ((nama, nilai), keterangan) in enumerate(zip(metrik.items(), penjelasan, strict=True)):
        tinggi = 0.90 - indeks * 0.235
        ringkasan.text(0, tinggi, nama, color=TINTA, weight="bold", size=12)
        ringkasan.text(1, tinggi, persen(nilai), ha="right", color=HIJAU, weight="bold", size=15)
        ringkasan.text(0, tinggi - 0.077, keterangan, color="#B2C4CE", size=10)
        ringkasan.axhline(tinggi - 0.126, color="#33474C", lw=1)
    plt.show()


def grafik_belajar(kurva):
    """Tampilkan rata-rata pada fold yang memiliki semua ukuran data latih."""
    lengkap = kurva.groupby("fold").persen_video.transform("size").eq(3)
    tabel = kurva[lengkap].groupby("persen_video")[["latih", "validasi"]].mean()
    if tabel.empty or kurva[lengkap].jumlah_video.nunique() < 2:
        print("Video berlabel belum cukup untuk membandingkan beberapa ukuran training.")
        return
    gambar, ax = plt.subplots(figsize=(8, 3.8), facecolor=LATAR)
    ax.set_facecolor(LATAR)
    for kolom, warna in [("latih", HIJAU), ("validasi", MERAH)]:
        ax.plot(tabel.index, tabel[kolom], "o-", color=warna, label=kolom.capitalize())
    ax.set_xticks([50, 75, 100], ["50%", "75%", "100%"])
    ax.set_ylim(-0.03, 1.03)
    ax.set_ylabel("F1 kelas promosi", color=TINTA)
    ax.set_xlabel("Proporsi video latih dalam tiap fold", color=TINTA)
    ax.set_title(f"Learning curve · {kurva[lengkap].fold.nunique()} fold lengkap", color=TINTA, loc="left")
    ax.tick_params(colors=TINTA)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", alpha=0.2)
    ax.legend(frameon=False, labelcolor=TINTA)
    gambar.tight_layout()
    plt.show()


def grafik_perbandingan(daftar_skor, acuan="manual"):
    """Gunakan skala persentase yang sama untuk setiap metode."""
    gambar, sumbu = plt.subplots(figsize=(10, 1.4 + 0.4 * len(daftar_skor)), dpi=120, facecolor=LATAR)
    sumbu.set_facecolor(LATAR)
    batang = sumbu.barh(daftar_skor.index, daftar_skor.values, height=0.56, color=HIJAU)
    sumbu.bar_label(batang, labels=[persen(skor) for skor in daftar_skor], padding=5, color=TINTA)
    sumbu.set_xlim(0, 1.16)
    sumbu.set_xticks([0, 0.25, 0.5, 0.75, 1], labels=["0%", "25%", "50%", "75%", "100%"])
    sumbu.set_axisbelow(True)
    sumbu.grid(axis="x", color="#33474C")
    sumbu.spines[:].set_visible(False)
    sumbu.tick_params(length=0, colors=TINTA, pad=7)
    sumbu.set_title(f"F1 per metode  ·  Label {acuan}", loc="left",
                   weight="bold", color=TINTA, pad=14)
    sumbu.invert_yaxis()
    gambar.tight_layout()
    plt.show()
