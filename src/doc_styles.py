"""
FAMA Corporate Design System - Document Styling Module
======================================================
Exact replica of FAMA official report template styling.

Color Palette:
- Primary (Dark Green):  #1E4D2B
- Secondary (Slate/Navy): #2C3E50
- Accent Gold:           #D9822B
- Accent Red:            #C0392B
- Table Header Fill:     #1E4D2B (white text)
- Zebra Stripe:          #F2F4F4
- Border Gray:           #BDC3C7
"""
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

# ============================================================
# FAMA CORPORATE COLOR PALETTE
# ============================================================
COLORS = {
    'primary': '#1E4D2B',
    'secondary': '#2C3E50',
    'accent_gold': '#D9822B',
    'accent_red': '#C0392B',
    'table_header': '#1E4D2B',
    'zebra_stripe': '#F2F4F4',
    'border_gray': '#BDC3C7',
    'white': '#FFFFFF',
    'black': '#1A1A1A',
    'light_green': '#E8F5E9',
}

# RGBColor versions
RGB_PRIMARY = RGBColor(0x1E, 0x4D, 0x2B)
RGB_SECONDARY = RGBColor(0x2C, 0x3E, 0x50)
RGB_ACCENT_GOLD = RGBColor(0xD9, 0x82, 0x2B)
RGB_ACCENT_RED = RGBColor(0xC0, 0x39, 0x2B)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_BLACK = RGBColor(0x1A, 0x1A, 0x1A)

# Chart color palette (FAMA corporate)
CHART_COLORS = ['#1E4D2B', '#2C3E50', '#D9822B', '#C0392B', '#27AE60',
                '#2980B9', '#8E44AD', '#E74C3C', '#16A085', '#F39C12']

# Font settings
FONT_MAIN = 'Arial'
FONT_SIZE_H1 = Pt(16)
FONT_SIZE_H2 = Pt(13)
FONT_SIZE_H3 = Pt(11)
FONT_SIZE_BODY = Pt(11)
FONT_SIZE_TABLE = Pt(9)
FONT_SIZE_TABLE_HEADER = Pt(9)
FONT_SIZE_FOOTER = Pt(8)
FONT_SIZE_CAPTION = Pt(9)

LINE_SPACING = 1.15
SPACE_AFTER_BODY = Pt(6)


# ============================================================
# HELPER FUNCTIONS - CELL STYLING
# ============================================================

def set_cell_background(cell, fill_hex):
    """Set background color of a table cell.
    
    Args:
        cell: docx table cell object
        fill_hex: hex color string without '#' (e.g. '1E4D2B')
    """
    shading_elm = parse_xml(
        f'<w:shd {nsdecls("w")} w:fill="{fill_hex}" w:val="clear"/>'
    )
    cell._tc.get_or_add_tcPr().append(shading_elm)


def set_cell_margins(cell, top=None, bottom=None, left=None, right=None):
    """Set cell margins/padding in twips (1pt = 20 twips).
    
    Args:
        cell: docx table cell
        top/bottom/left/right: values in Pt
    """
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}/>')
    
    if top is not None:
        tcMar.append(parse_xml(
            f'<w:top {nsdecls("w")} w:w="{int(top.pt * 20)}" w:type="dxa"/>'
        ))
    if bottom is not None:
        tcMar.append(parse_xml(
            f'<w:bottom {nsdecls("w")} w:w="{int(bottom.pt * 20)}" w:type="dxa"/>'
        ))
    if left is not None:
        tcMar.append(parse_xml(
            f'<w:left {nsdecls("w")} w:w="{int(left.pt * 20)}" w:type="dxa"/>'
        ))
    if right is not None:
        tcMar.append(parse_xml(
            f'<w:right {nsdecls("w")} w:w="{int(right.pt * 20)}" w:type="dxa"/>'
        ))
    
    tcPr.append(tcMar)


