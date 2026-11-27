import os
import sys

import openpyxl
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import estimator as est  # noqa: E402

TY = 2026


def lot(**kw):
    return est.kira_lot(est.Lot(**kw), TY)


def test_durian_year5_per_acre():
    r = lot(komoditi='Durian', luas=2, unit_luas='ekar', umur=5)
    assert r.hasil_per_ekar == 1493.29
    assert r.anggaran_kg == pytest.approx(2986.58)


def test_hektar_conversion():
    r = lot(komoditi='Durian', luas=1, unit_luas='hektar', umur=5)
    assert r.luas_ekar == pytest.approx(2.47105)
    assert r.anggaran_kg == pytest.approx(1493.29 * 2.47105)


def test_density_matches_hectare_basis():
    # Excel: 2000 pokok/ha = 809.37 pokok/ekar
    assert 2000 / est.EKAR_PER_HEKTAR == pytest.approx(809.37, abs=0.01)


def test_dash_before_fruiting_is_zero():
    assert lot(komoditi='Mangga', luas=1, umur=1).anggaran_kg == 0


def test_blank_before_fruiting_is_zero():
    assert lot(komoditi='Durian', luas=1, umur=2).anggaran_kg == 0


def test_age_from_planting_year():
    r = lot(komoditi='Durian', luas=1, tahun_tanam=2022)  # 2026-2022+1 = 5
    assert r.umur == 5 and r.hasil_per_ekar == 1493.29


def test_age_beyond_15_uses_year15_with_warning():
    r = lot(komoditi='Durian', luas=1, umur=20)
    assert r.hasil_per_ekar == 7466.45 and r.amaran


def test_short_lived_crop_beyond_lifespan_is_zero():
    r = lot(komoditi='Betik', luas=1, umur=4)
    assert r.anggaran_kg == 0 and r.amaran


def test_seasonal_crop_ignores_age():
    r = lot(komoditi='Bayam', luas=1.5, unit_luas='ekar')
    assert r.anggaran_kg == pytest.approx(6070.28 * 1.5)


def test_age_required_for_perennial():
    assert lot(komoditi='Durian', luas=1).ralat


@pytest.mark.parametrize('luas', [0, -1, None])
def test_invalid_area(luas):
    assert lot(komoditi='Durian', luas=luas, umur=5).ralat


def test_unknown_commodity_and_unit():
    assert lot(komoditi='Xyz', luas=1, umur=1).ralat
    assert lot(komoditi='Durian', luas=1, unit_luas='km', umur=5).ralat


def test_tree_based_estimate_and_mismatch_warning():
    r = lot(komoditi='Durian', luas=1, umur=5, bil_pokok=50)
    assert r.kg_per_pokok == pytest.approx(1493.29 / 49.78)
    assert r.anggaran_berasaskan_pokok_kg == pytest.approx(50 * 1493.29 / 49.78)
    assert not r.amaran
    r2 = lot(komoditi='Durian', luas=1, umur=5, bil_pokok=500)
    assert any('25%' in a for a in r2.amaran)


def test_average_column_matches_excel_formula():
    # Setiap nilai lajur E yang berformula mesti sama dengan AVERAGE Excel
    wb = openpyxl.load_workbook(est.DEFAULT_REF)
    ws = wb.worksheets[0]
    ref = est.load_reference()
    checked = 0
    for r in range(3, ws.max_row + 1):
        f = ws.cell(r, 5).value
        if isinstance(f, str) and f.startswith('=AVERAGE'):
            vals = [v for v in (ws.cell(r, c).value for c in range(6, 21))
                    if isinstance(v, (int, float))]
            # julat formula
            rng = f[len('=AVERAGE('):-1]
            a, b = rng.split(':')
            c1 = openpyxl.utils.column_index_from_string(''.join(ch for ch in a if ch.isalpha()))
            c2 = openpyxl.utils.column_index_from_string(''.join(ch for ch in b if ch.isalpha()))
            vals = [v for v in (ws.cell(r, c).value for c in range(c1, c2 + 1))
                    if isinstance(v, (int, float))]
            name = str(ws.cell(r, 3).value).strip().lower()
            assert ref[name].hasil_tahunan == pytest.approx(sum(vals) / len(vals)), name
            checked += 1
    assert checked > 10


def test_seasonal_multiplied_by_musim():
    r = lot(komoditi='Bayam', luas=2, bil_musim=3)
    assert r.bil_musim == 3
    assert r.anggaran_kg == pytest.approx(6070.28 * 2 * 3)


def test_musim_defaults_to_one_and_rejects_zero():
    assert lot(komoditi='Bayam', luas=1).bil_musim == 1
    assert lot(komoditi='Bayam', luas=1, bil_musim=0).ralat


def test_musim_warning_above_12():
    assert lot(komoditi='Kangkung', luas=1, bil_musim=13).amaran


def test_annual_values_not_multiplied():
    # Disahkan pengguna: Nanas & Halia (Fertigasi) sudah anggaran setahun
    nanas = lot(komoditi='Nanas', luas=1, umur=2, bil_musim=3)
    assert nanas.anggaran_kg == pytest.approx(21246) and nanas.bil_musim is None
    assert nanas.amaran
    halia = lot(komoditi='Halia (Fertigasi)', luas=1, bil_musim=2)
    assert halia.anggaran_kg == pytest.approx(23309.89) and halia.bil_musim is None
    durian = lot(komoditi='Durian', luas=1, umur=5, bil_musim=2)
    assert durian.anggaran_kg == pytest.approx(1493.29)


