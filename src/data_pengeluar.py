"""
Data processing module for Pengeluar (Producer) survey data.
Reads Excel sheets: Demo, Bekalan, Saluran Pasaran
"""
import openpyxl
from collections import Counter, defaultdict


def load_workbook(filepath):
    """Load the Pengeluar Excel workbook."""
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
    """Safely convert value to float."""
    if val is None:
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def safe_int(val, default=0):
    """Safely convert value to int."""
    if val is None:
        return default
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return default


def safe_str(val, default=''):
    """Safely convert value to string."""
    if val is None:
        return default
    return str(val).strip()


def process_demografi(demo_data):
    """Process demographics section (Bahagian A)."""
    total = len(demo_data)
    
    # Jantina
    jantina = Counter(safe_str(r.get('jantina_pemilik', '')).title() for r in demo_data)
    
    # Bangsa
    bangsa = Counter(safe_str(r.get('bangsa_', '')).title() for r in demo_data)
    
    # Umur
    umur_groups = {'20 tahun dan ke bawah': 0, '21 - 30 tahun': 0, '31 - 40 tahun': 0,
                   '41 - 50 tahun': 0, '51 - 60 tahun': 0, '61 tahun dan ke atas': 0}
    for r in demo_data:
        age = safe_int(r.get('umur_pemilik', 0))
        if age <= 20:
            umur_groups['20 tahun dan ke bawah'] += 1
        elif age <= 30:
            umur_groups['21 - 30 tahun'] += 1
        elif age <= 40:
            umur_groups['31 - 40 tahun'] += 1
        elif age <= 50:
            umur_groups['41 - 50 tahun'] += 1
        elif age <= 60:
            umur_groups['51 - 60 tahun'] += 1
        else:
            umur_groups['61 tahun dan ke atas'] += 1
    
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
    
    # Status penglibatan
    status_libat = Counter(safe_str(r.get('status_libat', '')).title() for r in demo_data)
    
    # Tempoh penglibatan
    tempoh_groups = {'5 Tahun dan ke bawah': 0, '6-10 Tahun': 0, '11-15 Tahun': 0,
                     '16-20 Tahun': 0, '21 Tahun dan ke atas': 0}
    for r in demo_data:
        tempoh_raw = safe_str(r.get('tempoh_libat', ''))
        if '5' in tempoh_raw and ('bawah' in tempoh_raw.lower() or 'ke bawah' in tempoh_raw.lower()):
            tempoh_groups['5 Tahun dan ke bawah'] += 1
        elif '6' in tempoh_raw or '6 -' in tempoh_raw or '6-10' in tempoh_raw.replace(' ', ''):
            tempoh_groups['6-10 Tahun'] += 1
        elif '11' in tempoh_raw or '11-15' in tempoh_raw.replace(' ', ''):
            tempoh_groups['11-15 Tahun'] += 1
        elif '16' in tempoh_raw or '16-20' in tempoh_raw.replace(' ', ''):
            tempoh_groups['16-20 Tahun'] += 1
        elif '21' in tempoh_raw or 'atas' in tempoh_raw.lower():
            tempoh_groups['21 Tahun dan ke atas'] += 1
        else:
            # Try numeric
            val = safe_int(tempoh_raw, -1)
            if val >= 0:
                if val <= 5:
                    tempoh_groups['5 Tahun dan ke bawah'] += 1
                elif val <= 10:
                    tempoh_groups['6-10 Tahun'] += 1
                elif val <= 15:
                    tempoh_groups['11-15 Tahun'] += 1
                elif val <= 20:
                    tempoh_groups['16-20 Tahun'] += 1
                else:
                    tempoh_groups['21 Tahun dan ke atas'] += 1
    
    # Bilangan pekerja
    total_tempatan = sum(safe_int(r.get('bil_tempatan', 0)) for r in demo_data)
    total_asing = sum(safe_int(r.get('bil_asing', 0)) for r in demo_data)
    
    # Warisan
    warisan = Counter(safe_str(r.get('warisan', '')).title() for r in demo_data)
    
    # Status daftar KPKM
    kpkm = Counter(safe_str(r.get('kppm_certified', '')).title() for r in demo_data)
    
    # Pensijilan
    pensijilan = Counter()
    # This might come from TABLE REF sheet - handle separately
    
    # Pemilikan ladang (from Bekalan sheet details column)
    
    return {
        'total_responden': total,
        'jantina': dict(jantina),
        'bangsa': dict(bangsa),
        'umur': umur_groups,
        'pendidikan': dict(pendidikan),
        'status_kahwin': dict(status_kahwin),
        'status_libat': dict(status_libat),
        'tempoh_libat': tempoh_groups,
        'pekerja_tempatan': total_tempatan,
        'pekerja_asing': total_asing,
        'warisan': dict(warisan),
        'kpkm': dict(kpkm),
    }


