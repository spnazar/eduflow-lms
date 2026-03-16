from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Count, Avg, Q
from .models import (
    Course, Module, Lesson, Enrollment, LessonProgress,
    Quiz, Question, Answer, QuizAttempt, Category, Review,
)
from .forms import CourseForm, LessonForm


def teacher_required(view_func):
    from functools import wraps
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f'/users/login/?next={request.path}')
        if not request.user.is_teacher:
            messages.error(request, 'Только преподаватели могут выполнять это действие.')
            return redirect('courses:list')
        return view_func(request, *args, **kwargs)
    return wrapped


def course_list(request):
    courses = Course.objects.filter(is_published=True).exclude(slug="").select_related('teacher', 'category')
    category_slug = request.GET.get('category', '')
    level = request.GET.get('level', '')
    sort = request.GET.get('sort', 'new')
    query = request.GET.get('q', '')

    if category_slug:
        courses = courses.filter(category__slug=category_slug)
    if level:
        courses = courses.filter(level=level)
    if query:
        courses = courses.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if sort == 'popular':
        courses = courses.annotate(ec=Count('enrollments')).order_by('-ec')
    elif sort == 'rated':
        courses = courses.annotate(ar=Avg('reviews__rating')).order_by('-ar')
    else:
        courses = courses.order_by('-created_at')

    categories = Category.objects.all()
    enrolled_ids = []
    if request.user.is_authenticated and request.user.is_student:
        enrolled_ids = list(request.user.enrollments.values_list('course_id', flat=True))

    return render(request, 'courses/list.html', {
        'courses': courses,
        'categories': categories,
        'enrolled_ids': enrolled_ids,
        'selected_category': category_slug,
        'selected_level': level,
        'selected_sort': sort,
        'query': query,
        'level_choices': Course.LEVEL_CHOICES,
        'total': courses.count(),
    })


def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    modules = course.modules.prefetch_related('lessons').all()
    reviews = course.reviews.filter(is_approved=True).select_related('student')
    enrollment = None
    user_review = None

    if request.user.is_authenticated and request.user.is_student:
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
        user_review = Review.objects.filter(course=course, student=request.user).first()

    # Handle review POST
    if request.method == 'POST' and request.user.is_authenticated and enrollment and not user_review:
        rating = int(request.POST.get('rating', 0))
        text = request.POST.get('text', '').strip()
        if 1 <= rating <= 5 and text:
            Review.objects.create(course=course, student=request.user, rating=rating, text=text)
            from notifications.models import notify
            notify(course.teacher, 'review',
                   f'Новый отзыв к курсу "{course.title}"',
                   f'{request.user.get_full_name() or request.user.username} оставил(а) отзыв: {rating}★',
                   course.get_absolute_url())
            messages.success(request, 'Спасибо за отзыв!')
            return redirect('courses:detail', slug=slug)

    return render(request, 'courses/detail.html', {
        'course': course,
        'modules': modules,
        'reviews': reviews,
        'enrollment': enrollment,
        'user_review': user_review,
    })


@login_required
@require_POST
def enroll_course(request, slug):
    if not request.user.is_student:
        messages.error(request, 'Только студенты могут записываться на курсы.')
        return redirect('courses:detail', slug=slug)
    course = get_object_or_404(Course, slug=slug, is_published=True)
    enrollment, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    if created:
        from notifications.models import notify
        notify(request.user, 'enroll',
               f'Вы записались на курс «{course.title}»',
               f'Преподаватель: {course.teacher.get_full_name() or course.teacher.username}',
               f'/courses/{slug}/learn/')
        notify(course.teacher, 'enroll',
               f'Новый студент в курсе «{course.title}»',
               f'{request.user.get_full_name() or request.user.username} записался на ваш курс.',
               f'/courses/{slug}/manage/')
        messages.success(request, f'Вы записались на курс «{course.title}»!')
    else:
        messages.info(request, 'Вы уже записаны на этот курс.')
    return redirect('courses:learn', slug=slug)


