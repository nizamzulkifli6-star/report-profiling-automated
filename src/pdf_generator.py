"""
PDF Report Generator using template-based approach.
Opens the FAMA Canva PDF template and replaces text/data with actual values.
Keeps all graphics, backgrounds, headers, footers intact.
"""
import fitz  # PyMuPDF
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def find_and_replace_text(page, old_text, new_text, font_size=None, font_name=None):
    """Find text on a page and replace it with new text at same position."""
    text_instances = page.search_for(old_text)
    for inst in text_instances:
        # Redact (white-out) the old text
        page.add_redact_annot(inst, fill=(1, 1, 1))  # white fill
    page.apply_redactions()
    
    # Re-search to get exact position for placement
    # Since we redacted, we need the original position
    # We stored inst above
    for inst in text_instances:
        # Insert new text at same position
        fs = font_size if font_size else 12
        fn = font_name if font_name else "helv"
        page.insert_text(
            (inst.x0, inst.y1 - 2),  # slightly adjusted baseline
            new_text,
            fontsize=fs,
            fontname=fn,
            color=(0, 0, 0)
        )


def replace_text_exact(page, old_text, new_text, case_sensitive=True):
    """Replace text keeping original formatting as close as possible.
    Uses redaction to remove old text, then inserts new text at same position.
    """
    if case_sensitive:
        areas = page.search_for(old_text)
    else:
        areas = page.search_for(old_text, flags=fitz.TEXT_PRESERVE_WHITESPACE)
    
    if not areas:
        return False
    
    # Get text properties from the first match area
    blocks = page.get_text("dict")["blocks"]
    target_font = "helv"
    target_size = 12.0
    target_color = (0, 0, 0)
    
    for block in blocks:
        if block["type"] != 0:
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                if old_text in span["text"]:
                    target_size = span["size"]
                    # Convert int color to RGB tuple
                    c = span["color"]
                    target_color = ((c >> 16) & 0xFF) / 255.0, ((c >> 8) & 0xFF) / 255.0, (c & 0xFF) / 255.0
                    target_font = "helv"  # PyMuPDF built-in
                    break
    
    # Redact old text
    for area in areas:
        # Use the page background color for redaction
        page.add_redact_annot(area, fill=(1, 1, 1))
    page.apply_redactions()
    
    # Insert new text at first match position
    if areas:
        rect = areas[0]
        page.insert_text(
            (rect.x0, rect.y1 - 1),
            new_text,
            fontsize=target_size,
            fontname=target_font,
            color=target_color
        )
    
    return True


def generate_pengeluar_pdf(excel_path, template_path, output_path):
    """Generate Pengeluar PDF report by modifying the template.
    
    Strategy:
    - Copy entire template PDF (keeps all design)
    - Replace daerah-specific text (KANGAR -> actual daerah)
    - Replace data values on specific pages
    """
    from src.data_pengeluar import process_pengeluar
    
    # Process data
    data = process_pengeluar(excel_path)
    daerah = data['daerah']
    negeri = data['negeri']
    tahun = data['tahun']
    demo = data['demografi']
    bekalan = data['bekalan']
    saluran = data['saluran_pasaran']
    
    # Template daerah (what to replace)
    template_daerah = "Kangar"
    template_negeri = "Perlis"
    template_daerah_upper = "KANGAR"
    template_negeri_upper = "PERLIS"
    
    # Open template
    doc = fitz.open(template_path)
    
    # Global replacements across all pages
    for page_num in range(doc.page_count):
        page = doc[page_num]
        
        # Replace daerah/negeri references
        _safe_replace(page, template_daerah_upper, daerah.upper())
        _safe_replace(page, template_negeri_upper, negeri.upper())
        _safe_replace(page, f"{template_daerah}, {template_negeri}", f"{daerah}, {negeri}")
        _safe_replace(page, template_daerah, daerah)
        _safe_replace(page, template_negeri, negeri)
        _safe_replace(page, f"Kangar,", f"{daerah},")
    
    # Page-specific data replacements
    _replace_page_data(doc, data)
    
    # Save with compression
    doc.save(output_path, garbage=4, deflate=True, clean=True)
    doc.close()
    
    return output_path


