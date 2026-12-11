import json
from abc import ABC, abstractmethod

# 0. Aturan evaluasi yang dapat diatur (menggantikan literal +25 dan 100)
class AturanEvaluasi:
    def __init__(self, kenaikan=25, batas=100):
        self.kenaikan = kenaikan
        self.batas = batas

    def ke_dict(self):
        return {"kenaikan": self.kenaikan, "batas": self.batas}


def muat_aturan(path="data/aturan.json"):
    """Muat bobot evaluasi dari JSON bila tersedia, dengan nilai awal 25/100."""
    aturan = AturanEvaluasi()
    try:
        f = open(path, "r")
        data = json.load(f)
        f.close()
        k = data.get("kenaikan", aturan.kenaikan)
        b = data.get("batas", aturan.batas)
        if isinstance(k, (int, float)) and isinstance(b, (int, float)) and k > 0 and b > 0:
            return AturanEvaluasi(k, b)
    except Exception:
        pass
    return aturan

# 1. Induk abstrak (kontrak kosong)
class Pegawai(ABC):
    def __init__(self, nama, id_pegawai, gaji):
        self.nama = nama
        self.id_pegawai = id_pegawai
        self._poin = 0
        self.__gaji = gaji
    @abstractmethod
    def aktivitas(self):
        pass
    @abstractmethod
    def layani(self):
        pass
    def get_gaji(self):
        return self.__gaji
    def set_gaji(self, nominal):
        if nominal > 0:
            self.__gaji = nominal
            return True
        return False
    def get_poin(self):
        return self._poin
    def info(self):
        return self.nama + " (" + self.id_pegawai + ") | " + str(self.aktivitas()) + " | gaji:" + str(self.__gaji) + " | poin:" + str(self._poin)
    def ke_dict(self):
        return {"peran": self.__class__.__name__, "nama": self.nama, "id": self.id_pegawai, "gaji": self.__gaji, "poin": self._poin}

# 2-3. Perantara
class FrontOfHouse(Pegawai):
    def layani(self):
        return "Tersenyum dan menyapa pelanggan."

class BackOfHouse(Pegawai):
    def layani(self):
        return "Fokus produksi, tidak langsung melayani."

# 4-7. Peran nyata
class Waiter(FrontOfHouse):
    def aktivitas(self):
        return "Mengantar pesanan ke meja."

class Kasir(FrontOfHouse):
    def aktivitas(self):
        return "Memproses pembayaran di kasir."

class Baker(BackOfHouse):
    def __init__(self, nama, id_pegawai, gaji, spesialisasi="Pastry"):
        super().__init__(nama, id_pegawai, gaji)
        self.spesialisasi = spesialisasi
    def aktivitas(self):
        return "Memanggang roti (Spesialis: " + self.spesialisasi + ")."
    def ke_dict(self):
        d = super().ke_dict()
        d["spesialisasi"] = self.spesialisasi
        return d

class Barista(BackOfHouse):
    def __init__(self, nama, id_pegawai, gaji, spesialisasi="Menyeduh Kopi"):
        super().__init__(nama, id_pegawai, gaji)
        self.spesialisasi = spesialisasi
    def aktivitas(self):
        return "Menyeduh kopi dan meracik minuman.(Spesialis: " + self.spesialisasi + ")."
    def ke_dict(self):
        d = super().ke_dict()
        d["spesialisasi"] = self.spesialisasi
        return d

# 8. Pendaftar peran (registry) -> satu titik pemilihan kelas konkret
DAFTAR_PERAN = {
    "Waiter": (Waiter, None),
    "Kasir": (Kasir, None),
    "Baker": (Baker, "Pastry"),
    "Barista": (Barista, "Menyeduh Kopi"),
}

