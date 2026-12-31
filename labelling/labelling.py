"""Labelling manual untuk satu orang, di komputer lokal atau di balik proxy HTTPS privat."""
import argparse
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
from threading import Lock
import webbrowser

import pandas as pd

FOLDER = Path(__file__).resolve().parent
DATA = FOLDER.parent / "data"


def buka_lembar(nama, folder=DATA):
    if nama not in ("review", "test"):
        raise ValueError("Pilih review atau test.")
    berkas = folder / f"{nama}.csv"
    lembar = pd.read_csv(berkas, dtype=str, keep_default_na=False)
    if list(lembar) != ["cid", "text", "label", "checked"]:
        raise ValueError(f"Kolom {berkas.name} tidak sesuai.")
    if lembar.cid.duplicated().any() or lembar.cid.eq("").any() or not lembar.checked.isin(["0", "1"]).all():
        raise ValueError("Periksa ID dan status labelling.")
    if not lembar.loc[lembar.checked == "1", "label"].isin(["0", "1"]).all():
        raise ValueError("Label harus 0 atau 1.")

    # Teman yang memberi label cukup menerima lembar kosong dan alat ini.
    if (folder / "comments.csv").exists():
        sumber = pd.read_csv(folder / "comments.csv", usecols=["cid", "text", "split"],
                             dtype=str, keep_default_na=False)
        bagian = "test" if nama == "test" else "dev"
        teks = sumber[sumber.split == bagian].set_index("cid").text
        if not lembar.text.eq(lembar.cid.map(teks)).all():
            raise ValueError(f"ID atau isi {berkas.name} berbeda dari sumber.")
    return lembar, berkas


class Sesi:
    def __init__(self, nama, folder=DATA):
        self.lembar, self.berkas = buka_lembar(nama, folder)
        self.jenis = "Tinjauan pengembangan" if nama == "review" else "Uji manual"
        self.draf = self.berkas.with_suffix(".draf.json")
        self.versi_csv = sha256(self.berkas.read_bytes()).hexdigest()
        self.versi_draf = self.baca_draf()
        self.langkah = 0
        self.indeks = dict(zip(self.lembar.cid, self.lembar.index))
        self.belum = list(self.lembar.loc[self.lembar.checked == "0", "cid"])
        self.jawaban, self.dilewati, self.riwayat = {}, [], []
        if self.versi_draf:
            self.pulihkan()

    def baca_draf(self):
        return self.draf.read_bytes() if self.draf.exists() else None

    def pulihkan(self):
        # ID komentar tetap dipakai saat memulihkan jawaban, tanpa menyimpan teks.
        data = json.loads(self.versi_draf)
        if data["versi_csv"] != self.versi_csv:
            raise ValueError(f"CSV berubah. Draf asli tetap aman di {self.draf.name}. "
                             "Pulihkan CSV yang sesuai sebelum melanjutkan.")
        self.jawaban = data["jawaban"]
        self.dilewati = data["dilewati"]
        self.riwayat = data["riwayat"]
        terisi = list(self.jawaban) + self.dilewati
        if (not set(terisi).issubset(self.belum) or len(set(terisi)) != len(terisi)
                or not set(self.jawaban.values()).issubset({"0", "1"})
                or not set(self.riwayat).issubset(terisi)
                or len(set(self.riwayat)) != len(self.riwayat)):
            raise ValueError(f"Isi {self.draf.name} tidak cocok dengan daftar komentar.")

    def berikutnya(self):
        ditunda = set(self.dilewati)
        return next((cid for cid in self.belum if cid not in self.jawaban and cid not in ditunda), None)

    def tampilan(self):
        cid = self.berikutnya()
        indeks = self.indeks[cid] if cid is not None else None
        return {
            "jenis": self.jenis,
            "berkas": self.berkas.name,
            "total": len(self.lembar),
            "dinilai": len(self.lembar) - len(self.belum) + len(self.jawaban),
            "draf": len(self.jawaban),
            "dilewati": len(self.dilewati),
            "nomor": indeks + 1 if indeks is not None else None,
            "teks": self.lembar.at[indeks, "text"] if indeks is not None else "",
            "bisa_batal": bool(self.riwayat),
            "langkah": self.langkah,
        }

    def periksa_versi(self):
        if (self.baca_draf() != self.versi_draf
                or sha256(self.berkas.read_bytes()).hexdigest() != self.versi_csv):
            raise ValueError("Data berubah di sesi lain. Tutup terminal lalu buka ulang alat.")

    def simpan_draf(self, jawaban, dilewati, riwayat):
        self.periksa_versi()
        if jawaban or dilewati:
            data = {"versi_csv": self.versi_csv, "jawaban": jawaban,
                    "dilewati": dilewati, "riwayat": riwayat}
            isi = json.dumps(data).encode()
            sementara = self.draf.with_suffix(".tmp")
            sementara.write_bytes(isi)
            sementara.replace(self.draf)
            self.versi_draf = isi
        else:
            self.draf.unlink(missing_ok=True)
            self.versi_draf = None
        self.jawaban, self.dilewati, self.riwayat = jawaban, dilewati, riwayat

    def terapkan(self):
        if not self.jawaban:
            raise ValueError("Belum ada label untuk diterapkan.")
        perubahan = self.lembar.copy()
        for cid, label in self.jawaban.items():
            perubahan.loc[self.indeks[cid], ["label", "checked"]] = [label, "1"]
        sementara = self.berkas.with_suffix(".csv.tmp")
        perubahan.to_csv(sementara, index=False, encoding="utf-8-sig")
        self.periksa_versi()
        sementara.replace(self.berkas)
        self.draf.unlink()

    def lakukan(self, aksi, langkah):
        if langkah != self.langkah:
            raise ValueError("Daftar komentar sudah berubah. Muat ulang halaman untuk melanjutkan.")
        if aksi == "keluar":
            self.periksa_versi()
            return
        if aksi == "terapkan":
            self.terapkan()
            return

        # Perbarui tampilan hanya jika penyimpanan draf berhasil.
        jawaban = self.jawaban.copy()
        dilewati = self.dilewati.copy()
        riwayat = self.riwayat.copy()
        cid = self.berikutnya()
        if aksi == "batal" and riwayat:
            terakhir = riwayat.pop()
            if terakhir in dilewati:
                dilewati.remove(terakhir)
            else:
                del jawaban[terakhir]
        elif aksi == "ulangi" and cid is None and dilewati:
            dilewati.clear()
            riwayat.clear()
        elif aksi in ("0", "1", "lewati") and cid is not None:
            if aksi == "lewati":
                dilewati.append(cid)
            else:
                jawaban[cid] = aksi
            riwayat.append(cid)
        else:
            raise ValueError("Pilihan tidak tersedia. Muat ulang halaman.")
        self.simpan_draf(jawaban, dilewati, riwayat)
        self.langkah += 1


