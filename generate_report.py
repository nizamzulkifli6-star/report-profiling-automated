"""
FAMA Report Profiling Automated Generator
==========================================
Main entry point for generating profiling reports.

Usage:
    python generate_report.py <excel_file> [--type pengeluar|pemasar] [--output <output_path>]

If --type is not specified, the script will try to detect the type from the filename.
"""
import sys
import os
import argparse

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def detect_type(filepath):
    """Detect report type from filename."""
    basename = os.path.basename(filepath).lower()
    if 'pengeluar' in basename:
        return 'pengeluar'
    elif 'pemasar' in basename:
        return 'pemasar'
    return None


def main():
    parser = argparse.ArgumentParser(
        description='FAMA Report Profiling Automated Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python generate_report.py "Pengeluar (ALL SET FINAL) Melaka Tengah.xlsx"
  python generate_report.py "Pemasar (FINAL) Jempol 4.8.2026.xlsx" --type pemasar
  python generate_report.py data.xlsx --type pengeluar --output "Laporan.docx"
        """
    )
    parser.add_argument('excel_file', help='Path to the Excel data file')
    parser.add_argument('--type', '-t', choices=['pengeluar', 'pemasar'],
                       help='Type of report (auto-detected from filename if not specified)')
    parser.add_argument('--output', '-o', help='Output file path (auto-generated if not specified)')
    
    args = parser.parse_args()
    
    # Validate input file
    if not os.path.exists(args.excel_file):
        print(f'ERROR: File not found: {args.excel_file}')
        sys.exit(1)
    
    # Detect or use specified type
    report_type = args.type or detect_type(args.excel_file)
    if not report_type:
        print('ERROR: Cannot detect report type from filename.')
        print('Please specify --type pengeluar or --type pemasar')
        sys.exit(1)
    
    print(f'=' * 60)
    print(f'FAMA Report Profiling Automated Generator')
    print(f'=' * 60)
    print(f'Input file : {args.excel_file}')
    print(f'Report type: {report_type.upper()}')
    print()
    
    # Generate report
    try:
        if report_type == 'pengeluar':
            from src.pdf_generator import generate_pengeluar_pdf
            template = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   'CONTOH LAPORAN PROFILING PENGELUAR TAHUN 2026.pdf')
            output_path = args.output or f'Laporan_Pengeluar_{report_type}.pdf'
            print('Processing data...')
            result = generate_pengeluar_pdf(args.excel_file, template, output_path)
        else:
            from src.pdf_generator import generate_pemasar_pdf
            template = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   'CONTOH LAPORAN PROFILING PEMASAR TAHUN 2026.pdf')
            output_path = args.output or f'Laporan_Pemasar_{report_type}.pdf'
            print('Processing data...')
            result = generate_pemasar_pdf(args.excel_file, template, output_path)
        
        print(f'\nReport generated successfully!')
        print(f'Output: {result}')
        print(f'=' * 60)
        
    except Exception as e:
        print(f'\nERROR: {e}')
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