def set_cell_border(cell, top=None, bottom=None, left=None, right=None,
                    color='BDC3C7', size='4', style='single'):
    """Set borders on a table cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}/>')
    
    sides = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
    for side, enabled in sides.items():
        if enabled:
            border_elm = parse_xml(
                f'<w:{side} {nsdecls("w")} w:val="{style}" w:sz="{size}" '
                f'w:space="0" w:color="{color}"/>'
            )
            tcBorders.append(border_elm)
    
    tcPr.append(tcBorders)


def set_table_borders(table, color='BDC3C7', size='4'):
    """Set borders on entire table."""
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else parse_xml(f'<w:tblPr {nsdecls("w")}/>')
    
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{size}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="{size}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="{size}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="{size}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="{size}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="{size}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


# ============================================================
# DOCUMENT CREATION & STRUCTURE
# ============================================================

def create_document():
    """Create a new Word document with FAMA corporate styling."""
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = FONT_MAIN
    font.size = FONT_SIZE_BODY
    
    # Set paragraph formatting
    pf = style.paragraph_format
    pf.line_spacing = LINE_SPACING
    pf.space_after = SPACE_AFTER_BODY
    
    # Set margins (standard A4 margins)
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(2.54)
        section.right_margin = Cm(2.54)
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
    
    return doc


def add_custom_heading(doc, text, level=1):
    """Add a heading with FAMA corporate styling.
    
    Level 1: 16pt, Bold, #1E4D2B, ALL CAPS
    Level 2: 13pt, Bold, #2C3E50
    Level 3: 11pt, Bold, #2C3E50
    """
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    
    if level == 1:
        run = p.add_run(text.upper())
        run.font.size = FONT_SIZE_H1
        run.font.bold = True
        run.font.color.rgb = RGB_PRIMARY
        run.font.name = FONT_MAIN
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(12)
    elif level == 2:
        run = p.add_run(text)
        run.font.size = FONT_SIZE_H2
        run.font.bold = True
        run.font.color.rgb = RGB_SECONDARY
        run.font.name = FONT_MAIN
    else:
        run = p.add_run(text)
        run.font.size = FONT_SIZE_H3
        run.font.bold = True
        run.font.color.rgb = RGB_SECONDARY
        run.font.name = FONT_MAIN
    
    return p


def add_body_text(doc, text, bold=False, italic=False):
    """Add body text with proper FAMA formatting."""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = LINE_SPACING
    p.paragraph_format.space_after = SPACE_AFTER_BODY
    run = p.add_run(text)
    run.font.size = FONT_SIZE_BODY
    run.font.name = FONT_MAIN
    run.font.bold = bold
    run.font.italic = italic
    return p


def add_numbered_heading(doc, number, title):
    """Add a numbered subsection heading (e.g., '1. Bilangan Pengeluar')."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(f'{number}. {title}')
    run.font.size = FONT_SIZE_H2
    run.font.bold = True
    run.font.color.rgb = RGB_SECONDARY
    run.font.name = FONT_MAIN
    return p


# ============================================================
# TABLE CREATION (FAMA TEMPLATE STYLE)
# ============================================================