def test_kg_per_pokok_is_annual_for_seasonal():
    r = lot(komoditi='Cili', luas=1, bil_musim=2)
    assert r.kg_per_pokok == pytest.approx(6070.28 * 2 / 3541)


def P(peratus, umur=None, tahun_tanam=None):
    return est.PecahanUmur(peratus=peratus, umur=umur, tahun_tanam=tahun_tanam)


def test_mixed_age_weighted_by_percentage():
    # Durian: Tahun 5 = 1493.29, Tahun 10 = 5973.16, Tahun 2 = 0 (belum berhasil)
    r = lot(komoditi='Durian', luas=2, bil_pokok=100,
            pecahan_umur=[P(60, umur=5), P(30, tahun_tanam=2017), P(10, umur=2)])
    assert not r.ralat
    jangka = 2 * (0.6 * 1493.29 + 0.3 * 5973.16 + 0.1 * 0)
    assert r.anggaran_kg == pytest.approx(jangka)
    assert r.hasil_per_ekar == pytest.approx(0.6 * 1493.29 + 0.3 * 5973.16)
    assert [p['umur'] for p in r.pecahan_umur] == [5, 10, 2]
    assert sum(p['anggaran_kg'] for p in r.pecahan_umur) == pytest.approx(jangka)
    assert sum(p['luas_ekar'] for p in r.pecahan_umur) == pytest.approx(2)
    assert [p['bil_pokok'] for p in r.pecahan_umur] == pytest.approx([60, 30, 10])


def test_mixed_age_total_must_be_exactly_100():
    over = lot(komoditi='Durian', luas=1, pecahan_umur=[P(70, 5), P(40, 10)])
    assert over.anggaran_kg == 0
    assert any('110%' in e and 'tidak boleh melebihi 100%' in e for e in over.ralat)
    under = lot(komoditi='Durian', luas=1, pecahan_umur=[P(50, 5), P(30, 10)])
    assert any('80%' in e and 'mesti tepat 100%' in e for e in under.ralat)


def test_mixed_age_decimal_percentages_sum_to_100():
    r = lot(komoditi='Durian', luas=1, pecahan_umur=[P(33.33, 5), P(33.33, 6), P(33.34, 7)])
    assert not r.ralat


@pytest.mark.parametrize('pc,msg', [
    ([P(100)], 'umur pokok atau tahun tanam diperlukan'),
    ([P(None, 5), P(100, 6)], 'peratus mesti lebih daripada 0%'),
    ([P(0, 5), P(100, 6)], 'peratus mesti lebih daripada 0%'),
    ([P(150, 5)], 'tidak boleh melebihi 100%'),
    ([P(50, 0), P(50, 5)], 'sekurang-kurangnya 1 tahun'),
    ([P(50, tahun_tanam=2030), P(50, 5)], 'Tahun tanam melebihi'),
])
def test_mixed_age_row_validation(pc, msg):
    r = lot(komoditi='Durian', luas=1, pecahan_umur=pc)
    assert any(msg in e for e in r.ralat), r.ralat


def test_mixed_age_ignored_for_non_age_crop():
    r = lot(komoditi='Bayam', luas=1, pecahan_umur=[P(100, 5)])
    assert not r.ralat and r.anggaran_kg == pytest.approx(6070.28)
    assert any('diabaikan' in a for a in r.amaran)


def test_summary_by_age_splits_mixed_lots():
    res = est.kira_rekod([
        est.Lot('Durian', 1, pecahan_umur=[P(50, 5), P(50, 10)]),
        est.Lot('Durian', 1, umur=5),
    ], TY)
    g = res['ringkasan']['mengikut_umur']
    assert g['Tahun 5']['luas_ekar'] == pytest.approx(1.5)
    assert g['Tahun 5']['anggaran_kg'] == pytest.approx(1.5 * 1493.29)
    assert g['Tahun 10']['anggaran_kg'] == pytest.approx(0.5 * 5973.16)


def test_monthly_divides_by_12_by_default():
    m = lot(komoditi='Mangga', luas=2, umur=6)           # Buah-Buahan Tidak Bermusim
    assert m.bulan_pengeluaran == 12
    assert m.anggaran_kg_bulan == pytest.approx(2 * 5584.66 / 12)
    b = lot(komoditi='Bayam', luas=1, bil_musim=3)       # Sayur Daun
    assert b.anggaran_kg_bulan == pytest.approx(3 * 6070.28 / 12)


def test_monthly_seasonal_fruit_divides_by_4():
    d = lot(komoditi='Durian', luas=1, umur=5)           # Buah-Buahan Bermusim
    assert d.bulan_pengeluaran == 4
    assert d.anggaran_kg_bulan == pytest.approx(1493.29 / 4)


def test_monthly_total_sums_each_lot():
    res = est.kira_rekod([est.Lot('Mangga', 1, umur=6), est.Lot('Durian', 1, umur=5),
                          est.Lot('Durian', 0, umur=5)], TY)
    s = res['ringkasan']
    assert s['jumlah_anggaran_kg_bulan'] == pytest.approx(5584.66 / 12 + 1493.29 / 4)


def test_record_summary():
    res = est.kira_rekod([
        est.Lot('Durian', 1, 'ekar', umur=5),
        est.Lot('Bayam', 1, 'ekar'),
        est.Lot('Durian', 0, 'ekar', umur=5),  # tidak sah
    ], TY)
    s = res['ringkasan']
    assert s['jumlah_anggaran_kg'] == pytest.approx(1493.29 + 6070.28)
    assert s['bil_lot_sah'] == 2 and s['bil_lot_ralat'] == 1
    assert s['purata_kg_per_hektar'] == pytest.approx(s['jumlah_anggaran_kg'] / (2 / 2.47105))
