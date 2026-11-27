"""
Enjin anggaran pengeluaran kebun.

Sumber rujukan: data/pakej_teknologi_tanaman_ekar.xlsx (Sheet1).
Lajur: C jenis komoditi, D kepadatan (pokok/ekar), E anggaran hasil tahunan
(kg/ekar), F..T hasil Tahun 1..15 (kg/ekar), U catatan.

Peraturan (mengikut Excel):
  * E ialah AVERAGE(F:T) bagi sel berangka. Sel kosong atau "-" diabaikan,
    sama seperti fungsi AVERAGE Excel. Untuk komoditi tanpa hasil mengikut
    tahun, E ialah nilai tetap.
  * Tanaman saka (ada hasil mengikut tahun): hasil = nilai pada tahun ke-N.
  * "-" atau kosong sebelum tahun berhasil bermaksud belum berhasil (0).

Andaian tambahan (disahkan pengguna):
  * Umur melebihi Tahun 15: jika Tahun 15 ada nilai, nilai itu digunakan.
  * Umur melebihi tahun terakhir yang berisi bagi tanaman jangka pendek
    (contoh betik, pisang): hasil 0 dan amaran jangka hayat.
  * Umur daripada tahun tanam = tahun rujukan - tahun tanam + 1.

Musim (disahkan pengguna):
  * Nilai jadual tahunan (tanaman saka, termasuk Nanas) dan Halia (Fertigasi)
    ialah anggaran SETAHUN; tidak didarab bilangan musim.
  * Tanaman semusim/satu pusingan lain: anggaran = hasil x luas x bil. musim.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache

import openpyxl

EKAR_PER_HEKTAR = 2.47105  # 2000 pokok/ha = 809.37 pokok/ekar dalam Excel
M2_PER_EKAR = 4046.8564224
MAX_YEAR = 15
DEFAULT_REF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           'data', 'pakej_teknologi_tanaman_ekar.xlsx')

# Julat munasabah (amaran sahaja, bukan ralat)
MAX_REASONABLE_AREA_EKAR = 5000
MAX_REASONABLE_AGE = 60
MAX_REASONABLE_MUSIM = 12

# Anggaran kg/bulan = kg/tahun / bilangan bulan pengeluaran (ditetapkan pengguna).
# Kumpulan dalam senarai ini hanya mengeluarkan hasil pada bulan tertentu;
# kumpulan lain dianggap mengeluarkan hasil sepanjang tahun (12 bulan).
BULAN_SETAHUN = 12
BULAN_PENGELUARAN_KUMPULAN = {
    'buah-buahan bermusim': 4,
}


def bulan_pengeluaran(kumpulan: str) -> int:
    key = ' '.join((kumpulan or '').lower().split())
    return BULAN_PENGELUARAN_KUMPULAN.get(key, BULAN_SETAHUN)
TREE_MISMATCH_RATIO = 0.25


ASAS_UMUR, ASAS_MUSIM, ASAS_TAHUNAN = 'umur', 'musim', 'tahunan'
ASAS_LABEL = {
    ASAS_UMUR: 'Mengikut umur pokok (setahun)',
    ASAS_MUSIM: 'Nilai tetap semusim (x bil. musim)',
    ASAS_TAHUNAN: 'Nilai tetap setahun',
}


@dataclass
class Komoditi:
    nama: str
    kategori: str
    kumpulan: str
    kepadatan: float | None          # pokok per ekar
    hasil_tahunan: float             # kg/ekar (lajur E): purata tahun, atau nilai tetap
    hasil_tahun: dict[int, float]    # {1..N: kg/ekar}, kosong jika nilai tetap
    tahun_akhir: int                 # tahun terakhir yang ada nilai (0 jika nilai tetap)
    catatan: str = ''
    asas: str = ''                   # ASAS_UMUR / ASAS_MUSIM / ASAS_TAHUNAN
    id: int | None = None

    def __post_init__(self):
        if not self.asas:
            # Peraturan asal Excel: jadual tahun => umur; catatan "setahun" => tahunan
            if self.hasil_tahun:
                self.asas = ASAS_UMUR
            elif 'setahun' in self.catatan.lower():
                self.asas = ASAS_TAHUNAN
            else:
                self.asas = ASAS_MUSIM

    @property
    def mengikut_umur(self) -> bool:
        return self.asas == ASAS_UMUR

    @property
    def guna_musim(self) -> bool:
        """Hasil rujukan ialah per musim/pusingan, jadi didarab bil. musim."""
        return self.asas == ASAS_MUSIM


def _num(v):
    """Nombor jika sel berangka, selain itu None (seperti AVERAGE Excel)."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    return None


