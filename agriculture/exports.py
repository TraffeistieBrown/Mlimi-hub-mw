"""Downloadable farm records for the signed-in farmer only.

Two formats are produced server-side from the farmer's own rows:
- CSV bundle: a ZIP of one CSV per record type (opens in Excel/Sheets).
- PDF report: a printable Mlimi Hub summary built with ReportLab
  (already a project dependency).
"""
import csv
import io
import zipfile
from datetime import datetime

from django.utils import timezone

from .models import CropRecord, LivestockRecord, ExpenseIncome, HarvestStock, DiseaseEvent, DiaryNote


def _text(value):
    return '' if value is None else str(value)


def _section_rows(user):
    """Return [(filename, title, fieldnames, rows)] for every record type."""
    sections = []

    rows = [{
        'crop': _text(r.crop), 'field_name': r.field_name, 'variety': r.variety,
        'planting_date': _text(r.planting_date), 'expected_harvest': _text(r.expected_harvest),
        'actual_harvest': _text(r.actual_harvest), 'quantity_harvested': _text(r.quantity_harvested),
        'unit': r.unit, 'notes': r.notes, 'created_at': _text(r.created_at),
    } for r in CropRecord.objects.filter(user=user).select_related('crop')]
    sections.append(('crop_records.csv', 'Crop records',
                     ['crop', 'field_name', 'variety', 'planting_date', 'expected_harvest', 'actual_harvest', 'quantity_harvested', 'unit', 'notes', 'created_at'], rows))

    rows = [{
        'species': _text(r.species), 'animal_group_id': r.animal_group_id, 'breed': r.breed,
        'quantity': r.quantity, 'acquisition_date': _text(r.acquisition_date), 'notes': r.notes,
        'created_at': _text(r.created_at),
    } for r in LivestockRecord.objects.filter(user=user).select_related('species')]
    sections.append(('livestock_records.csv', 'Livestock records',
                     ['species', 'animal_group_id', 'breed', 'quantity', 'acquisition_date', 'notes', 'created_at'], rows))

    rows = [{
        'transaction_date': _text(r.transaction_date), 'kind': r.kind, 'category': r.category,
        'amount_mwk': _text(r.amount_mwk), 'notes': r.notes, 'created_at': _text(r.created_at),
    } for r in ExpenseIncome.objects.filter(user=user).order_by('transaction_date')]
    sections.append(('expenses_income.csv', 'Expenses & income',
                     ['transaction_date', 'kind', 'category', 'amount_mwk', 'notes', 'created_at'], rows))

    rows = [{
        'crop': _text(r.crop), 'quantity': _text(r.quantity), 'unit': r.unit,
        'storage_location': r.storage_location, 'quantity_sold': _text(r.quantity_sold),
        'created_at': _text(r.created_at),
    } for r in HarvestStock.objects.filter(user=user).select_related('crop')]
    sections.append(('harvest_stock.csv', 'Harvest stock',
                     ['crop', 'quantity', 'unit', 'storage_location', 'quantity_sold', 'created_at'], rows))

    rows = [{
        'subject_type': r.subject_type, 'subject_name': r.subject_name, 'event_date': _text(r.event_date),
        'symptoms': r.symptoms, 'action_taken': r.action_taken, 'outcome': r.outcome,
        'created_at': _text(r.created_at),
    } for r in DiseaseEvent.objects.filter(user=user)]
    sections.append(('disease_events.csv', 'Disease events',
                     ['subject_type', 'subject_name', 'event_date', 'symptoms', 'action_taken', 'outcome', 'created_at'], rows))

    rows = [{
        'title': r.title, 'body': r.body, 'created_at': _text(r.created_at),
    } for r in DiaryNote.objects.filter(user=user)]
    sections.append(('diary_notes.csv', 'Diary notes', ['title', 'body', 'created_at'], rows))

    return sections


def csv_zip_bytes(user):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for filename, _title, fieldnames, rows in _section_rows(user):
            stream = io.StringIO()
            writer = csv.DictWriter(stream, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
            archive.writestr(filename, stream.getvalue())
    return buffer.getvalue()


def _cell(value):
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph
    style = ParagraphStyle('cell', fontSize=8, leading=10)
    return Paragraph(str(_text(value)).replace('\n', '<br/>'), style)


def pdf_bytes(user):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=1.5 * cm, rightMargin=1.5 * cm,
                            topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                            title='Mlimi Hub farm records', author='Mlimi Hub')
    styles = getSampleStyleSheet()
    story = [
        Paragraph('Mlimi Hub — My farm records', styles['Title']),
        Paragraph(f'Farmer: {user.full_name}', styles['Normal']),
        Paragraph(f'Generated: {timezone.localtime().strftime("%d %B %Y, %H:%M")}', styles['Normal']),
        Spacer(1, 0.5 * cm),
    ]
    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#14532d')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dce7db')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f4f7f3')]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ])
    for _filename, title, fieldnames, rows in _section_rows(user):
        story.append(Paragraph(title, styles['Heading2']))
        if not rows:
            story.append(Paragraph('No records yet.', styles['Normal']))
        else:
            header = [_cell(name) for name in fieldnames]
            body = [[_cell(row.get(name, '')) for name in fieldnames] for row in rows]
            story.append(Table([header, *body], repeatRows=1, style=table_style))
        story.append(Spacer(1, 0.6 * cm))
    doc.build(story)
    return buffer.getvalue()


def download_filename(user, extension):
    stamp = datetime.now().strftime('%Y%m%d')
    safe_phone = ''.join(ch for ch in str(user.phone_number) if ch.isdigit()) or 'farmer'
    return f'mlimi-hub-records-{safe_phone}-{stamp}.{extension}'