@login_required
def course_learn(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    modules = course.modules.prefetch_related('lessons').all()
    completed_lesson_ids = set(
        enrollment.lesson_progress.filter(completed=True).values_list('lesson_id', flat=True)
    )
    return render(request, 'courses/learn.html', {
        'course': course, 'modules': modules,
        'enrollment': enrollment, 'completed_lesson_ids': completed_lesson_ids,
    })


@login_required
def lesson_view(request, course_slug, lesson_pk):
    course = get_object_or_404(Course, slug=course_slug, is_published=True)
    lesson = get_object_or_404(Lesson, pk=lesson_pk, module__course=course)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    progress, _ = LessonProgress.objects.get_or_create(enrollment=enrollment, lesson=lesson)
    quiz = getattr(lesson, 'quiz', None)
    quiz_attempt = None
    if quiz:
        quiz_attempt = QuizAttempt.objects.filter(enrollment=enrollment, quiz=quiz).first()

    all_lessons = list(Lesson.objects.filter(module__course=course).order_by('module__order', 'order'))
    current_idx = next((i for i, l in enumerate(all_lessons) if l.pk == lesson.pk), None)
    prev_lesson = all_lessons[current_idx - 1] if current_idx and current_idx > 0 else None
    next_lesson = all_lessons[current_idx + 1] if current_idx is not None and current_idx < len(all_lessons) - 1 else None

    completed_lesson_ids = set(
        enrollment.lesson_progress.filter(completed=True).values_list('lesson_id', flat=True)
    )
    return render(request, 'courses/lesson.html', {
        'course': course, 'lesson': lesson, 'enrollment': enrollment,
        'progress': progress, 'quiz': quiz, 'quiz_attempt': quiz_attempt,
        'prev_lesson': prev_lesson, 'next_lesson': next_lesson,
        'completed_lesson_ids': completed_lesson_ids,
    })


@login_required
@require_POST
def complete_lesson(request, course_slug, lesson_pk):
    course = get_object_or_404(Course, slug=course_slug)
    lesson = get_object_or_404(Lesson, pk=lesson_pk, module__course=course)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    progress, _ = LessonProgress.objects.get_or_create(enrollment=enrollment, lesson=lesson)
    if not progress.completed:
        progress.completed = True
        progress.completed_at = timezone.now()
        progress.save()

    total = Lesson.objects.filter(module__course=course).count()
    completed = enrollment.lesson_progress.filter(completed=True).count()
    if total > 0 and completed >= total and not enrollment.completed:
        enrollment.completed = True
        enrollment.completed_at = timezone.now()
        enrollment.save()
        from certificates.models import Certificate
        Certificate.objects.get_or_create(enrollment=enrollment)
        from notifications.models import notify
        notify(request.user, 'certificate',
               f'🎓 Сертификат получен: «{course.title}»',
               'Поздравляем! Вы успешно завершили курс.',
               '/certificates/')
        messages.success(request, '🎉 Курс завершён! Сертификат доступен в профиле.')

    return JsonResponse({'success': True, 'progress': enrollment.progress_percent})


@login_required
@require_POST
def submit_quiz(request, course_slug, quiz_pk):
    course = get_object_or_404(Course, slug=course_slug)
    quiz = get_object_or_404(Quiz, pk=quiz_pk, lesson__module__course=course)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    questions = quiz.questions.prefetch_related('answers').all()
    total = questions.count()
    if total == 0:
        return JsonResponse({'error': 'Нет вопросов'}, status=400)

    correct = 0
    for question in questions:
        answer_id = request.POST.get(f'question_{question.pk}')
        if answer_id:
            try:
                if question.answers.get(pk=answer_id).is_correct:
                    correct += 1
            except Answer.DoesNotExist:
                pass

    score = int((correct / total) * 100)
    passed = score >= quiz.passing_score
    QuizAttempt.objects.create(enrollment=enrollment, quiz=quiz, score=score, passed=passed)

    from notifications.models import notify
    if passed:
        notify(request.user, 'quiz_pass',
               f'✅ Тест сдан: {quiz.title}',
               f'Результат: {score}% ({correct}/{total} верных ответов)', '')
    else:
        notify(request.user, 'quiz_fail',
               f'❌ Тест не сдан: {quiz.title}',
               f'Результат: {score}%. Нужно {quiz.passing_score}%. Попробуйте ещё раз.', '')

    return JsonResponse({'score': score, 'passed': passed, 'correct': correct,
                         'total': total, 'passing_score': quiz.passing_score})


# ── Teacher views ────────────────────────────────────────────────

@teacher_required
def teacher_dashboard(request):
    courses = request.user.courses.annotate(
        student_count=Count('enrollments'),
        review_count=Count('reviews'),
    ).order_by('-created_at')

    total_students = sum(c.student_count for c in courses)
    total_completed = Enrollment.objects.filter(course__teacher=request.user, completed=True).count()

    return render(request, 'courses/teacher_dashboard.html', {
        'courses': courses,
        'total_students': total_students,
        'total_completed': total_completed,
    })


@teacher_required
def course_analytics(request, slug):
    course = get_object_or_404(Course, slug=slug, teacher=request.user)
    enrollments = Enrollment.objects.filter(course=course).select_related('student')
    reviews = course.reviews.filter(is_approved=True).select_related('student')

    # Progress distribution
    progress_data = []
    for e in enrollments:
        progress_data.append({'student': e.student.get_full_name() or e.student.username,
                               'progress': e.progress_percent, 'completed': e.completed})

    rating_dist = {i: reviews.filter(rating=i).count() for i in range(1, 6)}

    return render(request, 'courses/analytics.html', {
        'course': course,
        'enrollments': enrollments,
        'reviews': reviews,
        'progress_data': progress_data,
        'rating_dist': rating_dist,
        'avg_rating': course.avg_rating,
        'completion_rate': int((enrollments.filter(completed=True).count() / enrollments.count() * 100)) if enrollments.count() else 0,
    })


@teacher_required
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.teacher = request.user
            course.save()
            messages.success(request, f'Курс «{course.title}» создан!')
            return redirect('courses:manage', slug=course.slug)
    else:
        form = CourseForm()
    return render(request, 'courses/course_form.html', {'form': form, 'action': 'Создать'})


@teacher_required
def course_manage(request, slug):
    course = get_object_or_404(Course, slug=slug, teacher=request.user)
    modules = course.modules.prefetch_related('lessons').all()
    return render(request, 'courses/manage.html', {'course': course, 'modules': modules})


@teacher_required
def course_edit(request, slug):
    course = get_object_or_404(Course, slug=slug, teacher=request.user)
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Курс обновлён!')
            return redirect('courses:manage', slug=course.slug)
    else:
        form = CourseForm(instance=course)
    return render(request, 'courses/course_form.html', {'form': form, 'action': 'Сохранить', 'course': course})


@teacher_required
def module_create(request, course_slug):
    course = get_object_or_404(Course, slug=course_slug, teacher=request.user)
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        if title:
            Module.objects.create(course=course, title=title, order=course.modules.count())
            messages.success(request, f'Модуль «{title}» добавлен.')
    return redirect('courses:manage', slug=course.slug)


@teacher_required
def lesson_create(request, course_slug, module_pk):
    course = get_object_or_404(Course, slug=course_slug, teacher=request.user)
    module = get_object_or_404(Module, pk=module_pk, course=course)
    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.module = module
            lesson.order = module.lessons.count()
            lesson.save()
            messages.success(request, f'Урок «{lesson.title}» добавлен.')
            return redirect('courses:manage', slug=course.slug)
    else:
        form = LessonForm()
    return render(request, 'courses/lesson_form.html', {'form': form, 'course': course, 'module': module})
