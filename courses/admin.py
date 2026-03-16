from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Review,
    Category, Course, Module, Lesson,
    Quiz, Question, Answer,
    Enrollment, LessonProgress, QuizAttempt,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon')
    prepopulated_fields = {'slug': ('name',)}


class ModuleInline(admin.TabularInline):
    model = Module
    extra = 1
    fields = ('title', 'order', 'description')
    ordering = ('order',)


class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 0
    readonly_fields = ('student', 'enrolled_at', 'completed', 'progress_display')
    fields = ('student', 'enrolled_at', 'completed', 'progress_display')

    def progress_display(self, obj):
        p = obj.progress_percent
        color = '#198754' if p == 100 else '#0d6efd' if p > 0 else '#6c757d'
        return format_html(
            '<div style="background:#e9ecef;border-radius:4px;width:120px">'
            '<div style="background:{};width:{}%;height:8px;border-radius:4px"></div>'
            '</div> {}%',
            color, p, p
        )
    progress_display.short_description = 'Прогресс'


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    # is_published must appear in list_display to be used in list_editable
    list_display = ('title', 'teacher', 'category', 'level_badge', 'is_published',
                    'enrolled_count', 'lessons_count', 'created_at')
    list_filter = ('is_published', 'level', 'category')
    search_fields = ('title', 'teacher__username', 'description')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at', 'enrolled_count', 'lessons_count')
    inlines = [ModuleInline, EnrollmentInline]
    list_editable = ('is_published',)

    fieldsets = (
        ('Основное', {
            'fields': ('title', 'slug', 'description', 'thumbnail')
        }),
        ('Настройки', {
            'fields': ('teacher', 'category', 'level', 'is_published')
        }),
        ('Статистика', {
            'fields': ('enrolled_count', 'lessons_count', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    def level_badge(self, obj):
        colors = {
            'beginner': '#198754',
            'intermediate': '#fd7e14',
            'advanced': '#dc3545',
        }
        color = colors.get(obj.level, '#6c757d')
        return format_html(
            '<span style="background:{};color:white;padding:2px 8px;'
            'border-radius:12px;font-size:11px">{}</span>',
            color, obj.get_level_display()
        )
    level_badge.short_description = 'Уровень'


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 4
    fields = ('text', 'is_correct')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text_short', 'quiz', 'order')
    inlines = [AnswerInline]

    def text_short(self, obj):
        return obj.text[:80]
    text_short.short_description = 'Вопрос'


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    show_change_link = True


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'lesson', 'passing_score', 'attempts_count')
    inlines = [QuestionInline]

    def attempts_count(self, obj):
        return obj.attempts.count()
    attempts_count.short_description = 'Попыток'


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'enrolled_at', 'progress_bar', 'completed')
    list_filter = ('completed', 'course')
    search_fields = ('student__username', 'course__title')
    readonly_fields = ('enrolled_at', 'completed_at')

    def progress_bar(self, obj):
        p = obj.progress_percent
        color = '#198754' if p == 100 else '#0d6efd' if p > 0 else '#6c757d'
        return format_html(
            '<div style="display:flex;align-items:center;gap:8px">'
            '<div style="background:#e9ecef;border-radius:4px;width:100px">'
            '<div style="background:{};width:{}%;height:10px;border-radius:4px"></div>'
            '</div>'
            '<span style="font-size:12px;color:{}">{} %</span>'
            '</div>',
            color, p, color, p
        )
    progress_bar.short_description = 'Прогресс'


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')
    list_filter = ('course',)
    ordering = ('course', 'order')


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'content_type', 'duration_minutes', 'order')
    list_filter = ('content_type', 'module__course')
    search_fields = ('title',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'rating_stars', 'is_approved', 'created_at')
    list_filter = ('rating', 'is_approved')
    list_editable = ('is_approved',)
    search_fields = ('student__username', 'course__title', 'text')

    def rating_stars(self, obj):
        return '★' * obj.rating + '☆' * (5 - obj.rating)
    rating_stars.short_description = 'Оценка'
