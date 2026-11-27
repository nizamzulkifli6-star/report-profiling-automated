"""
Data processing module for Pemasar (Marketer) survey data.
Reads Excel sheets: Demo, Keperluan Bekalan, Sumber Bekalan, Saluran Pasaran
"""
import openpyxl
from collections import Counter, defaultdict


def load_workbook(filepath):
    """Load the Pemasar Excel workbook."""
    return openpyxl.load_workbook(filepath, read_only=True, data_only=True)


def read_sheet_as_dicts(wb, sheet_name):
    """Read a sheet and return list of dicts with header as keys."""
    ws = wb[sheet_name]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(h).strip() if h else f'col_{i}' for i, h in enumerate(rows[0])]
    data = []
    for row in rows[1:]:
        if row and any(cell is not None for cell in row):
            record = {}
            for i, val in enumerate(row):
                if i < len(headers):
                    record[headers[i]] = val
            data.append(record)
    return data


def safe_float(val, default=0.0):
    if val is None:
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def safe_int(val, default=0):
    if val is None:
        return default
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return default


def safe_str(val, default=''):
    if val is None:
        return default
    return str(val).strip()


def classify_jenis_pemasar(jenis_raw):
    """Classify pemasar into standard categories."""
    jenis = jenis_raw.lower()
    if 'peruncit' in jenis and 'pasaraya' in jenis:
        return 'Peruncit - Pasaraya'
    elif 'peruncit' in jenis and ('pasar awam' in jenis or 'ptk' in jenis):
        return 'Peruncit - Pasar Awam/PTK'
    elif 'peruncit' in jenis or 'outlet' in jenis or 'penjaja' in jenis or 'kedai' in jenis or 'gerai' in jenis:
        return 'Peruncit - Outlet Peruncitan'
    elif 'pemborong' in jenis:
        return 'Pemborong'
    elif 'pengendali' in jenis or 'ppl' in jenis:
        return 'Pengendali PPL'
    elif 'pengumpul' in jenis or 'peraih' in jenis:
        return 'Pengumpul/Peraih'
    elif 'pengangkut' in jenis:
        return 'Pengangkut'
    elif 'pengeksport' in jenis or 'eksport' in jenis:
        return 'Pengeksport'
    elif 'pengimport' in jenis or 'import' in jenis:
        return 'Pengimport'
    else:
        return 'Peruncit - Outlet Peruncitan'