# Pembangun ulang dari JSON (tanpa if/elif, lookup registry)
def buat_pegawai(d):
    peran = d.get("peran", "Waiter")
    kelas, spes_default = DAFTAR_PERAN.get(peran, DAFTAR_PERAN["Waiter"])
    if peran not in DAFTAR_PERAN:
        print("Peringatan: peran '" + str(peran) + "' tidak dikenal, dianggap Waiter.")
    args = [d["nama"], d["id"], d["gaji"]]
    if spes_default is not None:
        args.append(d.get("spesialisasi", spes_default))
    p = kelas(*args)
    p._poin = d.get("poin", 0)
    return p


def buat_dari_form(nama, ide, gaji, peran, spes=None):
    """Satu jalur pembuatan objek untuk menu CLI dan GUI."""
    d = {"peran": peran, "nama": nama, "id": ide, "gaji": gaji}
    if spes is not None:
        d["spesialisasi"] = spes
    return buat_pegawai(d)

# 9. Wadah (aggregation)
class ShiftKerja:
    def __init__(self, nama_shift):
        self.nama_shift = nama_shift
        self.daftar = []
    def tambah(self, p):
        self.daftar.append(p)
    def hapus(self, id_pegawai):
        for i in range(len(self.daftar)):
            if self.daftar[i].id_pegawai == id_pegawai:
                del self.daftar[i]
                return True
        return False
    def cari(self, id_pegawai):
        for p in self.daftar:
            if p.id_pegawai == id_pegawai:
                return p
        return None
    def ke_dict(self):
        daftar = []
        for p in self.daftar:
            daftar.append(p.ke_dict())
        return {"nama": self.nama_shift, "isi": daftar}

def buat_shift(d):
    s = ShiftKerja(d["nama"])
    for item in d.get("isi", []):
        s.tambah(buat_pegawai(item))
    return s

# 10. Pengawas (dependency ke Pegawai)
class StoreManager:
    def __init__(self, nama, aturan=None):
        self.nama = nama
        self.aturan = aturan if aturan is not None else AturanEvaluasi()
    def evaluasi(self, p):
        # Poin naik sesuai bobot yang diatur (bawaan: +25 per evaluasi, 0 -> 100)
        if p._poin < self.aturan.batas:
            p._poin = p._poin + self.aturan.kenaikan
            if p._poin > self.aturan.batas:
                p._poin = self.aturan.batas
        if p._poin >= self.aturan.batas:
            return self.nama + " menilai " + p.nama + " poin=" + str(self.aturan.batas) + " (DIPECAT)"
        return self.nama + " menilai " + p.nama + " poin=" + str(p._poin)
    def pecat(self, cafe, id_pegawai, tanggal):
        for s in cafe.jadwal:
            p = s.cari(id_pegawai)
            if p is not None:
                if p._poin >= self.aturan.batas:
                    s.hapus(id_pegawai)
                    data = p.ke_dict()
                    data["tanggal_pecat"] = tanggal
                    cafe.riwayat_pecat.append(data)
                    return p.nama + " (" + id_pegawai + ") DIPECAT tgl " + tanggal + " dan dihapus dari shift " + s.nama_shift
                return p.nama + " belum bisa dipecat, poin=" + str(p._poin) + " (batas " + str(self.aturan.batas) + ")"
        return "ID tidak ketemu."

