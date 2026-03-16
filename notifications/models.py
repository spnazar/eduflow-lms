from django.db import models
from django.conf import settings


class Notification(models.Model):
    TYPE_CHOICES = [
        ('lesson',      '📚 Новый урок'),
        ('quiz_pass',   '✅ Тест сдан'),
        ('quiz_fail',   '❌ Тест не сдан'),
        ('certificate', '🎓 Сертификат'),
        ('enroll',      '🎉 Запись на курс'),
        ('review',      '⭐ Новый отзыв'),
        ('system',      '🔔 Системное'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    notif_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='system')
    title = models.CharField(max_length=200)
    message = models.TextField(blank=True)
    link = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Уведомление'
        verbose_name_plural = 'Уведомления'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username}: {self.title}'


def notify(user, notif_type, title, message='', link=''):
    """Helper to create a notification."""
    Notification.objects.create(
        user=user,
        notif_type=notif_type,
        title=title,
        message=message,
        link=link,
    )
