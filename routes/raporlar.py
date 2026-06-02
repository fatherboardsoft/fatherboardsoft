import os
from datetime import datetime
from io import BytesIO
from flask import Blueprint, render_template, make_response
from flask_login import login_required, current_user
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from models import db
from models.proje import Proje
from models.gorusme import Gorusme

bp = Blueprint('raporlar', __name__, url_prefix='/raporlar')

# Türkçe font desteği
try:
    if os.path.exists('C:/Windows/Fonts/arial.ttf'):
        pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
        pdfmetrics.registerFont(TTFont('Arial-Bold', 'C:/Windows/Fonts/arialbd.ttf'))
    else:
        pdfmetrics.registerFont(TTFont('Arial', 'Helvetica'))
        pdfmetrics.registerFont(TTFont('Arial-Bold', 'Helvetica-Bold'))
except:
    pdfmetrics.registerFont(TTFont('Arial', 'Helvetica'))
    pdfmetrics.registerFont(TTFont('Arial-Bold', 'Helvetica-Bold'))

@bp.route('/')
@login_required
def index():
    if current_user.is_admin():
        toplam_proje = Proje.query.filter_by(arsivlendi=False).count()
        toplam_gorusme = Gorusme.query.filter_by(arsivlendi=False).count()
        toplam_ogrenci = 0
        bugun_gorusme = Gorusme.query.filter(
            db.func.date(Gorusme.tarih) == datetime.now().date(), 
            Gorusme.arsivlendi == False
        ).count()
    else:
        toplam_proje = Proje.query.filter_by(kaydeden_id=current_user.id, arsivlendi=False).count()
        toplam_gorusme = Gorusme.query.filter_by(kaydeden_id=current_user.id, arsivlendi=False).count()
        toplam_ogrenci = 0
        bugun_gorusme = Gorusme.query.filter(
            db.func.date(Gorusme.tarih) == datetime.now().date(), 
            Gorusme.kaydeden_id == current_user.id, 
            Gorusme.arsivlendi == False
        ).count()
    
    return render_template('raporlar/index.html', 
                         toplam_proje=toplam_proje, 
                         toplam_ogrenci=toplam_ogrenci, 
                         toplam_gorusme=toplam_gorusme, 
                         bugun_gorusme=bugun_gorusme)

@bp.route('/pdf/projeler')
@login_required
def proje_listesi_pdf():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), 
                           rightMargin=20, leftMargin=20, topMargin=30, bottomMargin=20)
    styles = getSampleStyleSheet()
    
    baslik_style = ParagraphStyle(
        'BaslikStyle',
        parent=styles['Heading1'],
        fontName='Arial-Bold',
        fontSize=18,
        alignment=1,
        spaceAfter=20,
        textColor=colors.HexColor('#4361ee')
    )
    
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=10,
        alignment=0,
        spaceAfter=6
    )
    
    elements = []
    elements.append(Paragraph("PROJE LISTESI RAPORU", baslik_style))
    elements.append(Spacer(1, 10))
    
    tarih_str = datetime.now().strftime('%d/%m/%Y %H:%M')
    elements.append(Paragraph(f"Olusturulma Tarihi: {tarih_str}", normal_style))
    elements.append(Spacer(1, 20))
    
    if current_user.is_admin():
        toplam_proje = Proje.query.filter_by(arsivlendi=False).count()
        projeler = Proje.query.filter_by(arsivlendi=False).order_by(Proje.basvuru_tarihi.desc()).all()
    else:
        toplam_proje = Proje.query.filter_by(kaydeden_id=current_user.id, arsivlendi=False).count()
        projeler = Proje.query.filter_by(kaydeden_id=current_user.id, arsivlendi=False).order_by(Proje.basvuru_tarihi.desc()).all()
    
    stats_text = f"<para><b>Toplam Proje:</b> {toplam_proje} | <b>Rapor Tarihi:</b> {tarih_str}</para>"
    elements.append(Paragraph(stats_text, normal_style))
    elements.append(Spacer(1, 20))
    
    data = [['Proje Kodu', 'Proje Adi', 'Danisman', 'Durum']]
    for proje in projeler:
        data.append([
            proje.proje_kodu or '-',
            proje.proje_adi[:40] + ('...' if len(proje.proje_adi) > 40 else ''),
            proje.danisman_ogretmen,
            proje.durum_bilgisi.ad if proje.durum_bilgisi else '-'
        ])
    
    table = Table(data, colWidths=[2*inch, 3.5*inch, 2*inch, 2*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4361ee')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Arial-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dee2e6')),
        ('FONTNAME', (0, 1), (-1, -1), 'Arial'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 30))
    elements.append(Paragraph(f"Rapor {tarih_str} tarihinde olusturulmustur.", normal_style))
    
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=proje_listesi_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    return response

@bp.route('/pdf/gorusmeler')
@login_required
def gorusme_listesi_pdf():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), 
                           rightMargin=20, leftMargin=20, topMargin=30, bottomMargin=20)
    styles = getSampleStyleSheet()
    
    baslik_style = ParagraphStyle(
        'BaslikStyle',
        parent=styles['Heading1'],
        fontName='Arial-Bold',
        fontSize=18,
        alignment=1,
        spaceAfter=20,
        textColor=colors.HexColor('#f72585')
    )
    
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontName='Arial',
        fontSize=10,
        alignment=0,
        spaceAfter=6
    )
    
    elements = []
    elements.append(Paragraph("GORUSME LISTESI RAPORU", baslik_style))
    elements.append(Spacer(1, 10))
    
    tarih_str = datetime.now().strftime('%d/%m/%Y %H:%M')
    elements.append(Paragraph(f"Olusturulma Tarihi: {tarih_str}", normal_style))
    elements.append(Spacer(1, 20))
    
    if current_user.is_admin():
        toplam_gorusme = Gorusme.query.filter_by(arsivlendi=False).count()
        gorusmeler = Gorusme.query.filter_by(arsivlendi=False).order_by(Gorusme.tarih.desc()).all()
    else:
        toplam_gorusme = Gorusme.query.filter_by(kaydeden_id=current_user.id, arsivlendi=False).count()
        gorusmeler = Gorusme.query.filter_by(kaydeden_id=current_user.id, arsivlendi=False).order_by(Gorusme.tarih.desc()).all()
    
    stats_text = f"<para><b>Toplam Görüsme:</b> {toplam_gorusme}</para>"
    elements.append(Paragraph(stats_text, normal_style))
    elements.append(Spacer(1, 20))
    
    data = [['Görüsme Kodu', 'Tarih', 'Konu', 'Görüsülen', 'Proje']]
    for gorusme in gorusmeler:
        gorusulen = f"{gorusme.gorusulen_adi or ''} {gorusme.gorusulen_soyadi or ''}".strip() or '-'
        proje_adi = gorusme.proje_bilgisi.proje_kodu if gorusme.proje_bilgisi else '-'
        data.append([
            gorusme.gorusme_kodu or '-',
            gorusme.tarih.strftime('%d.%m.%Y %H:%M') if gorusme.tarih else '-',
            gorusme.konu[:40] + ('...' if len(gorusme.konu) > 40 else '') if gorusme.konu else '-',
            gorusulen,
            proje_adi
        ])
    
    table = Table(data, colWidths=[1.2*inch, 1.5*inch, 2.5*inch, 1.5*inch, 1.3*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f72585')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Arial-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dee2e6')),
        ('FONTNAME', (0, 1), (-1, -1), 'Arial'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 30))
    elements.append(Paragraph(f"Rapor {tarih_str} tarihinde olusturulmustur.", normal_style))
    
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=gorusme_listesi_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    return response