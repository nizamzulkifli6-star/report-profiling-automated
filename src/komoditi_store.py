"""Jadual rujukan komoditi yang boleh diselenggara melalui modul Tetapan.

Pada kali pertama, jadual diisi daripada Excel rujukan
(data/pakej_teknologi_tanaman_ekar.xlsx). Selepas itu SQLite menjadi sumber
rujukan tunggal: perubahan dalam Tetapan terus digunakan oleh pengiraan.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime

from . import estimator as est

SCHEMA = """
CREATE TABLE IF NOT EXISTS komoditi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kategori TEXT NOT NULL,
    kumpulan TEXT NOT NULL,
    jenis TEXT NOT NULL,
    kepadatan REAL,
    asas TEXT NOT NULL CHECK (asas IN ('umur', 'musim', 'tahunan')),
    hasil_tetap REAL,
    hasil_tahun TEXT,
    catatan TEXT,
    dikemaskini TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_komoditi_jenis ON komoditi (lower(jenis));
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
"""

MEDAN_TEKS = {'kategori': 'Kategori komoditi', 'kumpulan': 'Kumpulan komoditi',
              'jenis': 'Jenis komoditi'}
MAX_TEKS = 150


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def _now():
    return datetime.now().isoformat(timespec='seconds')


def init_db(conn, excel_path: str = est.DEFAULT_REF) -> None:
    """Cipta jadual dan isi daripada Excel sekali sahaja."""
    conn.executescript(SCHEMA)
    if conn.execute("SELECT 1 FROM meta WHERE k='diisi_dari_excel'").fetchone():
        return
    with conn:
        for row in est.baca_excel_mentah(excel_path):
            k = est.bina_komoditi(row['jenis'], row['kategori'], row['kumpulan'],
                                  row['kepadatan'], row['hasil_tetap'], row['nilai_tahun'],
                                  row['catatan'])
            if k is None:
                continue
            tahun = [est._num(v) for v in row['nilai_tahun']]
            conn.execute(
                """INSERT OR IGNORE INTO komoditi (kategori, kumpulan, jenis, kepadatan, asas,
                       hasil_tetap, hasil_tahun, catatan, dikemaskini)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (k.kategori, k.kumpulan, k.nama, k.kepadatan, k.asas,
                 None if k.mengikut_umur else k.hasil_tahunan,
                 json.dumps(tahun) if k.mengikut_umur else None,
                 k.catatan, _now()))
        conn.execute("INSERT INTO meta (k, v) VALUES ('diisi_dari_excel', ?)", (_now(),))


def _row_to_dict(r) -> dict:
    d = dict(r)
    d['hasil_tahun'] = json.loads(d['hasil_tahun']) if d['hasil_tahun'] else [None] * est.MAX_YEAR
    d['hasil_tahun'] = (d['hasil_tahun'] + [None] * est.MAX_YEAR)[:est.MAX_YEAR]
    return d


def senarai(conn) -> list[dict]:
    return [_row_to_dict(r) for r in conn.execute(
        'SELECT * FROM komoditi ORDER BY kategori, kumpulan, jenis')]


def dapatkan(conn, kid: int) -> dict | None:
    r = conn.execute('SELECT * FROM komoditi WHERE id=?', (kid,)).fetchone()
    return _row_to_dict(r) if r else None


def rujukan(conn) -> dict[str, est.Komoditi]:
    """Jadual rujukan untuk enjin pengiraan."""
    out = {}
    for d in senarai(conn):
        k = est.bina_komoditi(d['jenis'], d['kategori'], d['kumpulan'], d['kepadatan'],
                              d['hasil_tetap'], d['hasil_tahun'], d['catatan'],
                              asas=d['asas'], id=d['id'])
        if k is not None:
            out[k.nama.lower()] = k
    return out