def generate_pemasar_pdf(excel_path, template_path, output_path):
    """Generate Pemasar PDF report by modifying the template."""
    from src.data_pemasar import process_pemasar
    
    data = process_pemasar(excel_path)
    daerah = data['daerah']
    negeri = data['negeri']
    
    # Template daerah
    template_daerah = "Hulu Langat"
    template_negeri = "Selangor"
    template_daerah_upper = "HULU LANGAT"
    template_negeri_upper = "SELANGOR"
    
    doc = fitz.open(template_path)
    
    for page_num in range(doc.page_count):
        page = doc[page_num]
        _safe_replace(page, template_daerah_upper, daerah.upper())
        _safe_replace(page, template_negeri_upper, negeri.upper())
        _safe_replace(page, f"{template_daerah}, {template_negeri}", f"{daerah}, {negeri}")
        _safe_replace(page, template_daerah, daerah)
        _safe_replace(page, template_negeri, negeri)
        _safe_replace(page, "Hulu Langat", daerah)
    
    # Page-specific data replacements for Pemasar
    _replace_pemasar_data(doc, data)
    
    doc.save(output_path, garbage=4, deflate=True, clean=True)
    doc.close()
    
    return output_path


def _safe_replace(page, old_text, new_text):
    """Safely replace text on a page - find, redact text only, rewrite.
    Uses overlay approach to minimize image decompression.
    """
    areas = page.search_for(old_text)
    if not areas:
        return
    
    # Get font info from original text
    target_size = 12.0
    target_color = (0, 0, 0)
    
    blocks = page.get_text("dict")["blocks"]
    for block in blocks:
        if block["type"] != 0:
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                if old_text in span["text"]:
                    target_size = span["size"]
                    c = span["color"]
                    target_color = ((c >> 16) & 0xFF) / 255.0, ((c >> 8) & 0xFF) / 255.0, (c & 0xFF) / 255.0
                    break
    
    # Redact only text (no image redaction)
    for area in areas:
        annot = page.add_redact_annot(area)
        annot.set_info(content="")
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
    
    # Insert new text at each location
    for area in areas:
        page.insert_text(
            (area.x0, area.y1 - 1),
            new_text,
            fontsize=target_size,
            fontname="helv",
            color=target_color
        )


def _replace_page_data(doc, data):
    """Replace specific data values on Pengeluar template pages."""
    demo = data['demografi']
    bekalan = data['bekalan']
    total = demo['total_responden']
    total_pengeluaran = bekalan['total_pengeluaran']
    
    # Page 21 (Ringkasan Penemuan) - replace key statistics
    # The template shows "564" as jumlah responden and "4,854.86 MT" as pengeluaran
    # We search for these and replace with actual values
    
    for page_num in range(doc.page_count):
        page = doc[page_num]
        text = page.get_text()
        
        # Look for the ringkasan penemuan page (has "STATISTIK UTAMA" or responden count)
        if "564" in text and "JUMLAH RESPONDEN" in text.upper():
            _safe_replace(page, "564", str(total))
        
        if "4,854.86" in text:
            mt_val = f"{total_pengeluaran/1000:,.2f}"
            _safe_replace(page, "4,854.86", mt_val)
        
        if "4,854,855" in text:
            _safe_replace(page, "4,854,855", f"{int(total_pengeluaran):,}")


def _replace_pemasar_data(doc, data):
    """Replace specific data values on Pemasar template pages."""
    demo = data['demografi']
    total = demo['total_responden']
    purata = demo['purata_jualan']
    
    for page_num in range(doc.page_count):
        page = doc[page_num]
        text = page.get_text()
        
        # Replace responden count (template shows 446)
        if "446" in text and "RESPONDEN" in text.upper():
            _safe_replace(page, "446", str(total))
        
        # Replace purata jualan (template shows 72,112)
        if "72,112" in text:
            _safe_replace(page, "72,112", f"{int(purata):,}")