class Halaman(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def kirim(self, isi, status=200, tipe="application/json"):
        if tipe == "application/json":
            isi = json.dumps(isi).encode()
        self.send_response(status)
        self.send_header("Content-Type", tipe + "; charset=utf-8")
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; connect-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "script-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(isi)

    def do_GET(self):
        if self.path == "/":
            self.kirim((FOLDER / "labelling.html").read_bytes(), tipe="text/html")
        elif self.path in ("/labelling.css", "/labelling.js"):
            tipe = "text/css" if self.path.endswith(".css") else "text/javascript"
            self.kirim((FOLDER / self.path[1:]).read_bytes(), tipe=tipe)
        elif self.path == "/komentar" and self.headers.get("Host") == self.server.alamat:
            with self.server.kunci:
                self.kirim(self.server.sesi.tampilan())
        else:
            self.kirim({}, 404)

    def do_POST(self):
        if (self.path != "/aksi" or self.headers.get("Host") != self.server.alamat
                or self.headers.get("Origin") != self.server.asal
                or self.headers.get("Content-Type") != "application/json"):
            return self.kirim({}, 403)
        try:
            panjang = int(self.headers.get("Content-Length", "0"))
            if not 0 < panjang <= 256:
                return self.kirim({}, 400)
            pesan = json.loads(self.rfile.read(panjang))
            with self.server.kunci:
                sesi = self.server.sesi
                sesi.lakukan(pesan["aksi"], pesan["langkah"])
                if pesan["aksi"] in ("keluar", "terapkan"):
                    if self.server.di_vps:
                        # Setelah CSV berubah, sesi baru harus membaca ulang isi dan versinya.
                        if pesan["aksi"] == "terapkan":
                            self.server.sesi = Sesi("test", sesi.berkas.parent)
                        self.server.sesi.langkah = sesi.langkah + 1
                    self.kirim({"selesai": True})
                    if not self.server.di_vps:
                        self.server.shutdown()
                    return
                self.kirim(self.server.sesi.tampilan())
        except (KeyError, TypeError, json.JSONDecodeError):
            self.kirim({"galat": "Permintaan tidak terbaca."}, 400)
        except ValueError as masalah:
            self.kirim({"galat": str(masalah)}, 409)
        except OSError:
            self.kirim({"galat": "Gagal menyimpan. Periksa izin folder data dan pastikan CSV tidak terkunci."}, 500)


def periksa_salinan(lembar):
    contoh = pd.read_csv(FOLDER / "lembar_uji.csv", dtype=str, keep_default_na=False)
    if (len(contoh) != 2152 or not contoh.cid.is_unique or not contoh.label.eq("").all()
            or not contoh.checked.eq("0").all()):
        raise ValueError("Periksa lembar awal. Harus ada 2.152 ID unik tanpa jawaban.")
    teks = lembar.set_index("cid").text
    if (len(lembar) != len(contoh) or not teks.index.is_unique
            or not contoh.text.eq(contoh.cid.map(teks)).all()):
        raise ValueError("ID atau teks berbeda dari lembar publik. Jangan timpa data yang ada.")


def impor_hasil(berkas):
    # Pertahankan ID YouTube dan teks asli untuk sel 18. Hanya jawaban yang dipindahkan.
    sesi = Sesi("test")
    if sesi.versi_draf is not None or sesi.lembar.checked.ne("0").any() or sesi.lembar.label.ne("").any():
        raise ValueError("Ada draf atau label lokal. Impor dibatalkan agar pekerjaanmu tetap aman.")
    hasil = pd.read_csv(berkas, dtype=str, keep_default_na=False)
    if (list(hasil) != list(sesi.lembar) or not hasil.checked.eq("1").all()
            or not hasil.label.isin(["0", "1"]).all()):
        raise ValueError("Hasil VPS harus berupa CSV dengan seluruh label sudah dikonfirmasi.")
    periksa_salinan(hasil)
    kode = sesi.lembar.cid.map(lambda cid: "uji-" + sha256(cid.encode()).hexdigest()[:16])
    if not kode.is_unique or set(kode) != set(hasil.cid):
        raise ValueError("ID uji lokal berbeda dari kumpulan komentar di VPS.")
    sesi.lembar["label"] = kode.map(hasil.set_index("cid").label)
    sesi.lembar["checked"] = "1"
    sementara = sesi.berkas.with_suffix(".csv.tmp")
    sesi.lembar.to_csv(sementara, index=False, encoding="utf-8-sig")
    sesi.periksa_versi()
    sementara.replace(sesi.berkas)
    print("2.152 jawaban sudah dipasangkan dengan komentar asli. Uji akhir belum dijalankan.")


def buka(nama="test", *, buka_browser=True, domain=None):
    if domain is None:
        sesi = Sesi(nama)
    else:
        if nama != "test" or not re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", domain):
            raise ValueError("Mode VPS hanya untuk test. Isi nama domain saja, misalnya label.contoh.id.")
        folder = Path(os.environ.get("LABELLING_DATA", FOLDER / "data"))
        sesi = Sesi("test", folder)
        periksa_salinan(sesi.lembar)
    with ThreadingHTTPServer(("127.0.0.1", 8765 if domain else 0), Halaman) as server:
        server.sesi = sesi
        server.kunci = Lock()
        server.di_vps = domain is not None
        server.alamat = domain or f"127.0.0.1:{server.server_port}"
        server.asal = ("https://" if domain else "http://") + server.alamat
        print(f"Labelling {sesi.jenis} · {server.asal}", flush=True)
        if not server.di_vps:
            print("Biarkan terminal terbuka. Di browser, pilih Simpan draf & keluar atau Simpan label ke CSV.")
            if buka_browser:
                webbrowser.open(server.asal)
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nama", choices=["review", "test"], default="test", nargs="?")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--vps", metavar="DOMAIN", help="Layani uji manual di balik proxy HTTPS privat.")
    mode.add_argument("--impor", type=Path, metavar="CSV", help="Salin label VPS ke data uji asli di komputer pemilik.")
    opsi = parser.parse_args()
    try:
        if opsi.impor:
            if opsi.nama != "test":
                parser.error("Impor hanya tersedia untuk data uji.")
            impor_hasil(opsi.impor)
        else:
            buka(opsi.nama, domain=opsi.vps)
    except (ValueError, OSError, KeyError) as masalah:
        print(f"Daftar komentar tidak bisa dibuka. Periksa folder data.\n{masalah}")
        raise SystemExit(1)
    except KeyboardInterrupt:
        print("Sesi dihentikan.")