def process_demografi(demo_data):
    """Process demographics section (Bahagian A)."""
    total = len(demo_data)
    
    # Kategori responden (Pemilik/Pekerja)
    kategori_resp = Counter(safe_str(r.get('kategori_responden', '')).title() for r in demo_data)
    
    # Jantina
    jantina = Counter(safe_str(r.get('jantina_pemilik', '')).title() for r in demo_data)
    
    # Bangsa
    bangsa = Counter(safe_str(r.get('bangsa', '')).title() for r in demo_data)
    
    # Umur
    umur_groups = {'20 Tahun dan ke bawah': 0, '21 - 30 Tahun': 0, '31 - 40 Tahun': 0,
                   '41 - 50 Tahun': 0, '51 - 60 Tahun': 0, '61 Tahun dan ke atas': 0}
    for r in demo_data:
        age = safe_int(r.get('umur_pemilik', 0))
        if age <= 20:
            umur_groups['20 Tahun dan ke bawah'] += 1
        elif age <= 30:
            umur_groups['21 - 30 Tahun'] += 1
        elif age <= 40:
            umur_groups['31 - 40 Tahun'] += 1
        elif age <= 50:
            umur_groups['41 - 50 Tahun'] += 1
        elif age <= 60:
            umur_groups['51 - 60 Tahun'] += 1
        else:
            umur_groups['61 Tahun dan ke atas'] += 1
    
    # Tahap Pendidikan
    pendidikan_map = {
        'sekolah rendah': 'Sekolah Rendah',
        'sekolah menengah': 'Sekolah Menengah',
        'diploma': 'Diploma',
        'sarjana muda': 'Ijazah/Sarjana/PHD',
        'sarjana': 'Ijazah/Sarjana/PHD',
        'phd': 'Ijazah/Sarjana/PHD',
        'ijazah': 'Ijazah/Sarjana/PHD',
    }
    pendidikan = Counter()
    for r in demo_data:
        taraf_raw = safe_str(r.get('taraf', '')).lower().replace('\r\n', '').replace('\n', '').strip()
        matched = False
        for key, label in pendidikan_map.items():
            if key in taraf_raw:
                pendidikan[label] += 1
                matched = True
                break
        if not matched:
            if taraf_raw:
                pendidikan['Lain-lain'] += 1
            else:
                pendidikan['Tiada Pendidikan Formal'] += 1
    
    # Status Perkahwinan
    status_kahwin = Counter(safe_str(r.get('status_khawin', '')).title() for r in demo_data)
    
    # Jenis Pemasar
    jenis_pemasar = Counter()
    for r in demo_data:
        jp = safe_str(r.get('jenis_pemasar', ''))
        classified = classify_jenis_pemasar(jp)
        jenis_pemasar[classified] += 1
    
    # Jenis Premis
    jenis_premis = Counter(safe_str(r.get('jenis_premis', '')).title() for r in demo_data)
    
    # Jenis Pemilikan
    jenis_pemilikan = Counter(safe_str(r.get('jenis_pemilikan', '')).title() for r in demo_data)
    
    # Status penglibatan (Sepenuh Masa / Separuh Masa)
    status_perniagaan = Counter(safe_str(r.get('status_perniagaan', '')).title() for r in demo_data)
    
    # Tempoh penglibatan
    tempoh_groups = {'5 Tahun dan ke bawah': 0, '6-10 Tahun': 0, '11-15 Tahun': 0,
                     '16-20 Tahun': 0, '21 Tahun dan ke atas': 0}
    for r in demo_data:
        tempoh = safe_int(r.get('tempoh_terlibat_perniagaan', 0))
        if tempoh <= 5:
            tempoh_groups['5 Tahun dan ke bawah'] += 1
        elif tempoh <= 10:
            tempoh_groups['6-10 Tahun'] += 1
        elif tempoh <= 15:
            tempoh_groups['11-15 Tahun'] += 1
        elif tempoh <= 20:
            tempoh_groups['16-20 Tahun'] += 1
        else:
            tempoh_groups['21 Tahun dan ke atas'] += 1
    
    # Warisan
    warisan = Counter(safe_str(r.get('mewarisi_perniagaan', '')).upper() for r in demo_data)
    
    # Jenis transaksi
    transaksi_belian = Counter(safe_str(r.get('jenis_transaksi_belian', '')).title() for r in demo_data)
    transaksi_jualan = Counter(safe_str(r.get('jenis_transaksi_jualan', '')).title() for r in demo_data)
    
    # Purata jualan
    jualan_values = [safe_float(r.get('anggaran_purata_jualan_perbulan', 0)) for r in demo_data]
    jualan_values = [v for v in jualan_values if v > 0]
    purata_jualan = sum(jualan_values) / len(jualan_values) if jualan_values else 0
    min_jualan = min(jualan_values) if jualan_values else 0
    max_jualan = max(jualan_values) if jualan_values else 0
    
    # Bilangan pekerja
    total_tempatan = sum(safe_int(r.get('bilangan_pekerja_tempatan', 0)) for r in demo_data)
    total_asing = sum(safe_int(r.get('bilangan_pekerja_wargaasing', 0)) for r in demo_data)
    
    # Kekerapan beroperasi
    kekerapan = Counter()
    for r in demo_data:
        kek_raw = safe_str(r.get('kekerapan_beroperasi', ''))
        days = kek_raw.split(',')
        num_days = len([d for d in days if d.strip()])
        if num_days == 7:
            kekerapan['Setiap Hari'] += 1
        elif num_days == 6:
            kekerapan['6 Hari Seminggu'] += 1
        else:
            kekerapan['Kurang Dari 5 Hari Seminggu'] += 1
    
    return {
        'total_responden': total,
        'kategori_responden': dict(kategori_resp),
        'jantina': dict(jantina),
        'bangsa': dict(bangsa),
        'umur': umur_groups,
        'pendidikan': dict(pendidikan),
        'status_kahwin': dict(status_kahwin),
        'jenis_pemasar': dict(jenis_pemasar),
        'jenis_premis': dict(jenis_premis),
        'jenis_pemilikan': dict(jenis_pemilikan),
        'status_perniagaan': dict(status_perniagaan),
        'tempoh_libat': tempoh_groups,
        'warisan': dict(warisan),
        'transaksi_belian': dict(transaksi_belian),
        'transaksi_jualan': dict(transaksi_jualan),
        'purata_jualan': purata_jualan,
        'min_jualan': min_jualan,
        'max_jualan': max_jualan,
        'pekerja_tempatan': total_tempatan,
        'pekerja_asing': total_asing,
        'kekerapan': dict(kekerapan),
    }