# 11. Koordinator (composition ke Shift)
class SistemCafe:
    def __init__(self, nama_cafe):
        self.nama_cafe = nama_cafe
        self.jadwal = []
        self.riwayat_pecat = []
    def atur_shift(self, s):
        self.jadwal.append(s)
    def cari_shift(self, nama):
        for s in self.jadwal:
            if s.nama_shift == nama:
                return s
        return None
    def cari_pegawai(self, id_pegawai):
        for s in self.jadwal:
            p = s.cari(id_pegawai)
            if p is not None:
                return p
        return None
    def tambah_pegawai(self, orang, nama_shift):
        """Facade: masukkan objek ke shift, buat shift bila belum ada."""
        shift = self.cari_shift(nama_shift)
        if shift is None:
            shift = ShiftKerja(nama_shift)
            self.atur_shift(shift)
        shift.tambah(orang)
        return shift
    def teks_operasional(self):
        garis = ["=== Operasional " + self.nama_cafe + " ==="]
        for s in self.jadwal:
            garis.append(">> Shift " + s.nama_shift + " (" + str(len(s.daftar)) + " orang)")
            if len(s.daftar) == 0:
                garis.append("   (belum ada pegawai)")
            for p in s.daftar:
                garis.append("   - " + p.nama + " (" + p.__class__.__name__ + "): " + str(p.aktivitas()))
        return "\n".join(garis) + "\n"
    def teks_laporan(self):
        garis = ["=== Laporan " + self.nama_cafe + " ==="]
        for s in self.jadwal:
            garis.append("- Shift " + s.nama_shift)
            for p in s.daftar:
                garis.append("  " + p.info() + " | " + p.layani())
        garis.append("--- Laporan Pemecatan ---")
        if len(self.riwayat_pecat) == 0:
            garis.append("  (belum ada yang dipecat)")
        for d in self.riwayat_pecat:
            garis.append("  " + d["nama"] + " (" + d["id"] + ") DIPECAT tgl " + d.get("tanggal_pecat", "-"))
        return "\n".join(garis) + "\n"
    def operasional(self):
        print(self.teks_operasional(), end="")
    def laporan(self):
        print(self.teks_laporan(), end="")

# 12. Penyimpanan JSON (metode biasa, tanpa dekorator)
class DatabaseJSON:
    def __init__(self, path):
        self.path = path
    def simpan(self, cafe):
        daftar = []
        for s in cafe.jadwal:
            daftar.append(s.ke_dict())
        data = {"nama_cafe": cafe.nama_cafe, "shift": daftar, "pecat": cafe.riwayat_pecat}
        f = open(self.path, "w")
        json.dump(data, f, indent=2)
        f.close()
    def muat(self, cafe):
        try:
            f = open(self.path, "r")
            data = json.load(f)
            f.close()
        except Exception:
            return False
        cafe.nama_cafe = data.get("nama_cafe", cafe.nama_cafe)
        cafe.jadwal = []
        for item in data.get("shift", []):
            cafe.atur_shift(buat_shift(item))
        cafe.riwayat_pecat = data.get("pecat", [])
        return True

def contoh_awal():
    cafe = SistemCafe("Belbel Cafe")
    s1 = ShiftKerja("Pagi")
    s1.tambah(Waiter("Andi", "W01", 3000000.0))
    s1.tambah(Kasir("Budi", "K01", 3200000.0))
    s2 = ShiftKerja("Sore")
    s2.tambah(Baker("Cici", "B01", 4000000.0, "Pastry"))
    s2.tambah(Barista("Dedi", "R01", 3500000.0))
    cafe.atur_shift(s1)
    cafe.atur_shift(s2)
    return cafe

