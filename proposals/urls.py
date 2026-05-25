from django.urls import path

from .views import (
    proposal_pdf,
    proposal_docx,
    proposal_list,
    proposal_detail,
    proposal_create
)


urlpatterns = [
    path(
        '',
        proposal_list,
        name='proposal_list'
    ),
    path(
        'create/',
        proposal_create,
        name='proposal_create'
    ),
    path(
        'proposal/<int:proposal_id>/',
        proposal_detail,
        name='proposal_detail'
    ),
    path(
        'proposal/<int:proposal_id>/pdf/',
        proposal_pdf,
        name='proposal_pdf'
    ),
    path(
        'proposal/<int:proposal_id>/docx/',
        proposal_docx,
        name='proposal_docx'
    ),
]