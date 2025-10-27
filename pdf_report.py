from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import io

def generar_reporte_pdf(df_transacciones):
    buffer = io.BytesIO()
    
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f77b4'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#333333'),
        spaceAfter=12,
        alignment=TA_LEFT
    )
    
    title = Paragraph("💰 Reporte Financiero", title_style)
    elements.append(title)
    
    fecha_reporte = Paragraph(f"Generado el: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal'])
    elements.append(fecha_reporte)
    elements.append(Spacer(1, 0.3*inch))
    
    total_ingresos = df_transacciones[df_transacciones['tipo'] == 'Ingreso']['monto'].sum()
    total_gastos = df_transacciones[df_transacciones['tipo'] == 'Gasto']['monto'].sum()
    balance = total_ingresos - total_gastos
    
    resumen_heading = Paragraph("Resumen Financiero", heading_style)
    elements.append(resumen_heading)
    
    resumen_data = [
        ['Concepto', 'Monto'],
        ['Total Ingresos', f'${total_ingresos:,.2f}'],
        ['Total Gastos', f'${total_gastos:,.2f}'],
        ['Balance', f'${balance:,.2f}']
    ]
    
    resumen_table = Table(resumen_data, colWidths=[3*inch, 2*inch])
    resumen_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f77b4')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(resumen_table)
    elements.append(Spacer(1, 0.3*inch))
    
    transacciones_heading = Paragraph("Detalle de Transacciones", heading_style)
    elements.append(transacciones_heading)
    
    df_sorted = df_transacciones.sort_values('fecha', ascending=False)
    
    trans_data = [['Fecha', 'Tipo', 'Categoría', 'Monto', 'Descripción']]
    
    for _, row in df_sorted.iterrows():
        fecha_str = row['fecha'].strftime('%Y-%m-%d') if hasattr(row['fecha'], 'strftime') else str(row['fecha'])
        trans_data.append([
            fecha_str,
            row['tipo'],
            row['categoria'],
            f"${row['monto']:,.2f}",
            str(row['descripcion'])[:30]
        ])
    
    trans_table = Table(trans_data, colWidths=[1*inch, 1*inch, 1.2*inch, 1*inch, 2.3*inch])
    trans_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f77b4')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
    ]))
    
    elements.append(trans_table)
    
    doc.build(elements)
    
    buffer.seek(0)
    return buffer
