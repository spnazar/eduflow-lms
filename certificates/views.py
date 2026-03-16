from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, Http404
from django.contrib.auth.decorators import login_required
from .models import Certificate
from .pdf import generate_certificate_pdf
import uuid


@login_required
def certificate_list(request):
    certs = Certificate.objects.filter(
        enrollment__student=request.user
    ).select_related('enrollment__course', 'enrollment__course__teacher')
    return render(request, 'certificates/list.html', {'certificates': certs})


def certificate_verify(request, uid):
    try:
        cert = Certificate.objects.get(uid=uid)
    except (Certificate.DoesNotExist, ValueError):
        return render(request, 'certificates/not_found.html', status=404)
    return render(request, 'certificates/verify.html', {'certificate': cert})


@login_required
def certificate_download(request, uid):
    cert = get_object_or_404(Certificate, uid=uid)
    # Only owner can download
    if cert.student != request.user:
        raise Http404

    pdf_bytes = generate_certificate_pdf(cert)
    filename = f'certificate_{cert.uid}.pdf'

    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