def bina_komoditi(nama, kategori, kumpulan, kepadatan, hasil_tetap, nilai_tahun,
                  catatan='', asas='', id=None) -> Komoditi | None:
    """Bina Komoditi daripada nilai mentah (Excel atau Tetapan).

    nilai_tahun: senarai hingga 15 nilai (Tahun 1..15); None/"-" = tiada nilai.
    Pulangkan None jika tiada sebarang nilai hasil.
    """
    numeric = {i: v for i, v in ((i, _num(x)) for i, x in enumerate(nilai_tahun or [], 1))
               if v is not None and i <= MAX_YEAR}
    if asas in (ASAS_MUSIM, ASAS_TAHUNAN):
        numeric = {}
    last = max(numeric) if numeric else 0
    # Tahun "-" / kosong sebelum tahun terakhir = belum berhasil (0)
    yrs = {i: numeric.get(i, 0.0) for i in range(1, last + 1)}
    if numeric:
        # AVERAGE Excel: sel berangka sahaja, "-" dan kosong diabaikan
        e = sum(numeric.values()) / len(numeric)
    else:
        e = _num(hasil_tetap)
        if e is None:
            return None
    return Komoditi(nama=str(nama).strip(), kategori=str(kategori or '').strip(),
                    kumpulan=str(kumpulan or '').strip(), kepadatan=_num(kepadatan),
                    hasil_tahunan=e, hasil_tahun=yrs, tahun_akhir=last,
                    catatan=str(catatan or ''), asas=asas, id=id)


def baca_excel_mentah(path: str = DEFAULT_REF) -> list[dict]:
    """Baris mentah daripada Excel rujukan (untuk dimuatkan ke Tetapan)."""
    wb = openpyxl.load_workbook(path, data_only=False)
    ws = wb.worksheets[0]
    rows = []
    for r in range(3, ws.max_row + 1):
        nama = ws.cell(r, 3).value
        if not nama:
            continue
        rows.append({
            'jenis': str(nama).strip(),
            'kategori': ws.cell(r, 1).value, 'kumpulan': ws.cell(r, 2).value,
            'kepadatan': ws.cell(r, 4).value, 'hasil_tetap': ws.cell(r, 5).value,
            'nilai_tahun': [ws.cell(r, 5 + i).value for i in range(1, MAX_YEAR + 1)],
            'catatan': ws.cell(r, 21).value,
        })
    return rows


@lru_cache(maxsize=4)
def load_reference(path: str = DEFAULT_REF) -> dict[str, Komoditi]:
    out: dict[str, Komoditi] = {}
    for row in baca_excel_mentah(path):
        k = bina_komoditi(row['jenis'], row['kategori'], row['kumpulan'], row['kepadatan'],
                          row['hasil_tetap'], row['nilai_tahun'], row['catatan'])
        if k is not None:
            out[k.nama.lower()] = k
    return out


def senarai_komoditi(ref: dict[str, Komoditi] | None = None) -> list[dict]:
    ref = load_reference() if ref is None else ref
    return [
        {'nama': k.nama, 'kategori': k.kategori, 'kumpulan': k.kumpulan,
         'kepadatan': k.kepadatan, 'mengikut_umur': k.mengikut_umur,
         'guna_musim': k.guna_musim,
         'tahun_akhir': k.tahun_akhir, 'catatan': k.catatan}
        for k in sorted(ref.values(), key=lambda x: x.nama)
    ]


def luas_ke_ekar(luas: float, unit: str) -> float:
    u = (unit or '').strip().lower()
    if u in ('ekar', 'acre'):
        return luas
    if u in ('hektar', 'ha', 'hectare'):
        return luas * EKAR_PER_HEKTAR
    if u in ('m2', 'meter persegi', 'meter_persegi'):
        return luas / M2_PER_EKAR
    raise ValueError(f"Unit luas tidak dikenali: {unit!r}")


