"""
PDF Generator Module
Generates professional invoice PDFs with printing support.
"""

import os
import platform
import subprocess
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


class PDFGenerator:
    """Generates invoice PDFs with printing support."""

    def __init__(self, output_dir: str = "invoices"):
        """
        Initialize PDF generator.

        Args:
            output_dir: Directory to save PDFs
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def generate_invoice(self, invoice_data: Dict[str, Any], items: List[Dict[str, Any]],
                        pharmacy_info: Dict[str, Any], salesperson_name: str = None) -> str:
        """
        Generate invoice PDF.

        Args:
            invoice_data: Invoice header data
            items: List of invoice items
            pharmacy_info: Pharmacy information
            salesperson_name: Name of the salesperson who created the invoice

        Returns:
            Path to generated PDF
        """
        # Create filename
        filename = f"{invoice_data['invoice_number']}.pdf"
        filepath = self.output_dir / filename

        # Create PDF
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=letter,
            rightMargin=0.5 * inch,
            leftMargin=0.5 * inch,
            topMargin=0.5 * inch,
            bottomMargin=0.5 * inch
        )

        # Container for PDF elements
        elements = []

        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=6,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=12,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=12,
            fontName='Helvetica-Bold'
        )
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_LEFT
        )
        center_style = ParagraphStyle(
            'CustomCenter',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#7f8c8d')
        )

        # Try to add logo - check multiple possible locations
        import sys
        
        # Get the base path (works for both development and PyInstaller)
        if getattr(sys, 'frozen', False):
            # Running as compiled exe
            base_path = Path(sys._MEIPASS) if hasattr(sys, '_MEIPASS') else Path(os.path.dirname(sys.executable))
            exe_dir = Path(os.path.dirname(sys.executable))
        else:
            # Running as script
            base_path = Path('.')
            exe_dir = Path('.')
        
        # Look for plogo.jpg specifically for invoices (priority), then fallback to other logos
        logo_paths = [
            # Priority: plogo.jpg for invoices
            exe_dir / 'assets' / 'images' / 'plogo.jpg',
            exe_dir / 'assets' / 'images' / 'plogo.jpeg',
            exe_dir / 'assets' / 'images' / 'plogo.png',
            base_path / 'assets' / 'images' / 'plogo.jpg',
            base_path / 'assets' / 'images' / 'plogo.jpeg',
            base_path / 'assets' / 'images' / 'plogo.png',
            Path('assets/images/plogo.jpg'),
            Path('assets/images/plogo.jpeg'),
            Path('assets/images/plogo.png'),
            # Fallback to regular logo
            exe_dir / 'assets' / 'images' / 'logo.png',
            exe_dir / 'assets' / 'images' / 'logo.jpg',
            exe_dir / 'assets' / 'images' / 'logo.jpeg',
            exe_dir / 'assets' / 'logo.png',
            exe_dir / 'assets' / 'logo.jpg',
            exe_dir / 'assets' / 'logo.jpeg',
            exe_dir / 'logo.png',
            exe_dir / 'logo.jpg',
            exe_dir / 'logo.jpeg',
            # Check in _MEIPASS (PyInstaller temp folder)
            base_path / 'assets' / 'images' / 'logo.png',
            base_path / 'assets' / 'images' / 'logo.jpg',
            base_path / 'assets' / 'images' / 'logo.jpeg',
            base_path / 'assets' / 'logo.png',
            base_path / 'assets' / 'logo.jpg',
            base_path / 'assets' / 'logo.jpeg',
            base_path / 'logo.png',
            base_path / 'logo.jpg',
            base_path / 'logo.jpeg',
            # Check in current working directory
            Path('assets/images/logo.png'),
            Path('assets/images/logo.jpg'),
            Path('assets/images/logo.jpeg'),
            Path('assets/logo.png'),
            Path('assets/logo.jpg'),
            Path('assets/logo.jpeg'),
            Path('logo.png'),
            Path('logo.jpg'),
            Path('logo.jpeg'),
        ]
        
        logo_added = False
        for logo_path in logo_paths:
            if logo_path.exists():
                try:
                    # Create centered logo at the top (larger size since logo includes text)
                    logo_img = Image(str(logo_path), width=2.5*inch, height=2*inch)
                    
                    # Create header table with centered logo
                    header_data = [[logo_img]]
                    header_table = Table(header_data, colWidths=[7*inch])
                    header_table.setStyle(TableStyle([
                        ('ALIGN', (0, 0), (0, 0), 'CENTER'),
                        ('VALIGN', (0, 0), (0, 0), 'MIDDLE'),
                    ]))
                    elements.append(header_table)
                    elements.append(Spacer(1, 0.1 * inch))
                    
                    # Add phone and address below logo (centered)
                    elements.append(Paragraph(f"Phone: {pharmacy_info['phone']}", center_style))
                    elements.append(Paragraph(pharmacy_info['address'], center_style))
                    
                    logo_added = True
                    break
                except Exception as e:
                    print(f"Failed to add logo from {logo_path}: {e}")
                    continue
        
        # If no logo found, use text-only header
        if not logo_added:
            elements.append(Paragraph(pharmacy_info['pharmacy_name'], title_style))
            elements.append(Paragraph(f"Phone: {pharmacy_info['phone']}", center_style))
            elements.append(Paragraph(pharmacy_info['address'], center_style))
        
        elements.append(Spacer(1, 0.3 * inch))

        # Invoice info
        invoice_info_data = [
            ['Invoice Number:', invoice_data['invoice_number']],
            ['Date:', datetime.strptime(invoice_data['invoice_date'], '%Y-%m-%d %H:%M:%S').strftime('%d-%m-%Y %I:%M %p')],
            ['Served By:', salesperson_name or 'Staff']
        ]
        invoice_info_table = Table(invoice_info_data, colWidths=[2 * inch, 3 * inch])
        invoice_info_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
            ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2c3e50')),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(invoice_info_table)
        elements.append(Spacer(1, 0.3 * inch))

        # Items table
        items_data = [['#', 'Product Name', 'Type', 'Qty', 'Unit Price', 'Total']]

        for idx, item in enumerate(items, 1):
            items_data.append([
                str(idx),
                item['medicine_name'],
                item['medicine_type'],
                str(item['quantity']),
                f"Rs. {item['price']:.2f}",
                f"Rs. {item['total']:.2f}"
            ])

        items_table = Table(items_data, colWidths=[0.5 * inch, 2.5 * inch, 1.2 * inch, 0.7 * inch, 1 * inch, 1.3 * inch])
        items_table.setStyle(TableStyle([
            # Header
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            # Body
            ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#2c3e50')),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),
            ('ALIGN', (1, 1), (2, -1), 'LEFT'),
            ('ALIGN', (3, 1), (-1, -1), 'RIGHT'),
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(items_table)
        elements.append(Spacer(1, 0.2 * inch))

        # Totals
        totals_data = [
            ['Subtotal:', f"Rs. {invoice_data['subtotal']:.2f}"],
            ['Discount:', f"Rs. {invoice_data['discount_amount']:.2f}"],
            ['Grand Total:', f"Rs. {invoice_data['grand_total']:.2f}"]
        ]

        totals_table = Table(totals_data, colWidths=[5.2 * inch, 1.8 * inch])
        totals_table.setStyle(TableStyle([
            ('FONT', (0, 0), (0, 1), 'Helvetica', 10),
            ('FONT', (1, 0), (1, 1), 'Helvetica', 10),
            ('FONT', (0, 2), (-1, 2), 'Helvetica-Bold', 12),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2c3e50')),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('LINEABOVE', (0, 2), (-1, 2), 1.5, colors.HexColor('#2c3e50')),
            ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#ecf0f1')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(totals_table)
        elements.append(Spacer(1, 0.4 * inch))

        # Thank you message
        thank_you_style = ParagraphStyle(
            'ThankYou',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#27ae60'),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        elements.append(Paragraph("Thank you for trusting KK Pharmacy with your care!", thank_you_style))
        
        # Notes section
        elements.append(Spacer(1, 0.2 * inch))
        
        # Note header style (left-aligned)
        note_header_style = ParagraphStyle(
            'NoteHeader',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_LEFT,
            fontName='Helvetica-Bold',
            leftIndent=0.5 * inch
        )
        elements.append(Paragraph("Note:", note_header_style))
        elements.append(Spacer(1, 0.03 * inch))
        
        # Note items style (left-aligned)
        note_item_style = ParagraphStyle(
            'NoteItem',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#555555'),
            alignment=TA_LEFT,
            fontName='Helvetica',
            leftIndent=0.5 * inch
        )
        
        # Note 1: Return policy
        elements.append(Paragraph("1. Returns accepted within 10 days with original bill.", note_item_style))
        elements.append(Spacer(1, 0.02 * inch))
        
        # Note 2: Non-returnable items
        elements.append(Paragraph("2. Inhalers, loose tablets, cold-chain (fridge) items, and cosmetics are non-returnable.", note_item_style))

        # Build PDF
        doc.build(elements)

        return str(filepath)

    def open_pdf(self, filepath: str) -> bool:
        """
        Open PDF file with default viewer.

        Args:
            filepath: Path to PDF file

        Returns:
            True if successful, False otherwise
        """
        try:
            system = platform.system()
            if system == 'Windows':
                os.startfile(filepath)
            elif system == 'Darwin':  # macOS
                subprocess.run(['open', filepath])
            else:  # Linux
                subprocess.run(['xdg-open', filepath])
            return True
        except Exception as e:
            print(f"Failed to open PDF: {e}")
            return False

    def print_pdf(self, filepath: str) -> bool:
        """
        Print PDF file directly to default printer.

        Args:
            filepath: Path to PDF file

        Returns:
            True if successful, False otherwise
        """
        try:
            system = platform.system()
            
            if system == 'Windows':
                # Windows - use default PDF viewer's print function
                import win32api
                import win32print
                win32api.ShellExecute(0, "print", filepath, None, ".", 0)
                return True
                
            elif system == 'Darwin':  # macOS
                # macOS - use lpr command
                subprocess.run(['lpr', filepath], check=True)
                return True
                
            else:  # Linux
                # Linux - use lpr or lp command
                try:
                    subprocess.run(['lpr', filepath], check=True)
                    return True
                except FileNotFoundError:
                    # Try lp if lpr is not available
                    subprocess.run(['lp', filepath], check=True)
                    return True
                    
        except ImportError:
            # win32api not available on Windows, try alternative
            try:
                if platform.system() == 'Windows':
                    os.startfile(filepath, "print")
                    return True
            except Exception as e:
                print(f"Failed to print PDF: {e}")
                return False
        except Exception as e:
            print(f"Failed to print PDF: {e}")
            return False

    def print_with_dialog(self, filepath: str) -> bool:
        """
        Open print dialog for the PDF file.
        This opens the PDF in the default viewer with print dialog.

        Args:
            filepath: Path to PDF file

        Returns:
            True if successful, False otherwise
        """
        try:
            system = platform.system()
            
            if system == 'Windows':
                # Open with print dialog
                try:
                    os.startfile(filepath, "print")
                    return True
                except:
                    # Fallback - just open the file
                    os.startfile(filepath)
                    return True
                    
            elif system == 'Darwin':  # macOS
                # Open Preview with print dialog
                subprocess.run(['open', '-a', 'Preview', filepath])
                # Note: User needs to press Cmd+P to print
                return True
                
            else:  # Linux
                # Open with default PDF viewer
                subprocess.run(['xdg-open', filepath])
                # Note: User needs to press Ctrl+P to print
                return True
                
        except Exception as e:
            print(f"Failed to open print dialog: {e}")
            return False