def contoh_fitur():
    # # Contoh pakai semua fitur via code (tidak dipanggil program, hanya bahan presentasi)
    # # 1. Lahir objek via konstruktor __init__ otomatis jalan
    # # Waiter tanpa __init__ -> warisi Pegawai: nama/id public, _poin protected, __gaji private
    andi = Waiter("Andi", "W01", 3000000.0) # # self.nama, self.id_pegawai, self._poin=0, self.__gaji menempel
    # # 2. Baker/Barista pakai super().__init__ + tambah spesialisasi public
    cici = Baker("Cici", "B01", 4000000.0, "Pastry") # # pinjam induk dulu baru tambah spesialisasi
    dedi = Barista("Dedi", "R01", 3500000.0) # # default spesialisasi = Menyeduh Kopi
    # # 3. get_gaji -> baca __gaji private yang dikunci
    andi.get_gaji() # # contoh: 3000000.0
    # # 4. set_gaji -> tulis aman, True jika >0, False jika ditolak
    andi.set_gaji(3500000.0) # # berhasil, gaji baru menempel
    andi.set_gaji(-5) # # ditolak, gaji lama awet
    # # 5. get_poin -> baca _poin protected, awal 0
    andi.get_poin() # # contoh: 0
    # # 6. info + ke_dict -> ringkasan + kamus JSON (peran otomatis via __class__.__name__)
    andi.info() # # nama + aktivitas + gaji + poin
    andi.ke_dict() # # {"peran": "Waiter", "nama":.., "id":.., "gaji":.., "poin":..}
    # # 7. aktivitas + layani -> polimorfisme, 1 perintah beda hasil
    andi.aktivitas() # # Waiter: antar, Kasir: bayar, Baker: panggang, Barista: seduh
    andi.layani() # # Front ramah vs Back dapur
    # # 8. ShiftKerja: wadah aggregation (daftar=[])
    s1 = ShiftKerja("Pagi") # # self.nama_shift + self.daftar=[]
    s1.tambah(andi) # # masuk daftar via append
    s1.cari("W01") # # ketemu->objek, tidak->None
    # # 9. SistemCafe: koordinator composition (jadwal=[], riwayat_pecat=[])
    cafe = SistemCafe("Belbel Cafe") # # self.nama_cafe menempel
    cafe.atur_shift(s1) # # shift masuk jadwal
    cafe.cari_shift("Pagi") # # cari shift by nama
    cafe.cari_pegawai("W01") # # cari ke semua shift via s.cari
    cafe.operasional() # # loop p.aktivitas()
    cafe.laporan() # # loop p.info()+p.layani() + laporan pecat
    # # 10. StoreManager: evaluasi +25, pecat saat 100
    mgr = StoreManager("Pak Anton") # # self.nama menempel
    mgr.evaluasi(andi) # # 0->25->50->75->100, sentuh _poin langsung (masih kalangan kafe)
    mgr.pecat(cafe, "W01", "07-10-2026") # # hapus dari shift + arsip tanggal, tolak jika poin<100
    s1.hapus("W01") # # keluarkan langsung, True/False
    # # 11. DatabaseJSON: simpan/muat JSON
    db = DatabaseJSON("data/karyawan.json") # # self.path menempel
    db.simpan(cafe) # # dump nama_cafe, shift, pecat
    db.muat(cafe) # # load + buat ulang via peran, gagal->False
    return andi # # kembalikan contoh agar bisa dicek

def tanya_angka(teks):
    s = input(teks).strip()
    s = s.replace(",", ".")
    titik = s.replace(".", "", 1)
    if len(s) > 0 and titik.isdigit():
        return float(s)
    return -1

