from django.contrib import admin

from django.utils.html import format_html
from django.urls import reverse

from .models import (
    Proposal,
    Line,
    Node,
    Equipment,
    Service
)

class LineInline(admin.TabularInline):
    model = Line
    extra = 1


@admin.register(Proposal)
class ProposalAdmin(admin.ModelAdmin):

    inlines = [LineInline]

    list_display = (
        'proposal_number',
        'title',
        'client_name',
        'status',
        'get_total',
        'pdf_link',
        'docx_link'
    )

    def get_total(self, obj):
        return obj.calculate_total()

    def pdf_link(self, obj):
        url = reverse(
            'proposal_pdf',
            args=[obj.id]
        )

        return format_html(
            '<a href="{}" target="_blank">Скачать PDF</a>',
            url
        )

    pdf_link.short_description = 'PDF'

    get_total.short_description = 'Total'

    def docx_link(self, obj):

        url = reverse(
            'proposal_docx',
            args=[obj.id]
        )

        return format_html(
            '<a href="{}" target="_blank">'
            'Скачать DOCX'
            '</a>',
            url
        )

    docx_link.short_description = 'DOCX'


@admin.register(Line)
class LineAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'proposal',
        'line_type',
        'quantity'
    )


@admin.register(Node)
class NodeAdmin(admin.ModelAdmin):
    list_display = (
        'node_type',
        'line',
        'productivity'
    )

@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'node',
        'price',
        'quantity'
    )

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'proposal',
        'price',
        'quantity'
    )