def _nombor(v, label, ralat, wajib=False):
    s = str(v if v is not None else '').strip().replace(',', '')
    if s in ('', '-'):
        if wajib:
            ralat.append(f"{label} wajib diisi.")
        return None
    try:
        n = float(s)
    except ValueError:
        ralat.append(f"{label} mesti nombor.")
        return None
    if n < 0:
        ralat.append(f"{label} tidak boleh negatif.")
        return None
    return n


def sahkan(form) -> tuple[dict, list[str]]:
    """Sahkan input borang Tetapan. Pulangkan (data, ralat)."""
    ralat: list[str] = []
    d = {}
    for f, label in MEDAN_TEKS.items():
        d[f] = str(form.get(f) or '').strip()[:MAX_TEKS]
        if not d[f]:
            ralat.append(f"{label} wajib diisi.")
    d['catatan'] = str(form.get('catatan') or '').strip()[:500]
    d['asas'] = form.get('asas')
    if d['asas'] not in est.ASAS_LABEL:
        ralat.append("Asas pengiraan tidak sah.")
    d['kepadatan'] = _nombor(form.get('kepadatan'), 'Kepadatan pokok', ralat)
    if d['kepadatan'] == 0:
        ralat.append("Kepadatan pokok mesti lebih daripada 0 atau dibiarkan kosong.")

    d['hasil_tetap'] = None
    d['hasil_tahun'] = None
    if d['asas'] == est.ASAS_UMUR:
        tahun = [_nombor(form.get(f'tahun_{i}'), f'Hasil Tahun {i}', ralat)
                 for i in range(1, est.MAX_YEAR + 1)]
        if all(v is None for v in tahun):
            ralat.append("Isi sekurang-kurangnya satu nilai hasil mengikut tahun.")
        d['hasil_tahun'] = tahun
    elif d['asas'] in (est.ASAS_MUSIM, est.ASAS_TAHUNAN):
        d['hasil_tetap'] = _nombor(form.get('hasil_tetap'), 'Anggaran hasil', ralat, wajib=True)
    return d, ralat


def _wujud(conn, jenis, kecuali_id=None) -> bool:
    r = conn.execute('SELECT id FROM komoditi WHERE lower(jenis)=lower(?)', (jenis,)).fetchone()
    return r is not None and r['id'] != kecuali_id


def simpan(conn, d: dict, kid: int | None = None) -> tuple[int | None, list[str]]:
    if _wujud(conn, d['jenis'], kid):
        return None, [f"Jenis komoditi '{d['jenis']}' sudah wujud."]
    vals = (d['kategori'], d['kumpulan'], d['jenis'], d['kepadatan'], d['asas'],
            d['hasil_tetap'], json.dumps(d['hasil_tahun']) if d['hasil_tahun'] else None,
            d['catatan'], _now())
    with conn:
        if kid is None:
            cur = conn.execute(
                """INSERT INTO komoditi (kategori, kumpulan, jenis, kepadatan, asas, hasil_tetap,
                       hasil_tahun, catatan, dikemaskini) VALUES (?,?,?,?,?,?,?,?,?)""", vals)
            return cur.lastrowid, []
        cur = conn.execute(
            """UPDATE komoditi SET kategori=?, kumpulan=?, jenis=?, kepadatan=?, asas=?,
                   hasil_tetap=?, hasil_tahun=?, catatan=?, dikemaskini=? WHERE id=?""",
            (*vals, kid))
        if cur.rowcount == 0:
            return None, ["Komoditi tidak dijumpai."]
    return kid, []


def padam(conn, kid: int) -> bool:
    with conn:
        return conn.execute('DELETE FROM komoditi WHERE id=?', (kid,)).rowcount > 0


def nilai_unik(conn, col: str) -> list[str]:
    if col not in ('kategori', 'kumpulan'):
        raise ValueError(col)
    return [r[0] for r in conn.execute(f'SELECT DISTINCT {col} FROM komoditi ORDER BY {col}')]