def add_styled_table(doc, headers, rows, caption=None, col_widths=None,
                     number_cols=None):
    """Add a professionally styled table matching FAMA template.
    
    Args:
        doc: Document object
        headers: list of header strings
        rows: list of lists (row data)
        caption: optional table caption/title
        col_widths: optional list of column widths in Cm
        number_cols: indices of columns that should be right-aligned (numbers)
    """
    if number_cols is None:
        number_cols = []
    
    # Add caption
    if caption:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(caption)
        run.font.size = FONT_SIZE_CAPTION
        run.font.bold = True
        run.font.italic = True
        run.font.name = FONT_MAIN
    
    # Create table
    num_rows = 1 + len(rows)
    num_cols = len(headers)
    table = doc.add_table(rows=num_rows, cols=num_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    # Set table borders
    set_table_borders(table, color='BDC3C7', size='4')
    
    # Style header row
    for col_idx, header_text in enumerate(headers):
        cell = table.rows[0].cells[col_idx]
        cell.text = ''
        
        # Set background color
        set_cell_background(cell, '1E4D2B')
        
        # Set margins/padding
        set_cell_margins(cell, top=Pt(6), bottom=Pt(6), left=Pt(8), right=Pt(8))
        
        # Add text
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(str(header_text))
        run.font.size = FONT_SIZE_TABLE_HEADER
        run.font.bold = True
        run.font.color.rgb = RGB_WHITE
        run.font.name = FONT_MAIN
        
        # Vertical alignment
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    
    # Style data rows
    for row_idx, row_data in enumerate(rows):
        for col_idx, value in enumerate(row_data):
            cell = table.rows[row_idx + 1].cells[col_idx]
            cell.text = ''
            
            # Zebra striping
            if row_idx % 2 == 1:
                set_cell_background(cell, 'F2F4F4')
            
            # Set margins
            set_cell_margins(cell, top=Pt(4), bottom=Pt(4), left=Pt(8), right=Pt(8))
            
            # Add text with alignment
            p = cell.paragraphs[0]
            if col_idx in number_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            elif col_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            run = p.add_run(str(value) if value is not None else '-')
            run.font.size = FONT_SIZE_TABLE
            run.font.name = FONT_MAIN
            
            # Bold the last row (totals)
            if row_idx == len(rows) - 1 and any(
                'jumlah' in str(row_data[0]).lower() if row_data else False
                for _ in [0]
            ):
                run.font.bold = True
            
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    
    # Set column widths if provided
    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                if idx < len(row.cells):
                    row.cells[idx].width = Cm(width)
    
    # Add spacing after table
    doc.add_paragraph()
    
    return table


# ============================================================
# COVER PAGE (FAMA TEMPLATE REPLICA)
# ============================================================

def add_cover_page(doc, jenis, daerah, negeri, tahun):
    """Add cover page matching FAMA official template design."""
    
    # Top green accent bar (simulated with a table)
    _add_accent_bar(doc)
    
    # Spacing
    for _ in range(3):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
    
    # Report type label
    peringkat = 'PENGELUAR' if jenis == 'pengeluar' else 'PEMASAR'
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f'PERINGKAT {peringkat}')
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = RGB_PRIMARY
    run.font.name = FONT_MAIN
    
    # Main title block
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(24)
    run = p.add_run('KAJIAN BEKALAN')
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = RGB_PRIMARY
    run.font.name = FONT_MAIN
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('DAN PASARAN')
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = RGB_PRIMARY
    run.font.name = FONT_MAIN
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('SETEMPAT')
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = RGB_PRIMARY
    run.font.name = FONT_MAIN
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('(PROFILING)')
    run.font.size = Pt(20)
    run.font.bold = True
    run.font.color.rgb = RGB_SECONDARY
    run.font.name = FONT_MAIN
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    run = p.add_run(f'TAHUN {tahun}')
    run.font.size = Pt(18)
    run.font.bold = True
    run.font.color.rgb = RGB_SECONDARY
    run.font.name = FONT_MAIN
    
    # Spacing
    for _ in range(2):
        doc.add_paragraph()
    
    # LAPORAN label (triple as in template)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('LAPORAN')
    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = RGB_PRIMARY
    run.font.name = FONT_MAIN
    
    # Spacing
    for _ in range(2):
        doc.add_paragraph()
    
    # Daerah & Negeri
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f'{daerah.upper()}, {negeri.upper()}')
    run.font.size = Pt(18)
    run.font.bold = True
    run.font.color.rgb = RGB_SECONDARY
    run.font.name = FONT_MAIN
    
    # Spacing
    for _ in range(4):
        doc.add_paragraph()
    
    # Footer info box
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('Disediakan Oleh :')
    run.font.size = Pt(10)
    run.font.name = FONT_MAIN
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('Bahagian Risikan dan Pemodenan Pasaran')
    run.font.size = Pt(11)
    run.font.bold = True
    run.font.name = FONT_MAIN
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('Lembaga Pemasaran Pertanian Persekutuan (FAMA)')
    run.font.size = Pt(11)
    run.font.name = FONT_MAIN
    
    doc.add_page_break()


