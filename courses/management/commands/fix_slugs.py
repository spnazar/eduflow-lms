from django.core.management.base import BaseCommand
from django.utils.text import slugify
from courses.models import Course


class Command(BaseCommand):
    help = 'Fix empty slugs on courses'

    def handle(self, *args, **options):
        fixed = 0
        for course in Course.objects.filter(slug=''):
            base = slugify(course.title) or f'course-{course.pk}'
            slug, n = base, 1
            while Course.objects.exclude(pk=course.pk).filter(slug=slug).exists():
                slug = f'{base}-{n}'; n += 1
            course.slug = slug
            course.save(update_fields=['slug'])
            fixed += 1
            self.stdout.write(f'  Fixed: "{course.title}" → {slug}')
        self.stdout.write(self.style.SUCCESS(f'Done. Fixed {fixed} courses.'))
