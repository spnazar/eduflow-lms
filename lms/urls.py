from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render

admin.site.site_header = "EduFlow — Панель администратора"
admin.site.site_title = "EduFlow LMS"
admin.site.index_title = "Управление платформой"


def home_view(request):
    from courses.models import Course, Category
    from django.db.models import Avg
    featured = Course.objects.filter(is_published=True).exclude(slug="").order_by('-created_at')[:6]
    categories = Category.objects.all()
    total_courses = Course.objects.filter(is_published=True).count()
    features = [
        ('bi-play-circle', 'Видео и текст', 'Уроки в форматах видео и текста'),
        ('bi-patch-check', 'Тесты', 'Проверка знаний с мгновенным результатом'),
        ('bi-award', 'PDF-сертификаты', 'Красивый сертификат по окончании курса'),
        ('bi-star', 'Отзывы', 'Система рейтингов и честных отзывов'),
        ('bi-bell', 'Уведомления', 'Всегда в курсе новых уроков и результатов'),
        ('bi-bar-chart', 'Аналитика', 'Детальная статистика для преподавателей'),
    ]
    return render(request, 'lms/index.html', {
        'featured': featured,
        'categories': categories,
        'total_courses': total_courses,
        'features': features,
    })


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('users/', include('users.urls', namespace='users')),
    path('courses/', include('courses.urls', namespace='courses')),
    path('certificates/', include('certificates.urls', namespace='certificates')),
    path('notifications/', include('notifications.urls', namespace='notifications')),
    path('api/', include('courses.api_urls', namespace='api')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