def _add_accent_bar(doc):
    """Add a green accent bar at the top of cover page using a colored table."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    cell.text = ''
    set_cell_background(cell, '1E4D2B')
    # Make it thin bar
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(' ')
    run.font.size = Pt(4)
    
    # Set full width
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else parse_xml(f'<w:tblPr {nsdecls("w")}/>')
    tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="5000" w:type="pct"/>')
    tblPr.append(tblW)


# ============================================================
# FOOTER
# ============================================================

def add_footer(doc, daerah, negeri, tahun, jenis):
    """Add footer to all pages."""
    peringkat = 'Pengeluar' if jenis == 'pengeluar' else 'Pemasar'
    footer_text = (
        f'Laporan Kajian Bekalan dan Pasaran Setempat (Profiling) '
        f'Peringkat {peringkat}, {daerah}, {tahun}'
    )
    
    for section in doc.sections:
        footer = section.footer
        p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        p.text = ''
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(footer_text)
        run.font.size = FONT_SIZE_FOOTER
        run.font.italic = True
        run.font.name = FONT_MAIN
        run.font.color.rgb = RGB_SECONDARY


# ============================================================
# CHART CREATION (300 DPI, FAMA COLORS, CLEAN DESIGN)
# ============================================================

def _setup_chart_style():
    """Apply FAMA corporate style to matplotlib."""
    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
        'font.size': 9,
        'axes.titlesize': 11,
        'axes.titleweight': 'bold',
        'axes.labelsize': 9,
        'axes.grid': False,
        'axes.spines.top': False,
        'axes.spines.right': False,
        'figure.facecolor': 'white',
        'axes.facecolor': 'white',
        'legend.fontsize': 8,
        'legend.framealpha': 0.9,
    })


def create_pie_chart(data_dict, title='', figsize=(6, 4.5)):
    """Create a pie chart with FAMA styling.
    
    Returns BytesIO buffer with 300 DPI PNG.
    """
    _setup_chart_style()
    
    filtered = {k: v for k, v in data_dict.items() if v and v > 0}
    if not filtered:
        return None
    
    fig, ax = plt.subplots(figsize=figsize)
    
    labels = list(filtered.keys())
    values = list(filtered.values())
    total = sum(values)
    colors = CHART_COLORS[:len(labels)]
    
    # Create pie with percentage labels
    def make_autopct(values):
        def autopct(pct):
            val = int(round(pct * total / 100.0))
            return f'{format_number(val)}\n({pct:.1f}%)'
        return autopct
    
    wedges, texts, autotexts = ax.pie(
        values, colors=colors, startangle=90,
        autopct=make_autopct(values),
        pctdistance=0.75,
        textprops={'fontsize': 8}
    )
    
    # Style autotexts
    for autotext in autotexts:
        autotext.set_fontsize(7)
        autotext.set_color('white')
        autotext.set_fontweight('bold')
    
    # Legend
    legend_labels = [f'{l}' for l in labels]
    ax.legend(wedges, legend_labels, loc='center left', bbox_to_anchor=(1.05, 0.5),
              fontsize=8, frameon=True)
    
    if title:
        ax.set_title(title, fontsize=10, fontweight='bold', color=COLORS['secondary'],
                    pad=15)
    
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    buf.seek(0)
    return buf


def create_bar_chart(data_dict, title='', xlabel='', ylabel='Bilangan',
                     figsize=(8, 4.5), horizontal=True, show_pct=True):
    """Create a bar chart with FAMA styling.
    
    Returns BytesIO buffer with 300 DPI PNG.
    """
    _setup_chart_style()
    
    filtered = {k: v for k, v in data_dict.items() if v and v > 0}
    if not filtered:
        return None
    
    fig, ax = plt.subplots(figsize=figsize)
    
    labels = list(filtered.keys())
    values = list(filtered.values())
    total = sum(values)
    colors = CHART_COLORS[:len(labels)]
    
    if horizontal:
        bars = ax.barh(range(len(labels)), values, color=colors, edgecolor='white',
                      linewidth=0.5, height=0.6)
        ax.set_yticks(range(len(labels)))
        ax.set_yticklabels(labels, fontsize=8)
        ax.set_xlabel(xlabel if xlabel else '')
        ax.invert_yaxis()
        
        # Add value labels
        for bar, val in zip(bars, values):
            pct = f' ({val/total*100:.1f}%)' if show_pct and total > 0 else ''
            ax.text(bar.get_width() + max(values) * 0.02,
                   bar.get_y() + bar.get_height() / 2,
                   f'{format_number(val)}{pct}',
                   va='center', fontsize=8, color=COLORS['secondary'])
        
        # Clean x-axis
        ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: format_number(x)))
        ax.spines['left'].set_color(COLORS['border_gray'])
        ax.spines['bottom'].set_color(COLORS['border_gray'])
        
    else:
        bars = ax.bar(range(len(labels)), values, color=colors, edgecolor='white',
                     linewidth=0.5, width=0.6)
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
        ax.set_ylabel(ylabel if ylabel else '')
        
        # Add value labels on top
        for bar, val in zip(bars, values):
            pct = f'\n({val/total*100:.1f}%)' if show_pct and total > 0 else ''
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                   f'{format_number(val)}{pct}',
                   ha='center', va='bottom', fontsize=7, color=COLORS['secondary'])
        
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: format_number(x)))
        ax.spines['left'].set_color(COLORS['border_gray'])
        ax.spines['bottom'].set_color(COLORS['border_gray'])
    
    if title:
        ax.set_title(title, fontsize=10, fontweight='bold', color=COLORS['secondary'],
                    pad=15)
    
    # Minimal grid
    ax.grid(axis='x' if horizontal else 'y', alpha=0.2, linestyle='--',
            color=COLORS['border_gray'])
    
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    buf.seek(0)
    return buf


def create_line_chart(monthly_data, title='', figsize=(10, 5)):
    """Create a line chart for monthly trends with FAMA styling.
    
    Args:
        monthly_data: dict of {category: {month_key: value}}
    Returns BytesIO buffer with 300 DPI PNG.
    """
    _setup_chart_style()
    
    fig, ax = plt.subplots(figsize=figsize)
    
    months_label = ['Jan', 'Feb', 'Mac', 'Apr', 'Mei', 'Jun',
                    'Jul', 'Ogs', 'Sep', 'Okt', 'Nov', 'Dis']
    months_keys = [
        ['jan'], ['feb'], ['mac'], ['apr'], ['mei'], ['jun'],
        ['jul'], ['ogos', 'ogs'], ['sep'], ['okt'], ['nov'], ['dis']
    ]
    
    for idx, (kategori, data) in enumerate(monthly_data.items()):
        values = []
        for month_variants in months_keys:
            val = 0
            for mk in month_variants:
                if mk in data:
                    val = data[mk]
                    break
            values.append(val)
        
        color = CHART_COLORS[idx % len(CHART_COLORS)]
        ax.plot(months_label, values, marker='o', label=kategori, color=color,
               linewidth=2, markersize=5)
    
    ax.set_xlabel('Bulan', fontsize=9)
    ax.set_ylabel('Kuantiti (Kg)', fontsize=9)
    ax.legend(fontsize=8, loc='upper right', frameon=True)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: format_number(x)))
    
    # Styling
    ax.spines['left'].set_color(COLORS['border_gray'])
    ax.spines['bottom'].set_color(COLORS['border_gray'])
    ax.grid(axis='y', alpha=0.2, linestyle='--', color=COLORS['border_gray'])
    
    if title:
        ax.set_title(title, fontsize=10, fontweight='bold', color=COLORS['secondary'],
                    pad=15)
    
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    buf.seek(0)
    return buf


def add_chart_to_doc(doc, chart_buf, width=Inches(5.8)):
    """Insert chart image into document, centered."""
    if chart_buf is None:
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(chart_buf, width=width)
    p.paragraph_format.space_after = Pt(12)


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def format_number(val, decimals=0):
    """Format a number with thousand separators."""
    if val is None:
        return '0'
    try:
        fval = float(val)
        if decimals == 0 and fval == int(fval):
            return f'{int(fval):,}'
        return f'{fval:,.{decimals}f}'
    except (ValueError, TypeError):
        return str(val)


def format_kg_to_mt(kg_val):
    """Convert KG to MT (Metric Ton) with formatting."""
    mt = kg_val / 1000
    if mt >= 1:
        return f'{mt:,.2f}'
    return f'{mt:,.3f}'


def format_percentage(part, total):
    """Format as percentage string."""
    if total == 0:
        return '0.00%'
    return f'{(part / total) * 100:.2f}%'


def add_page_break(doc):
    """Add a page break."""
    doc.add_page_break()
