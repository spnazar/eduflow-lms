from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Certificate


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('uid_short', 'student_name', 'course_name', 'issued_at', 'download_link')
    list_filter = ('issued_at',)
    search_fields = ('enrollment__student__username', 'enrollment__course__title')
    readonly_fields = ('uid', 'issued_at')

    def uid_short(self, obj):
        return str(obj.uid)[:8] + '...'
    uid_short.short_description = 'ID'

    def student_name(self, obj):
        return obj.student.get_full_name() or obj.student.username
    student_name.short_description = 'Студент'

    def course_name(self, obj):
        return obj.course.title
    course_name.short_description = 'Курс'

    def download_link(self, obj):
        url = reverse('certificates:download', kwargs={'uid': obj.uid})
        return format_html('<a href="{}" target="_blank">📄 Скачать PDF</a>', url)
    download_link.short_description = 'PDF'