def process_keperluan_bekalan(keperluan_data, demo_data):
    """Process Keperluan Bekalan for each jenis pemasar."""
    # Map id to jenis_pemasar from demo
    id_to_jenis = {}
    for r in demo_data:
        rid = safe_str(r.get('id', ''))
        jp = safe_str(r.get('jenis_pemasar', ''))
        if rid:
            id_to_jenis[rid] = classify_jenis_pemasar(jp)
    
    months = ['jan', 'feb', 'mac', 'apr', 'mei', 'jun', 'jul', 'ogs', 'sep', 'okt', 'nov', 'dis']
    
    # Group by jenis pemasar
    by_jenis_pemasar = defaultdict(list)
    for r in keperluan_data:
        rid = safe_str(r.get('id', ''))
        jenis = id_to_jenis.get(rid, 'Peruncit - Outlet Peruncitan')
        by_jenis_pemasar[jenis].append(r)
    
    results = {}
    for jenis, records in by_jenis_pemasar.items():
        by_kategori = defaultdict(float)
        by_jenis_komoditi = defaultdict(float)
        monthly = defaultdict(lambda: defaultdict(float))
        
        for r in records:
            kategori = safe_str(r.get('nama_komoditi', '')).upper()
            jenis_k = safe_str(r.get('nama_jenis', '')).title()
            total_bek = safe_float(r.get('Total Bekalan', 0))
            
            by_kategori[kategori] += total_bek
            by_jenis_komoditi[jenis_k] += total_bek
            
            for m in months:
                val = safe_float(r.get(m, 0))
                monthly[kategori][m] += val
        
        results[jenis] = {
            'total_bekalan': sum(by_kategori.values()),
            'by_kategori': dict(by_kategori),
            'by_jenis': dict(by_jenis_komoditi),
            'monthly': {k: dict(v) for k, v in monthly.items()},
            'bil_responden': len(set(safe_str(r.get('id', '')) for r in records)),
        }
    
    return results


def process_sumber_bekalan(sumber_data, demo_data):
    """Process Sumber Bekalan for each jenis pemasar."""
    id_to_jenis = {}
    for r in demo_data:
        rid = safe_str(r.get('id', ''))
        jp = safe_str(r.get('jenis_pemasar', ''))
        if rid:
            id_to_jenis[rid] = classify_jenis_pemasar(jp)
    
    by_jenis_pemasar = defaultdict(list)
    for r in sumber_data:
        rid = safe_str(r.get('id', ''))
        jenis = id_to_jenis.get(rid, 'Peruncit - Outlet Peruncitan')
        by_jenis_pemasar[jenis].append(r)
    
    results = {}
    for jenis, records in by_jenis_pemasar.items():
        by_sumber = defaultdict(float)
        by_kategori_sumber = defaultdict(lambda: defaultdict(float))
        by_lokasi = defaultdict(float)
        by_kategori_lokasi = defaultdict(lambda: defaultdict(float))
        
        for r in records:
            sumber = safe_str(r.get('sumber', '')).title()
            kategori = safe_str(r.get('nama_komoditi', '')).upper()
            lokasi = safe_str(r.get('lokasi', '')).title()
            total_sumber = safe_float(r.get('Bekalan sumber(total)', 0))
            total_lokasi = safe_float(r.get('Bekalan sumber lokasi (total)', 0))
            
            if total_sumber > 0:
                by_sumber[sumber] += total_sumber
                by_kategori_sumber[kategori][sumber] += total_sumber
            
            if total_lokasi > 0:
                lokasi_norm = normalize_lokasi(lokasi)
                by_lokasi[lokasi_norm] += total_lokasi
                by_kategori_lokasi[kategori][lokasi_norm] += total_lokasi
        
        results[jenis] = {
            'by_sumber': dict(by_sumber),
            'by_kategori_sumber': {k: dict(v) for k, v in by_kategori_sumber.items()},
            'by_lokasi': dict(by_lokasi),
            'by_kategori_lokasi': {k: dict(v) for k, v in by_kategori_lokasi.items()},
            'total': sum(by_sumber.values()),
        }
    
    return results


