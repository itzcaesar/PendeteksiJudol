"""Periksa lembar labelling dan gunakan satu sumber label untuk training."""
if __package__:
    from . import cleaning
else:
    import cleaning


def periksa_lembar(nama, referensi):
    lembar = cleaning.baca(nama + ".csv")
    if lembar.empty or list(lembar) != ["cid", "text", "label", "checked"] or lembar.cid.duplicated().any():
        raise ValueError("Gunakan lembar manual asli tanpa kolom tambahan atau ID ganda.")
    if not lembar.text.eq(lembar.cid.map(referensi.set_index("cid").text)).all():
        raise ValueError("Ada ID atau teks yang berbeda dari sumber.")
    if not lembar.checked.isin(["0", "1"]).all():
        raise ValueError("Status labelling tidak valid.")
    lengkap = lembar.checked.eq("1").all() and not (cleaning.DATA / f"{nama}.draf.json").exists()
    if lengkap and not lembar.label.isin(["0", "1"]).all():
        raise ValueError("Gunakan label 0 atau 1.")
    return lembar, lengkap


def data_latih(pengembangan, uji):
    """Gunakan satu sumber label. Draf tidak menggantikan jawaban final."""
    daftar, manual = periksa_lembar("review", pengembangan)
    if manual:
        jawaban = daftar[["cid", "label"]]
        acuan = "manual"
    else:
        ai = cleaning.baca("labelling_ai.csv")
        if set(ai.cid) != set(daftar.cid) or not ai.sumber.eq("AI").all() or not ai.label_ai.isin(["0", "1"]).all():
            raise ValueError("Label AI tidak cocok dengan daftar pengembangan.")
        jawaban = ai[["cid", "label_ai"]].rename(columns={"label_ai": "label"})
        acuan = "AI sementara"
        print("Label AI yang masih meragukan dan tetap disertakan", ai.perlu_tinjau.eq("1").sum())

    data = pengembangan[["cid", "video_id", "text"]].merge(jawaban, on="cid", validate="one_to_one")
    data = cleaning.saring_kemiripan(data, uji.text)
    data["label"] = data.label.astype(int)
    if len(data) < 500:
        raise ValueError(f"Hanya {len(data)} komentar unik berlabel. Lengkapi minimal 500 untuk tugas ini.")
    return data, acuan


if __name__ == "__main__":
    try:
        _, _, pengembangan, uji = cleaning.siapkan_data()
        data, acuan = data_latih(pengembangan, uji)
        print(f"Label {acuan} · {len(data)} komentar siap untuk training.")
    except (ValueError, OSError) as masalah:
        raise SystemExit(str(masalah))