def umur_dari_tahun_tanam(tahun_tanam: int, tahun_rujukan: int) -> int:
    return tahun_rujukan - tahun_tanam + 1


MAX_PECAHAN_UMUR = 15


@dataclass
class PecahanUmur:
    """Sebahagian pokok dalam lot yang sama umur, sebagai peratus jumlah pokok."""
    peratus: float | None
    umur: int | None = None
    tahun_tanam: int | None = None


@dataclass
class Lot:
    komoditi: str
    luas: float
    unit_luas: str = 'ekar'
    umur: int | None = None
    tahun_tanam: int | None = None
    bil_pokok: int | None = None
    bil_musim: int | None = None
    pecahan_umur: list[PecahanUmur] = field(default_factory=list)


@dataclass
class HasilLot:
    komoditi: str
    luas_ekar: float
    luas_hektar: float
    umur: int | None
    hasil_per_ekar: float            # nilai rujukan (per musim jika guna_musim);
                                     # purata berwajaran jika umur bercampur
    anggaran_kg: float               # anggaran setahun
    anggaran_berasaskan_pokok_kg: float | None
    bil_pokok: int | None
    kg_per_pokok: float | None       # setahun
    bil_musim: int | None = None     # None jika tidak berkaitan
    ralat: list[str] = field(default_factory=list)
    amaran: list[str] = field(default_factory=list)
    pecahan_umur: list[dict] = field(default_factory=list)
    bulan_pengeluaran: int = 12      # pembahagi untuk kg/bulan
    anggaran_kg_bulan: float = 0.0   # anggaran_kg / bulan_pengeluaran


def hasil_per_ekar(k: Komoditi, umur: int | None) -> tuple[float, list[str]]:
    """Hasil kg/ekar untuk umur tertentu + senarai amaran."""
    warn: list[str] = []
    if not k.mengikut_umur:
        return k.hasil_tahunan, warn
    if umur is None:
        raise ValueError("Umur pokok diperlukan")
    if umur <= k.tahun_akhir:
        return k.hasil_tahun[umur], warn
    if k.tahun_akhir >= MAX_YEAR:
        warn.append(f"Umur {umur} tahun melebihi jadual rujukan ({MAX_YEAR} tahun); "
                    f"hasil Tahun {MAX_YEAR} digunakan.")
        return k.hasil_tahun[MAX_YEAR], warn
    warn.append(f"Umur {umur} tahun melebihi data rujukan {k.nama} "
                f"(hingga Tahun {k.tahun_akhir}); hasil dianggap 0.")
    return 0.0, warn


def _kira_umur(umur, tahun_tanam, tahun_rujukan, ralat, label=''):
    if umur is None and tahun_tanam is not None:
        if tahun_tanam > tahun_rujukan:
            ralat.append(f"{label}Tahun tanam melebihi tahun rujukan.")
            return None
        umur = umur_dari_tahun_tanam(tahun_tanam, tahun_rujukan)
    if umur is not None and umur < 1:
        ralat.append(f"{label}Umur pokok mesti sekurang-kurangnya 1 tahun.")
    return umur


def _sahkan_pecahan(pecahan, tahun_rujukan, ralat) -> list[tuple[int, float]]:
    """Sahkan kategori umur. Jumlah peratus WAJIB tepat 100%."""
    out = []
    jumlah = 0.0
    baris_ok = True
    for i, p in enumerate(pecahan, 1):
        lbl = f"Kategori umur {i}: "
        n_ralat = len(ralat)
        if p.umur is None and p.tahun_tanam is None:
            ralat.append(lbl + "umur pokok atau tahun tanam diperlukan.")
            u = None
        else:
            u = _kira_umur(p.umur, p.tahun_tanam, tahun_rujukan, ralat, lbl)
        if p.peratus is None or p.peratus <= 0:
            ralat.append(lbl + "peratus mesti lebih daripada 0%.")
            baris_ok = False
        elif p.peratus > 100:
            ralat.append(lbl + "peratus tidak boleh melebihi 100%.")
            baris_ok = False
        else:
            jumlah += p.peratus
        if len(ralat) == n_ralat:
            out.append((u, p.peratus))
    if baris_ok:
        jumlah = round(jumlah, 2)
        if jumlah > 100:
            ralat.append(f"Jumlah peratus kategori umur ialah {jumlah:g}%; "
                         f"tidak boleh melebihi 100%.")
        elif jumlah < 100:
            ralat.append(f"Jumlah peratus kategori umur ialah {jumlah:g}%; mesti tepat 100%.")
    return out


