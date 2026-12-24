import io
from pathlib import Path
from django.conf import settings
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_visa_invitation_pdf(visa_req) -> bytes:
    """Generate an official GhanaFest Saskatchewan 2027 Visa Invitation Letter PDF."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        leftMargin=0.8 * inch,
        rightMargin=0.8 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )

    styles = getSampleStyleSheet()
    green = colors.HexColor('#0d3b26')
    gold = colors.HexColor('#e8aa25')
    muted = colors.HexColor('#4b6154')

    heading_style = ParagraphStyle(
        'GFHeading',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=green,
        spaceAfter=4,
    )
    sub_style = ParagraphStyle(
        'GFSub',
        parent=styles['Normal'],
        fontSize=10,
        textColor=muted,
        spaceAfter=12,
    )
    body_style = ParagraphStyle(
        'GFBody',
        parent=styles['Normal'],
        fontSize=10.5,
        leading=15,
        spaceAfter=10,
    )
    small_style = ParagraphStyle(
        'GFSmall',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=12,
        textColor=muted,
    )

    elements = []
    logo_path = Path(settings.BASE_DIR) / 'festival' / 'static' / 'festival' / 'images' / 'ghanafest-logo.jpg'
    if logo_path.exists():
        elements.append(Image(str(logo_path), width=1.4 * inch, height=1.4 * inch))
        elements.append(Spacer(1, 0.1 * inch))

    elements.append(Paragraph('GHANAFEST SASKATCHEWAN EVENT PRODUCTIONS INC.', heading_style))
    elements.append(Paragraph('Regina, Saskatchewan, Canada • info@ghanafestsask.ca', sub_style))
    elements.append(
        Paragraph(
            f'<b>OFFICIAL EVENT INVITATION LETTER</b><br/>'
            f'Reference: {visa_req.request_code} &nbsp;|&nbsp; Date Issued: {timezone.now().strftime("%B %d, %Y")}',
            body_style,
        )
    )
    elements.append(Spacer(1, 0.1 * inch))

    elements.append(
        Paragraph(
            'To: Visa Officer, Immigration, Refugees and Citizenship Canada (IRCC)',
            body_style,
        )
    )
    elements.append(
        Paragraph(
            f'This letter confirms that <b>{visa_req.full_name}</b> has registered with '
            f'<b>GhanaFest Saskatchewan Event Productions Inc.</b> to attend '
            f'<b>GhanaFest Saskatchewan 2027</b>, taking place August 20–22, 2027 in Regina, Saskatchewan, Canada.',
            body_style,
        )
    )

    rows = [
        ['Full Name (Passport)', visa_req.full_name],
        ['Date of Birth', str(visa_req.date_of_birth)],
        ['Passport Number', visa_req.passport_number],
        ['Nationality / Residence', f'{visa_req.nationality} / {visa_req.country_of_residence}'],
        ['Expected Travel Dates', f'{visa_req.expected_arrival_date} to {visa_req.expected_departure_date}'],
        ['Selected Package', visa_req.get_package_type_display()],
        ['Ticket Reference', visa_req.ticket_reference or (visa_req.linked_ticket_order.order_code if visa_req.linked_ticket_order else 'Included / Pending')],
    ]
    table = Table(rows, colWidths=[2.2 * inch, 4.5 * inch])
    table.setStyle(
        TableStyle(
            [
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f7f3e9')),
                ('TEXTCOLOR', (0, 0), (0, -1), green),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9.5),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d4cec0')),
                ('PADDING', (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(table)
    elements.append(Spacer(1, 0.16 * inch))

    if visa_req.package_type == 'hospitality_package':
        elements.append(
            Paragraph(
                '<b>$1,000 Hospitality Package Inclusions:</b> Official event invitation letter, '
                'Three-day festival access, VIP gospel concert ticket, Four nights of shared accommodation, '
                'Airport pickup and drop-off, Regina sightseeing tour, GhanaFest branded jersey, and Festival souvenir package.',
                body_style,
            )
        )

    elements.append(
        Paragraph(
            f'<b>Purpose of Attendance:</b> {visa_req.purpose_of_attending}',
            body_style,
        )
    )
    elements.append(
        Paragraph(
            'GhanaFest Saskatchewan Event Productions Inc. issues event invitation letters solely for attending '
            'GhanaFest Saskatchewan 2027. All visa decisions are made exclusively by Immigration, Refugees and '
            'Citizenship Canada (IRCC).',
            small_style,
        )
    )
    elements.append(Spacer(1, 0.25 * inch))
    elements.append(Paragraph('Authorized by:<br/><b>GhanaFest Saskatchewan Organizing Committee</b>', body_style))

    doc.build(elements)
    return buffer.getvalue()