def process_bekalan(bekalan_data):
    """Process Bekalan (supply/production) data (Bahagian D)."""
    
    # Determine subsektor (Tanaman vs Ternakan) from 'Segmen' column
    tanaman_data = [r for r in bekalan_data if safe_str(r.get('Segmen', '')).lower() == 'tanaman']
    ternakan_data = [r for r in bekalan_data if safe_str(r.get('Segmen', '')).lower() == 'ternakan']
    
    months = ['jan', 'feb', 'mac', 'apr', 'mei', 'jun', 'jul', 'ogos', 'sep', 'okt', 'nov', 'dis']
    
    def calc_production(data_subset):
        """Calculate total production by category."""
        by_kategori = defaultdict(float)
        by_jenis = defaultdict(lambda: {'kuantiti': 0.0, 'bil_pengeluar': set(), 'keluasan_ladang': 0.0, 'keluasan_bertanam': 0.0})
        by_mukim = defaultdict(lambda: {'kuantiti': 0.0, 'bil_pengeluar': set(), 'keluasan': 0.0})
        monthly = defaultdict(lambda: defaultdict(float))
        
        for r in data_subset:
            kategori = safe_str(r.get('kategori_komoditi', '')).upper()
            jenis = safe_str(r.get('jenis_komoditi', '')).title()
            mukim = safe_str(r.get('mukim', '')).title()
            total_bek = safe_float(r.get('Total (Bekalan)', 0))
            pengeluar_id = safe_str(r.get('id', ''))
            keluasan_ladang = safe_float(r.get('keluasan_ladang/bil_reban', 0))
            keluasan_bertanam = safe_float(r.get('keluasan_bertanam/kapasiti', 0))
            
            by_kategori[kategori] += total_bek
            by_jenis[jenis]['kuantiti'] += total_bek
            by_jenis[jenis]['bil_pengeluar'].add(pengeluar_id)
            by_jenis[jenis]['keluasan_ladang'] += keluasan_ladang
            by_jenis[jenis]['keluasan_bertanam'] += keluasan_bertanam
            
            by_mukim[mukim]['kuantiti'] += total_bek
            by_mukim[mukim]['bil_pengeluar'].add(pengeluar_id)
            by_mukim[mukim]['keluasan'] += keluasan_bertanam
            
            for m in months:
                val = safe_float(r.get(m, 0))
                monthly[kategori][m] += val
        
        # Convert sets to counts
        for jenis_data in by_jenis.values():
            jenis_data['bil_pengeluar'] = len(jenis_data['bil_pengeluar'])
        for mukim_data in by_mukim.values():
            mukim_data['bil_pengeluar'] = len(mukim_data['bil_pengeluar'])
        
        return {
            'by_kategori': dict(by_kategori),
            'by_jenis': dict(by_jenis),
            'by_mukim': dict(by_mukim),
            'monthly': {k: dict(v) for k, v in monthly.items()},
            'total': sum(by_kategori.values())
        }
    
    tanaman_stats = calc_production(tanaman_data)
    ternakan_stats = calc_production(ternakan_data)
    
    total_pengeluaran = tanaman_stats['total'] + ternakan_stats['total']
    
    return {
        'total_pengeluaran': total_pengeluaran,
        'tanaman': tanaman_stats,
        'ternakan': ternakan_stats,
    }