def kira_lot(lot: Lot, tahun_rujukan: int, ref: dict[str, Komoditi] | None = None) -> HasilLot:
    ref = load_reference() if ref is None else ref
    ralat: list[str] = []
    amaran: list[str] = []
    k = ref.get((lot.komoditi or '').strip().lower())
    luas_ekar = 0.0

    if k is None:
        ralat.append("Komoditi tidak dijumpai dalam jadual rujukan.")
    if lot.luas is None or lot.luas <= 0:
        ralat.append("Luas bertanam mesti lebih daripada 0.")
    else:
        try:
            luas_ekar = luas_ke_ekar(lot.luas, lot.unit_luas)
        except ValueError as e:
            ralat.append(str(e))

    pecahan_input = lot.pecahan_umur[:MAX_PECAHAN_UMUR]
    guna_pecahan = bool(pecahan_input) and (k is None or k.mengikut_umur)
    if pecahan_input and not guna_pecahan:
        amaran.append("Komoditi ini tidak mengikut umur pokok; kategori umur diabaikan.")

    umur = None
    bahagian: list[tuple[int, float]] = []
    if guna_pecahan:
        bahagian = _sahkan_pecahan(pecahan_input, tahun_rujukan, ralat)
    else:
        umur = _kira_umur(lot.umur, lot.tahun_tanam, tahun_rujukan, ralat)
        if k is not None and k.mengikut_umur and umur is None and not any(
                'Tahun tanam' in e for e in ralat):
            ralat.append("Umur pokok atau tahun tanam diperlukan bagi komoditi ini.")
    if lot.bil_pokok is not None and lot.bil_pokok < 0:
        ralat.append("Bilangan pokok tidak boleh negatif.")

    musim = None
    if k is not None and k.guna_musim:
        musim = 1 if lot.bil_musim is None else lot.bil_musim
        if musim < 1:
            ralat.append("Bilangan musim mesti sekurang-kurangnya 1.")

    if ralat:
        return HasilLot(lot.komoditi, luas_ekar, luas_ekar / EKAR_PER_HEKTAR, umur,
                        0.0, 0.0, None, lot.bil_pokok, None, musim, ralat, amaran)

    if luas_ekar > MAX_REASONABLE_AREA_EKAR:
        amaran.append(f"Luas {luas_ekar:,.1f} ekar luar julat munasabah.")
    if umur is not None and umur > MAX_REASONABLE_AGE:
        amaran.append(f"Umur {umur} tahun luar julat munasabah.")
    if not k.mengikut_umur and umur is not None:
        amaran.append("Komoditi semusim: umur tidak mempengaruhi anggaran.")
    if musim is not None and musim > MAX_REASONABLE_MUSIM:
        amaran.append(f"{musim} musim setahun luar julat munasabah.")
    if musim is None and lot.bil_musim not in (None, 1):
        amaran.append("Nilai rujukan komoditi ini sudah setahun; bilangan musim diabaikan.")

    pecahan_out: list[dict] = []
    if guna_pecahan:
        # Purata berwajaran: sum(hasil umur_i x peratus_i)
        hpe = 0.0
        for i, (u, p) in enumerate(bahagian, 1):
            h, w = hasil_per_ekar(k, u)
            amaran += [f"Kategori umur {i}: {x}" for x in w]
            if u > MAX_REASONABLE_AGE:
                amaran.append(f"Kategori umur {i}: umur {u} tahun luar julat munasabah.")
            f = p / 100
            hpe += h * f
            pecahan_out.append({
                'umur': u, 'peratus': p, 'hasil_per_ekar': h,
                'luas_ekar': luas_ekar * f,
                'anggaran_kg': h * luas_ekar * f,
                'bil_pokok': lot.bil_pokok * f if lot.bil_pokok else None,
            })
    else:
        hpe, w = hasil_per_ekar(k, umur)
        amaran += w
    kg_setahun_per_ekar = hpe * (musim or 1)
    kg = kg_setahun_per_ekar * luas_ekar

    kg_pokok = None
    kg_dari_pokok = None
    if k.kepadatan:
        kg_pokok = kg_setahun_per_ekar / k.kepadatan
        if lot.bil_pokok:
            kg_dari_pokok = kg_pokok * lot.bil_pokok
            expected = k.kepadatan * luas_ekar
            if expected and abs(lot.bil_pokok - expected) / expected > TREE_MISMATCH_RATIO:
                amaran.append(
                    f"Bilangan pokok {lot.bil_pokok:,} berbeza lebih 25% daripada "
                    f"{expected:,.0f} (kepadatan rujukan x luas).")
    elif lot.bil_pokok:
        amaran.append("Tiada kepadatan rujukan; anggaran berasaskan pokok tidak dikira.")

    bulan = bulan_pengeluaran(k.kumpulan)
    return HasilLot(k.nama, luas_ekar, luas_ekar / EKAR_PER_HEKTAR, umur, hpe, kg,
                    kg_dari_pokok, lot.bil_pokok, kg_pokok, musim, ralat, amaran, pecahan_out,
                    bulan, kg / bulan)


