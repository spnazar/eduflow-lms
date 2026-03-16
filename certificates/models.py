import uuid
from django.db import models
from courses.models import Enrollment


class Certificate(models.Model):
    uid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    enrollment = models.OneToOneField(
        Enrollment,
        on_delete=models.CASCADE,
        related_name='certificate',
        verbose_name='Запись на курс',
    )
    issued_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата выдачи')

    class Meta:
        verbose_name = 'Сертификат'
        verbose_name_plural = 'Сертификаты'

    def __str__(self):
        return f'Сертификат {self.uid} — {self.enrollment.student.username}'

    @property
    def student(self):
        return self.enrollment.student

    @property
    def course(self):
        return self.enrollment.course