def menu(cafe, manager, db):
    while True:
        print("")
        print("1 Tambah | 2 Laporan | 3 Evaluasi | 4 Operasional | 5 Shift | 6 Gaji | 7 Simpan+Keluar")
        p = input("Pilih 1-7: ")
        if p == "1":
            nama = input("Nama: ").strip()
            ide = input("ID: ").strip()
            if nama == "" or ide == "":
                print("Nama dan ID tidak boleh kosong.")
                continue
            if cafe.cari_pegawai(ide) is not None:
                print("ID sudah dipakai.")
                continue
            gaji = tanya_angka("Gaji: ")
            if gaji <= 0:
                print("Gaji harus angka positif.")
                continue
            print("Peran: 1 Waiter 2 Kasir 3 Baker 4 Barista")
            r = input("Pilih peran: ")
            peran = {"1": "Waiter", "2": "Kasir", "3": "Baker", "4": "Barista"}.get(r, "Waiter")
            spes = None
            if peran == "Baker":
                spes = input("Spesialisasi Baker: ").strip() or "Pastry"
            elif peran == "Barista":
                spes = input("Spesialisasi Barista (kosongkan = Menyeduh Kopi): ").strip() or "Menyeduh Kopi"
            orang = buat_dari_form(nama, ide, gaji, peran, spes)
            print("Shift ada:", ", ".join([s.nama_shift for s in cafe.jadwal]))
            ns = input("Masuk shift mana (ketik nama baru untuk buat shift baru): ").strip()
            if ns == "":
                print("Nama shift tidak boleh kosong, pegawai dibatalkan.")
                continue
            shift = cafe.tambah_pegawai(orang, ns)
            print(orang.info() + " masuk " + shift.nama_shift)
        elif p == "2":
            cafe.laporan()
        elif p == "3":
            ide = input("ID dinilai: ").strip()
            orang = cafe.cari_pegawai(ide)
            if orang is None:
                print("Tidak ketemu (mungkin sudah dipecat).")
                continue
            print(manager.evaluasi(orang))
            if orang.get_poin() >= manager.aturan.batas:
                tgl = input("Tanggal pecat (misal 07-10-2026): ").strip()
                if tgl == "":
                    tgl = "tanpa-tanggal"
                print(manager.pecat(cafe, ide, tgl))
        elif p == "4":
            cafe.operasional()
        elif p == "5":
            print("Kelola shift: 1 Buat baru | 2 Hapus kosong | 3 Pindah pegawai | 4 Kembali")
            q = input("Pilih 1-4: ").strip()
            if q == "1":
                ns = input("Nama shift baru: ").strip()
                if ns == "":
                    print("Nama tidak boleh kosong.")
                elif cafe.cari_shift(ns) is not None:
                    print("Shift sudah ada.")
                else:
                    cafe.atur_shift(ShiftKerja(ns))
                    print("Shift " + ns + " dibuat.")
            elif q == "2":
                ns = input("Nama shift dihapus: ").strip()
                s = cafe.cari_shift(ns)
                if s is None:
                    print("Tidak ketemu.")
                elif len(s.daftar) > 0:
                    print("Tidak bisa, masih ada " + str(len(s.daftar)) + " pegawai. Pindahkan dulu.")
                else:
                    cafe.jadwal.remove(s)
                    print("Shift " + ns + " dihapus.")
            elif q == "3":
                ide = input("ID pegawai dipindah: ").strip()
                asal = None
                orang = None
                for s in cafe.jadwal:
                    orang = s.cari(ide)
                    if orang is not None:
                        asal = s
                        break
                if orang is None:
                    print("Tidak ketemu.")
                else:
                    print("Shift ada:", ", ".join([s.nama_shift for s in cafe.jadwal]))
                    ns = input("Pindah ke shift (ketik baru untuk buat): ").strip()
                    if ns == "":
                        print("Dibatalkan.")
                    else:
                        tujuan = cafe.cari_shift(ns)
                        if tujuan is None:
                            tujuan = ShiftKerja(ns)
                            cafe.atur_shift(tujuan)
                        asal.hapus(ide)
                        tujuan.tambah(orang)
                        print(orang.nama + " pindah " + asal.nama_shift + " -> " + tujuan.nama_shift)
        elif p == "6":
            ide = input("ID diubah gajinya: ").strip()
            orang = cafe.cari_pegawai(ide)
            if orang is None:
                print("Tidak ketemu.")
                continue
            print("Gaji sekarang: " + str(orang.get_gaji()))
            gaji = tanya_angka("Gaji baru: ")
            if orang.set_gaji(gaji):
                print("Gaji baru: " + str(orang.get_gaji()))
            else:
                print("Ditolak, harus angka positif.")
        elif p == "7":
            db.simpan(cafe)
            print("Tersimpan di " + db.path)
            break
        else:
            print("Pilih 1 sampai 7.")

if __name__ == "__main__":
    PATH = "data/karyawan.json"
    cafe = SistemCafe("Belbel Cafe")
    manager = StoreManager("Pak Anton", muat_aturan())
    db = DatabaseJSON(PATH)
    ok = db.muat(cafe)
    if not ok:
        cafe = contoh_awal()
        db.simpan(cafe)
        print("Data contoh dibuat + disimpan.")
    cafe.laporan()
    cafe.operasional()
    menu(cafe, manager, db)