def kira_rekod(lots: list[Lot], tahun_rujukan: int,
               ref: dict[str, Komoditi] | None = None) -> dict:
    ref = load_reference() if ref is None else ref
    hasil = [kira_lot(l, tahun_rujukan, ref) for l in lots]
    ok = [h for h in hasil if not h.ralat]
    jumlah = sum(h.anggaran_kg for h in ok)
    luas_e = sum(h.luas_ekar for h in ok)
    luas_h = sum(h.luas_hektar for h in ok)
    pokok = sum(h.bil_pokok for h in ok if h.bil_pokok)

    def tambah(g, key, luas, kg):
        d = g.setdefault(key, {'luas_ekar': 0.0, 'anggaran_kg': 0.0})
        d['luas_ekar'] += luas
        d['anggaran_kg'] += kg

    def group(keyfn):
        g: dict[str, dict] = {}
        for h in ok:
            tambah(g, keyfn(h), h.luas_ekar, h.anggaran_kg)
        return g

    # Pecahan umur: setiap kategori umur dikira dalam kumpulan umurnya sendiri
    ikut_umur: dict[str, dict] = {}
    for h in ok:
        if h.pecahan_umur:
            for p in h.pecahan_umur:
                tambah(ikut_umur, f"Tahun {p['umur']}", p['luas_ekar'], p['anggaran_kg'])
        else:
            tambah(ikut_umur, 'Semusim' if h.umur is None else f'Tahun {h.umur}',
                   h.luas_ekar, h.anggaran_kg)

    return {
        'tahun_rujukan': tahun_rujukan,
        'lot': [h.__dict__ for h in hasil],
        'ringkasan': {
            'jumlah_anggaran_kg': jumlah,
            # Jumlah setiap lot (kg/tahun / bulan pengeluaran lot itu)
            'jumlah_anggaran_kg_bulan': sum(h.anggaran_kg_bulan for h in ok),
            'jumlah_luas_ekar': luas_e,
            'jumlah_luas_hektar': luas_h,
            'purata_kg_per_ekar': jumlah / luas_e if luas_e else None,
            'purata_kg_per_hektar': jumlah / luas_h if luas_h else None,
            'jumlah_pokok': pokok or None,
            'purata_kg_per_pokok': jumlah / pokok if pokok else None,
            'mengikut_komoditi': group(lambda h: h.komoditi),
            'mengikut_umur': ikut_umur,
            'mengikut_musim': group(lambda h: 'Tahunan' if h.bil_musim is None
                                    else f'{h.bil_musim} musim'),
            'bil_lot_sah': len(ok),
            'bil_lot_ralat': len(hasil) - len(ok),
        },
    }