def process_saluran_pasaran(saluran_data, demo_data):
    """Process Saluran Pasaran for each jenis pemasar."""
    id_to_jenis = {}
    for r in demo_data:
        rid = safe_str(r.get('id', ''))
        jp = safe_str(r.get('jenis_pemasar', ''))
        if rid:
            id_to_jenis[rid] = classify_jenis_pemasar(jp)
    
    by_jenis_pemasar = defaultdict(list)
    for r in saluran_data:
        rid = safe_str(r.get('id', ''))
        jenis = id_to_jenis.get(rid, 'Peruncit - Outlet Peruncitan')
        by_jenis_pemasar[jenis].append(r)
    
    results = {}
    for jenis, records in by_jenis_pemasar.items():
        by_saluran = defaultdict(float)
        by_kategori_saluran = defaultdict(lambda: defaultdict(float))
        by_lokasi = defaultdict(float)
        by_kategori_lokasi = defaultdict(lambda: defaultdict(float))
        
        for r in records:
            saluran = safe_str(r.get('saluran', '')).title()
            kategori = safe_str(r.get('nama_komoditi', '')).upper()
            lokasi = safe_str(r.get('Lokasi', '')).title()
            total_dipasarkan = safe_float(r.get('Bekalan dipasarkan(total)', 0))
            total_disalurkan = safe_float(r.get('Bekalan disalurkan(total)', 0))
            
            if total_dipasarkan > 0:
                by_saluran[saluran] += total_dipasarkan
                by_kategori_saluran[kategori][saluran] += total_dipasarkan
            
            if total_disalurkan > 0:
                lokasi_norm = normalize_lokasi(lokasi)
                by_lokasi[lokasi_norm] += total_disalurkan
                by_kategori_lokasi[kategori][lokasi_norm] += total_disalurkan
        
        results[jenis] = {
            'by_saluran': dict(by_saluran),
            'by_kategori_saluran': {k: dict(v) for k, v in by_kategori_saluran.items()},
            'by_lokasi': dict(by_lokasi),
            'by_kategori_lokasi': {k: dict(v) for k, v in by_kategori_lokasi.items()},
            'total': sum(by_saluran.values()),
        }
    
    return results


def normalize_lokasi(lokasi):
    """Normalize lokasi to standard categories."""
    lokasi_lower = lokasi.lower()
    if 'dalam daerah' in lokasi_lower:
        return 'Dalam Negeri'
    elif 'luar daerah' in lokasi_lower:
        return 'Luar Negeri'
    elif 'luar negeri' in lokasi_lower:
        return 'Luar Negeri'
    elif 'luar negara' in lokasi_lower:
        return 'Luar Negara'
    else:
        return 'Dalam Negeri'


def process_pemasar(filepath):
    """Main function to process all Pemasar data."""
    wb = load_workbook(filepath)
    sheet_names = wb.sheetnames
    
    # Find sheets
    demo_sheet = None
    keperluan_sheet = None
    sumber_sheet = None
    saluran_sheet = None
    
    for name in sheet_names:
        name_lower = name.lower()
        if 'demo' in name_lower and 'pv' not in name_lower:
            demo_sheet = name
        elif 'keperluan' in name_lower and 'pv' not in name_lower:
            keperluan_sheet = name
        elif 'sumber' in name_lower and 'pv' not in name_lower:
            sumber_sheet = name
        elif 'saluran' in name_lower and 'pv' not in name_lower:
            saluran_sheet = name
    
    # Read data
    demo_data = read_sheet_as_dicts(wb, demo_sheet) if demo_sheet else []
    keperluan_data = read_sheet_as_dicts(wb, keperluan_sheet) if keperluan_sheet else []
    sumber_data = read_sheet_as_dicts(wb, sumber_sheet) if sumber_sheet else []
    saluran_data = read_sheet_as_dicts(wb, saluran_sheet) if saluran_sheet else []
    
    # Extract daerah and negeri
    daerah = ''
    negeri = ''
    if demo_data:
        daerah = safe_str(demo_data[0].get('daerah', ''))
        negeri = safe_str(demo_data[0].get('negeri', ''))
    
    # Process sections
    demografi = process_demografi(demo_data)
    keperluan = process_keperluan_bekalan(keperluan_data, demo_data)
    sumber = process_sumber_bekalan(sumber_data, demo_data)
    saluran = process_saluran_pasaran(saluran_data, demo_data)
    
    wb.close()
    
    return {
        'jenis': 'pemasar',
        'daerah': daerah,
        'negeri': negeri,
        'tahun': '2026',
        'demografi': demografi,
        'keperluan_bekalan': keperluan,
        'sumber_bekalan': sumber,
        'saluran_pasaran': saluran,
    }
