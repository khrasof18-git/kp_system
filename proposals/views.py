from datetime import datetime
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.lib import colors
from docx import Document
from docx.shared import Inches
from .models import Proposal
from django.shortcuts import render
from django.shortcuts import redirect

def format_price(value):

    return f"{value:,.0f} ₽".replace(',', ' ')


def proposal_pdf(request, proposal_id):

    proposal = Proposal.objects.get(id=proposal_id)

    pdfmetrics.registerFont(
        TTFont(
            'DejaVu',
            'proposals/fonts/DejaVuSans.ttf'
        )
    )

    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'filename="proposal.pdf"'
    )

    pdf = canvas.Canvas(response)

    pdf.drawImage(
        'proposals/static/images/logo.png',
        500,
        750,
        width=80,
        height=70,
        mask='auto'
    )

    pdf.setFont("DejaVu", 18)

    pdf.drawString(
        60,
        800,
        f"Коммерческое предложение: {proposal.title}"
    )

    current_date = datetime.now().strftime(
        '%d.%m.%Y'
    )

    pdf.setFont("DejaVu", 12)

    pdf.drawString(
        60,
        770,
        f"Номер КП: {proposal.proposal_number}"
    )

    pdf.drawString(
        60,
        745,
        f"Дата: {current_date}"
    )

    pdf.drawString(
        60,
        720,
        f"Клиент: {proposal.client_name}"
    )

    data = [
        ['Оборудование', 'Количество', 'Цена']
    ]

    for line in proposal.lines.all():

        for node in line.nodes.all():

            for equipment in node.equipments.all():

                data.append([
                    equipment.name,
                    str(equipment.quantity),
                    format_price(equipment.price)
                ])

    services_data = [
        ['Услуга', 'Количество', 'Цена']
    ]

    for service in proposal.services.all():

        services_data.append([
            service.name,
            str(service.quantity),
            format_price(service.price)
        ])

    pdf.setFont("DejaVu", 14)

    pdf.drawString(
        60,
        590,
        "Оборудование"
    )

    table = Table(data)

    table.setStyle(TableStyle([

        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),

        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),

        ('GRID', (0, 0), (-1, -1), 1, colors.black),

        ('FONTNAME', (0, 0), (-1, -1), 'DejaVu'),

        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),

    ]))

    table.wrapOn(pdf, 400, 200)

    table.drawOn(pdf, 60, 520)

    pdf.drawString(
        60,
        430,
        "Услуги"
    )

    services_table = Table(services_data)

    services_table.setStyle(TableStyle([

        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),

        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),

        ('GRID', (0, 0), (-1, -1), 1, colors.black),

        ('FONTNAME', (0, 0), (-1, -1), 'DejaVu'),

        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),

    ]))

    services_table.wrapOn(pdf, 400, 200)

    services_table.drawOn(pdf, 60, 360)

    pdf.drawString(
        60,
        260,
        f"Сумма: {format_price(proposal.calculate_total())}"
    )

    pdf.drawString(
        60,
        230,
        f"НДС 20%: {format_price(proposal.calculate_vat())}"
    )

    pdf.drawString(
        60,
        200,
        (
            f"Итого с НДС: "
            f"{format_price(proposal.calculate_total_with_vat())}"
        )
    )

    pdf.save()

    return response


def proposal_docx(request, proposal_id):

    proposal = Proposal.objects.get(
        id=proposal_id
    )

    document = Document()

    document.add_picture(
        'proposals/static/images/logo.png',
        width=Inches(1)
    )

    document.add_heading(
        f'Коммерческое предложение: '
        f'{proposal.title}',
        level=1
    )

    document.add_paragraph(
        f'Номер КП: '
        f'{proposal.proposal_number}'
    )

    document.add_paragraph(
        f'Клиент: '
        f'{proposal.client_name}'
    )

    document.add_paragraph(
        f'Сумма: '
        f'{format_price(proposal.calculate_total())}'
    )

    document.add_paragraph(
        f'НДС 20%: '
        f'{format_price(proposal.calculate_vat())}'
    )

    document.add_paragraph(
        f'Итого с НДС: '
        f'{format_price(proposal.calculate_total_with_vat())}'
    )

    document.add_heading(
        'Оборудование',
        level=2
    )

    equipment_table = document.add_table(
        rows=1,
        cols=3
    )

    equipment_table.style = 'Table Grid'

    hdr_cells = equipment_table.rows[0].cells

    hdr_cells[0].text = 'Оборудование'
    hdr_cells[1].text = 'Количество'
    hdr_cells[2].text = 'Цена'

    for line in proposal.lines.all():

        for node in line.nodes.all():

            for equipment in node.equipments.all():
                row_cells = equipment_table.add_row().cells

                row_cells[0].text = equipment.name

                row_cells[1].text = str(
                    equipment.quantity
                )

                row_cells[2].text = format_price(
                    equipment.price
                )

    document.add_heading(
        'Услуги',
        level=2
    )

    services_table = document.add_table(
        rows=1,
        cols=3
    )

    services_table.style = 'Table Grid'

    hdr_cells = services_table.rows[0].cells

    hdr_cells[0].text = 'Услуга'
    hdr_cells[1].text = 'Количество'
    hdr_cells[2].text = 'Цена'

    for service in proposal.services.all():
        row_cells = services_table.add_row().cells

        row_cells[0].text = service.name

        row_cells[1].text = str(
            service.quantity
        )

        row_cells[2].text = format_price(
            service.price
        )

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    )

    response[
        'Content-Disposition'
    ] = (
        f'attachment; '
        f'filename=proposal_{proposal.id}.docx'
    )

    document.save(response)

    return response

def proposal_list(request):

    proposals = Proposal.objects.all()

    return render(
        request,
        'proposal_list.html',
        {
            'proposals': proposals
        }
    )

def proposal_detail(request, proposal_id):

    proposal = Proposal.objects.get(
        id=proposal_id
    )

    return render(
        request,
        'proposal_detail.html',
        {
            'proposal': proposal
        }
    )
def proposal_create(request):

    if request.method == 'POST':

        proposal = Proposal.objects.create(

            proposal_number=request.POST.get(
                'proposal_number'
            ),

            title=request.POST.get(
                'title'
            ),

            client_name=request.POST.get(
                'client_name'
            ),

            status=request.POST.get(
                'status'
            )
        )

        return redirect(
            'proposal_detail',
            proposal_id=proposal.id
        )

    return render(
        request,
        'proposal_create.html'
    )