def process_saluran_pasaran(saluran_data):
    """Process Saluran Pasaran (market channel) data."""
    
    tanaman_data = [r for r in saluran_data if safe_str(r.get('Segmen', '')).lower() == 'tanaman']
    ternakan_data = [r for r in saluran_data if safe_str(r.get('Segmen', '')).lower() == 'ternakan']
    
    def calc_saluran(data_subset):
        """Calculate saluran pasaran breakdown."""
        by_saluran = defaultdict(float)
        by_lokasi = defaultdict(float)
        by_kategori_saluran = defaultdict(lambda: defaultdict(float))
        by_kategori_lokasi = defaultdict(lambda: defaultdict(float))
        
        for r in data_subset:
            saluran = safe_str(r.get('saluran', '')).title()
            lokasi = safe_str(r.get('lokasi', '')).title()
            kategori = safe_str(r.get('kategori_komoditi', '')).upper()
            bekalan_dipasarkan = safe_float(r.get('Bekalan Dipasarkan', 0))
            bekalan_lokasi = safe_float(r.get('Bekalan Dipasarkan (lokasi)', 0))
            
            if bekalan_dipasarkan > 0:
                by_saluran[saluran] += bekalan_dipasarkan
                by_kategori_saluran[kategori][saluran] += bekalan_dipasarkan
            
            if bekalan_lokasi > 0:
                # Normalize lokasi
                lokasi_norm = normalize_lokasi(lokasi)
                by_lokasi[lokasi_norm] += bekalan_lokasi
                by_kategori_lokasi[kategori][lokasi_norm] += bekalan_lokasi
        
        return {
            'by_saluran': dict(by_saluran),
            'by_lokasi': dict(by_lokasi),
            'by_kategori_saluran': {k: dict(v) for k, v in by_kategori_saluran.items()},
            'by_kategori_lokasi': {k: dict(v) for k, v in by_kategori_lokasi.items()},
            'total': sum(by_saluran.values()) if by_saluran else sum(by_lokasi.values()),
        }
    
    return {
        'tanaman': calc_saluran(tanaman_data),
        'ternakan': calc_saluran(ternakan_data),
    }


def normalize_lokasi(lokasi):
    """Normalize lokasi pasaran to standard categories."""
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


def process_pengeluar(filepath):
    """Main function to process all Pengeluar data."""
    wb = load_workbook(filepath)
    
    # Determine sheet names
    sheet_names = wb.sheetnames
    
    # Find Demo sheet
    demo_sheet = None
    bekalan_sheet = None
    saluran_sheet = None
    
    for name in sheet_names:
        name_lower = name.lower()
        if 'demo' == name_lower or name_lower.startswith('demo'):
            if 'pv' not in name_lower:
                demo_sheet = name
        elif 'bekalan' in name_lower:
            if 'pv' not in name_lower:
                bekalan_sheet = name
        elif 'saluran' in name_lower:
            if 'pv' not in name_lower:
                saluran_sheet = name
    
    # Read data
    demo_data = read_sheet_as_dicts(wb, demo_sheet) if demo_sheet else []
    bekalan_data = read_sheet_as_dicts(wb, bekalan_sheet) if bekalan_sheet else []
    saluran_data = read_sheet_as_dicts(wb, saluran_sheet) if saluran_sheet else []
    
    # Extract daerah and negeri info
    daerah = ''
    negeri = ''
    if demo_data:
        daerah = safe_str(demo_data[0].get('daerah', ''))
        negeri = safe_str(demo_data[0].get('negeri', ''))
    
    # Process all sections
    demografi = process_demografi(demo_data)
    bekalan = process_bekalan(bekalan_data)
    saluran = process_saluran_pasaran(saluran_data)
    
    wb.close()
    
    return {
        'jenis': 'pengeluar',
        'daerah': daerah,
        'negeri': negeri,
        'tahun': '2026',
        'demografi': demografi,
        'bekalan': bekalan,
        'saluran_pasaran': saluran,
    }
