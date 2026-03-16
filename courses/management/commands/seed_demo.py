"""
Management command: python manage.py seed_demo
Populates DB with 15 courses, modules, lessons, quizzes, reviews.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from users.models import User
from courses.models import (Category, Course, Module, Lesson,
                             Quiz, Question, Answer, Enrollment,
                             LessonProgress, Review)
from certificates.models import Certificate


COURSES_DATA = [
    # (title, category_slug, level, description, what_you_learn, requirements)
    ("Django с нуля до деплоя", "programming", "beginner",
     "Полный курс по Django: от установки и первого проекта до деплоя на сервер. Изучите модели, представления, шаблоны, REST API и Docker.",
     "Создавать веб-приложения на Django\nРаботать с базами данных через ORM\nДеплоить проекты на сервер\nСтроить REST API с DRF",
     "Базовые знания Python\nЖелание учиться"),
    ("Python для начинающих", "programming", "beginner",
     "Базовый курс программирования на Python: синтаксис, структуры данных, функции и основы ООП.",
     "Писать программы на Python\nРаботать со списками, словарями\nИспользовать функции и классы\nРешать алгоритмические задачи",
     "Не требуется опыт программирования\nКомпьютер с любой ОС"),
    ("React: современный фронтенд", "programming", "intermediate",
     "Изучите React — самую популярную библиотеку для создания интерфейсов. Hooks, Context, Router, работа с API.",
     "Создавать SPA-приложения\nРаботать с хуками React\nСтроить компонентную архитектуру\nИнтегрировать с REST API",
     "JavaScript (основы)\nHTML и CSS"),
    ("UI/UX Дизайн с нуля", "design", "beginner",
     "Научитесь создавать красивые и удобные интерфейсы. Figma, принципы UX, прототипирование и дизайн-системы.",
     "Работать в Figma профессионально\nСоздавать wireframes и прототипы\nПонимать принципы UX\nСтроить дизайн-системы",
     "Компьютер с браузером\nХудожественный вкус необязателен"),
    ("Цифровой маркетинг 2025", "marketing", "beginner",
     "Полный курс по digital-маркетингу: SEO, таргетированная реклама, SMM, email-маркетинг и аналитика.",
     "Настраивать рекламные кампании\nПродвигать в соцсетях\nАнализировать трафик\nСтроить email-воронки",
     "Базовые знания интернета\nАккаунт в соцсетях"),
    ("Data Science на Python", "data", "intermediate",
     "Анализ данных с pandas, numpy, matplotlib. Машинное обучение с scikit-learn. Работа с реальными датасетами.",
     "Анализировать данные с pandas\nСтроить ML-модели\nВизуализировать с matplotlib\nРаботать в Jupyter Notebook",
     "Знание Python (базовый уровень)\nМатематика на уровне школы"),
    ("Фотография с нуля", "design", "beginner",
     "Освойте фотоискусство: экспозиция, композиция, работа со светом, обработка в Lightroom.",
     "Понимать экспозицию и диафрагму\nСтроить композицию\nРаботать со светом\nОбрабатывать фото в Lightroom",
     "Любая камера или смартфон\nЖелание творить"),
    ("Node.js и Express", "programming", "intermediate",
     "Backend-разработка на Node.js: Express, REST API, JWT-аутентификация, MongoDB, деплой.",
     "Создавать REST API на Node.js\nРаботать с MongoDB\nНастраивать JWT-аутентификацию\nДеплоить на Heroku/Railway",
     "JavaScript (средний уровень)\nПонимание HTTP"),
    ("SEO: продвижение сайтов", "marketing", "beginner",
     "Практический курс по SEO: техническая оптимизация, контент-маркетинг, ссылочное продвижение.",
     "Проводить SEO-аудит\nОптимизировать контент\nСтроить ссылочный профиль\nРаботать в Google Search Console",
     "Наличие сайта или желание создать"),
    ("Machine Learning с нуля", "data", "advanced",
     "Глубокое погружение в ML: нейронные сети, PyTorch, компьютерное зрение, NLP. От теории к практике.",
     "Строить нейронные сети\nРаботать с PyTorch\nРешать задачи классификации\nПонимать архитектуры Transformer",
     "Python (продвинутый)\nМатематический анализ и линейная алгебра"),
    ("Tailwind CSS: быстрый UI", "programming", "beginner",
     "Создавайте красивые адаптивные интерфейсы с Tailwind CSS. Компоненты, темы, анимации.",
     "Верстать с utility-first подходом\nСоздавать адаптивные макеты\nКастомизировать темы\nИспользовать компоненты",
     "HTML (базовый)\nЖелательно знание CSS"),
    ("Контент-маркетинг и SMM", "marketing", "intermediate",
     "Создание контент-стратегии, написание продающих текстов, работа с аудиторией в соцсетях.",
     "Разрабатывать контент-стратегию\nПисать вовлекающие тексты\nАнализировать аудиторию\nРасти органически",
     "Базовые навыки письма\nАккаунт в соцсетях"),
    ("PostgreSQL для разработчиков", "data", "intermediate",
     "Глубокое погружение в PostgreSQL: сложные запросы, индексы, оконные функции, оптимизация.",
     "Писать сложные SQL-запросы\nОптимизировать производительность\nРаботать с индексами\nИспользовать оконные функции",
     "Базовые знания SQL\nЛюбой язык программирования"),
    ("Основы веб-дизайна", "design", "beginner",
     "Принципы визуальной иерархии, типографика, цветовые схемы, адаптивный дизайн и создание лендингов.",
     "Применять принципы дизайна\nРаботать с типографикой\nСоздавать цветовые палитры\nДелать адаптивные страницы",
     "Нет требований — начинаем с нуля"),
    ("Docker и Kubernetes", "programming", "advanced",
     "Контейнеризация приложений с Docker, оркестрация с Kubernetes. CI/CD, микросервисная архитектура.",
     "Контейнеризировать приложения\nНастраивать Kubernetes кластер\nСтроить CI/CD пайплайны\nРаботать с микросервисами",
     "Linux (базовый)\nОпыт разработки от 1 года"),
]

MODULES_DATA = {
    "beginner": [
        ("Введение и настройка", [
            ("Добро пожаловать на курс!", "text", 5),
            ("Установка и настройка среды", "text", 15),
            ("Первый проект — запускаем!", "text", 20),
        ]),
        ("Основные концепции", [
            ("Ключевые понятия и термины", "text", 12),
            ("Практика: первые шаги", "text", 25),
            ("Разбор ошибок и решений", "text", 15),
        ]),
        ("Практический проект", [
            ("Планируем проект", "text", 10),
            ("Реализация шаг за шагом", "text", 30),
            ("Финал и следующие шаги", "text", 20),
        ]),
    ],
    "intermediate": [
        ("Углублённые концепции", [
            ("Обзор продвинутых тем", "text", 10),
            ("Паттерны и лучшие практики", "text", 25),
            ("Реальные примеры", "text", 20),
        ]),
        ("Архитектура и масштабирование", [
            ("Проектирование решения", "text", 15),
            ("Оптимизация производительности", "text", 20),
            ("Тестирование и отладка", "text", 15),
        ]),
        ("Боевой проект", [
            ("Постановка задачи", "text", 8),
            ("Полная реализация", "text", 45),
            ("Деплой и мониторинг", "text", 20),
        ]),
    ],
    "advanced": [
        ("Экспертный уровень", [
            ("Глубокое погружение", "text", 15),
            ("Нестандартные подходы", "text", 30),
            ("Решение сложных задач", "text", 25),
        ]),
        ("Промышленные практики", [
            ("Архитектурные паттерны", "text", 20),
            ("CI/CD и автоматизация", "text", 25),
            ("Code Review и стандарты", "text", 15),
        ]),
        ("Финальный проект", [
            ("Полноценное приложение", "text", 60),
            ("Оптимизация и рефакторинг", "text", 30),
            ("Презентация и выводы", "text", 15),
        ]),
    ],
}

QUIZ_DATA = [
    ("Проверка знаний", 60, [
        ("Что является главной целью данного курса?",
         ["Развлечение", "Получение профессиональных навыков", "Трата времени", "Ничего из перечисленного"], 1),
        ("Какой подход лучше всего подходит для изучения?",
         ["Пассивное чтение", "Активная практика", "Только теория", "Пропускать уроки"], 1),
        ("Что делать при возникновении ошибок?",
         ["Паниковать", "Бросить обучение", "Искать решение и разбираться", "Игнорировать"], 2),
    ]),
]

REVIEW_TEXTS = [
    (5, "Отличный курс! Материал изложен очень понятно, много практики. Рекомендую всем новичкам."),
    (5, "Преподаватель объясняет сложные вещи простым языком. Уже применяю знания на работе!"),
    (4, "Хороший курс, много полезного. Хотелось бы больше практических заданий, но в целом 👍"),
    (5, "Прошёл несколько курсов на этой платформе — этот один из лучших. Всё структурировано и понятно."),
    (4, "Материал актуальный, примеры из реальной практики. Немного не хватает задач на закрепление."),
    (5, "Просто топ! За 3 недели освоил то, что не мог понять год. Спасибо преподавателю!"),
    (3, "Курс неплохой, но местами хотелось бы более детального объяснения. В целом полезно."),
]


class Command(BaseCommand):
    help = 'Seed the database with 15 demo courses and realistic data'

    def handle(self, *args, **options):
        self.stdout.write(self.style.HTTP_INFO('🚀 Seeding EduFlow demo data...'))

        # ── Categories ───────────────────────────────────────────
        cats_raw = [
            ('Программирование', 'programming', 'bi-code-slash'),
            ('Дизайн', 'design', 'bi-palette'),
            ('Маркетинг', 'marketing', 'bi-megaphone'),
            ('Данные и аналитика', 'data', 'bi-bar-chart'),
            ('Бизнес', 'business', 'bi-briefcase'),
            ('Личная эффективность', 'productivity', 'bi-lightning'),
        ]
        cats = {}
        for name, slug, icon in cats_raw:
            c, _ = Category.objects.get_or_create(slug=slug, defaults={'name': name, 'icon': icon})
            cats[slug] = c
        self.stdout.write('  ✓ 6 категорий')

        # ── Users ────────────────────────────────────────────────
        teachers = []
        teachers_raw = [
            ('teacher1', 'Алина', 'Смирнова', 'teacher1@example.com'),
            ('teacher2', 'Максим', 'Иванов', 'teacher2@example.com'),
            ('teacher3', 'Дарья', 'Петрова', 'teacher3@example.com'),
        ]
        for uname, fn, ln, email in teachers_raw:
            u, created = User.objects.get_or_create(username=uname, defaults={
                'first_name': fn, 'last_name': ln, 'email': email,
                'role': 'teacher', 'is_staff': True,
                'bio': f'Опытный преподаватель с 5+ годами практики.',
            })
            if created:
                u.set_password('demo1234')
                u.save()
            teachers.append(u)

        students = []
        students_raw = [
            ('student1', 'Иван', 'Петров'),
            ('student2', 'Мария', 'Козлова'),
            ('student3', 'Артём', 'Новиков'),
            ('student4', 'Анна', 'Сидорова'),
            ('student5', 'Кирилл', 'Морозов'),
        ]
        for uname, fn, ln in students_raw:
            u, created = User.objects.get_or_create(username=uname, defaults={
                'first_name': fn, 'last_name': ln,
                'email': f'{uname}@example.com', 'role': 'student',
            })
            if created:
                u.set_password('demo1234')
                u.save()
            students.append(u)

        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin1234', role='teacher')
            self.stdout.write('  ✓ Superuser: admin / admin1234')

        self.stdout.write('  ✓ 3 преподавателя + 5 студентов')

        # ── Courses ──────────────────────────────────────────────
        created_courses = []
        for i, (title, cat_slug, level, desc, wyl, req) in enumerate(COURSES_DATA):
            teacher = teachers[i % len(teachers)]
            course, created = Course.objects.get_or_create(
                title=title,
                defaults={
                    'description': desc,
                    'category': cats.get(cat_slug),
                    'teacher': teacher,
                    'level': level,
                    'is_published': True,
                    'what_you_learn': wyl,
                    'requirements': req,
                }
            )
            # get_or_create with defaults skips save(), so slug may be empty
            if not course.slug:
                from django.utils.text import slugify
                base = slugify(title)
                slug, n = base, 1
                while Course.objects.exclude(pk=course.pk).filter(slug=slug).exists():
                    slug = f'{base}-{n}'; n += 1
                course.slug = slug
                course.save(update_fields=['slug'])
            created_courses.append(course)

            # Add modules and lessons
            if course.modules.count() == 0:
                mods = MODULES_DATA[level]
                for m_idx, (m_title, lessons) in enumerate(mods):
                    module = Module.objects.create(course=course, title=m_title, order=m_idx)
                    for l_idx, (l_title, l_type, duration) in enumerate(lessons):
                        lesson = Lesson.objects.create(
                            module=module, title=l_title, content_type=l_type,
                            order=l_idx, duration_minutes=duration,
                            text_content=self._lesson_content(l_title, course.title),
                        )
                        # Add quiz to first lesson of second module
                        if m_idx == 1 and l_idx == 0:
                            q_title, passing, questions = QUIZ_DATA[0]
                            quiz = Quiz.objects.create(lesson=lesson, title=q_title, passing_score=passing)
                            for q_idx, (q_text, answers, correct_idx) in enumerate(questions):
                                question = Question.objects.create(quiz=quiz, text=q_text, order=q_idx)
                                for a_idx, a_text in enumerate(answers):
                                    Answer.objects.create(question=question, text=a_text, is_correct=(a_idx == correct_idx))

        self.stdout.write(f'  ✓ {len(created_courses)} курсов с модулями, уроками и тестами')

        # ── Enrollments, Progress, Reviews ───────────────────────
        import random
        random.seed(42)

        for student in students:
            # Each student enrolls in 3-5 random courses
            sample = random.sample(created_courses, min(random.randint(3, 5), len(created_courses)))
            for course in sample:
                enr, created = Enrollment.objects.get_or_create(student=student, course=course)
                if created:
                    # Random progress
                    all_lessons = list(Lesson.objects.filter(module__course=course).order_by('module__order', 'order'))
                    pct = random.choice([0, 25, 50, 75, 100])
                    n_done = int(len(all_lessons) * pct / 100)
                    for lesson in all_lessons[:n_done]:
                        LessonProgress.objects.get_or_create(
                            enrollment=enr, lesson=lesson,
                            defaults={'completed': True, 'completed_at': timezone.now()}
                        )
                    if pct == 100:
                        enr.completed = True
                        enr.completed_at = timezone.now()
                        enr.save()
                        Certificate.objects.get_or_create(enrollment=enr)

                # Add review for completed courses
                if enr.completed and not Review.objects.filter(course=course, student=student).exists():
                    rating, text = random.choice(REVIEW_TEXTS)
                    Review.objects.create(course=course, student=student, rating=rating, text=text)

        self.stdout.write('  ✓ Записи, прогресс и отзывы студентов')

        # ── Summary ──────────────────────────────────────────────
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('✅ Demo data seeded successfully!'))
        self.stdout.write('')
        self.stdout.write('  🔑 Login credentials:')
        self.stdout.write('     Admin:      admin     / admin1234   → /admin/')
        self.stdout.write('     Teacher 1:  teacher1  / demo1234')
        self.stdout.write('     Teacher 2:  teacher2  / demo1234')
        self.stdout.write('     Student 1:  student1  / demo1234')
        self.stdout.write('     Student 2:  student2  / demo1234')
        self.stdout.write('')
        self.stdout.write(f'  📚 Courses: {Course.objects.filter(is_published=True).count()}')
        self.stdout.write(f'  👥 Students: {User.objects.filter(role="student").count()}')
        self.stdout.write(f'  📝 Enrollments: {Enrollment.objects.count()}')
        self.stdout.write(f'  ⭐ Reviews: {Review.objects.count()}')
        self.stdout.write(f'  🎓 Certificates: {Certificate.objects.count()}')

    def _lesson_content(self, lesson_title, course_title):
        return f"""# {lesson_title}

Добро пожаловать в этот урок курса «{course_title}»!

## Что мы изучим

В этом уроке вы узнаете ключевые концепции и получите практические навыки, которые сразу сможете применить в реальных проектах.

## Основная теория

Изучение любого нового навыка требует системного подхода. Начнём с основ и постепенно будем усложнять материал. Важно не просто читать, но и **практиковать** каждый шаг.

Ключевые принципы:

- Понимать, а не просто запоминать
- Практиковать на реальных примерах
- Искать решения самостоятельно
- Не бояться ошибок — они часть обучения

## Практическое задание

После изучения теоретической части обязательно выполните задание из этого урока. Это поможет закрепить материал и подготовит вас к следующей теме.

## Итоги урока

По завершении этого урока вы будете уверенно применять изученные концепции на практике. В следующем уроке мы перейдём к более продвинутым темам.

> 💡 **Совет:** Делайте заметки во время обучения. Это помогает лучше запоминать материал.
"""
