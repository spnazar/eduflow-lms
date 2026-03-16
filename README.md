# 🎓 EduFlow LMS

Полнофункциональная платформа онлайн-обучения, разработанная на **Django 4.2** как портфолио-проект.

---

## 🚀 Технологии

| Слой | Технологии |
|------|-----------|
| Backend | Django 4.2, Python 3.12 |
| REST API | Django REST Framework |
| PDF | ReportLab |
| Frontend | Bootstrap 5, Bootstrap Icons |
| База данных | SQLite (dev) / PostgreSQL (prod) |
| Деплой | Docker, docker-compose, Gunicorn, WhiteNoise |

---

## ✨ Функционал

### Пользователи
- Регистрация с выбором роли: **Студент** или **Преподаватель**
- Аутентификация, профиль с аватаром
- Кастомный `AbstractUser` с полем `role`

### Курсы (Преподаватель)
- Создание и редактирование курсов с обложкой
- Добавление **модулей** и **уроков** (текст/видео)
- Дашборд с аналитикой (студентов, уроков, модулей)
- Управление публикацией курсов

### Обучение (Студент)
- Запись на курсы
- Интерактивный плеер уроков с прогрессом
- **Отслеживание прогресса** в реальном времени (AJAX)
- Автоматическое определение следующего урока

### Тесты
- Тест привязан к уроку
- Несколько вариантов ответа
- Проходной балл (настраивается)
- Мгновенный результат без перезагрузки
- Повторная попытка при неудаче

### PDF-сертификаты
- Автоматически выдаётся при 100% прогресса
- Красивый дизайн (золотая рамка, имя, курс, дата)
- Публичная верификация по уникальному UUID
- Скачивание в один клик

### Django Admin
- Кастомизированные `list_display` с HTML-бейджами
- Прогресс-бар студентов прямо в списке
- Инлайн-редактирование модулей, вопросов, ответов
- Быстрое переключение `is_published` из списка курсов

### REST API
```
POST /api/auth/token/          — получить токен
GET  /api/courses/             — список курсов
GET  /api/courses/<slug>/      — детали курса + модули
POST /api/courses/<slug>/enroll/ — записаться
GET  /api/categories/          — категории
GET  /api/my-courses/          — мои курсы (авториз.)
```

---

## ⚡ Быстрый старт

### Вариант 1: Локально (Windows / Mac / Linux)

```bash
# 1. Клонировать репозиторий
git clone https://github.com/yourusername/eduflow-lms
cd eduflow-lms

# 2. Создать виртуальное окружение
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Настроить переменные окружения
cp .env.example .env            # Linux/Mac
copy .env.example .env          # Windows

# 5. Применить миграции
python manage.py migrate

# 6. Загрузить демо-данные
python manage.py seed_demo

# 7. Запустить сервер
python manage.py runserver
```

> **Проблема с Pillow на Windows?**
> Убедитесь что используете Python 3.10–3.12 (64-bit).
> Затем: `pip install --upgrade pip` и снова `pip install -r requirements.txt`
>
> **Проблема с psycopg2?** — Не нужен для локальной разработки!
> Проект использует SQLite по умолчанию. psycopg2 нужен только для
> PostgreSQL в продакшне (Docker). Он уже вынесен в `requirements-prod.txt`.

Откройте http://127.0.0.1:8000

### Вариант 2: Docker

```bash
cp .env.example .env
docker-compose up --build
```

---

## 🔑 Демо-аккаунты

| Роль | Логин | Пароль | URL |
|------|-------|--------|-----|
| Администратор | `admin` | `admin1234` | `/admin/` |
| Преподаватель | `teacher1` | `demo1234` | `/courses/teacher/` |
| Студент | `student1` | `demo1234` | `/courses/` |

---

## 🏗 Архитектура проекта

```
eduflow-lms/
├── lms/                    # Главный пакет проекта
│   ├── settings.py         # Настройки Django
│   ├── urls.py             # Корневые URL
│   └── wsgi.py
├── users/                  # Приложение пользователей
│   ├── models.py           # Кастомный AbstractUser
│   ├── views.py            # Регистрация, логин, профиль
│   └── admin.py            # Кастомный UserAdmin
├── courses/                # Основное приложение
│   ├── models.py           # Course, Module, Lesson, Quiz, Enrollment...
│   ├── views.py            # Все основные представления
│   ├── admin.py            # Кастомный Admin с бейджами и прогресс-барами
│   ├── serializers.py      # DRF сериализаторы
│   ├── api_views.py        # REST API views
│   ├── api_urls.py         # API маршруты
│   └── management/
│       └── commands/
│           └── seed_demo.py # Демо-данные
├── certificates/           # Сертификаты
│   ├── models.py           # Certificate (UUID)
│   ├── pdf.py              # ReportLab генератор PDF
│   ├── views.py            # Список, скачивание, верификация
│   └── admin.py
├── templates/              # Базовые шаблоны
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

---

## 🗂 Ключевые концепции Django

| Концепция | Где реализовано |
|-----------|----------------|
| `AbstractUser` + кастомная роль | `users/models.py` |
| `ForeignKey`, `OneToOneField`, `ManyToMany` | `courses/models.py` |
| Пермишены (учитель vs студент) | `courses/views.py` — `teacher_required` |
| AJAX без перезагрузки | `lesson.html` + `complete_lesson`, `submit_quiz` |
| Кастомный Admin с HTML | `courses/admin.py`, `users/admin.py` |
| REST API + Token Auth | `courses/api_views.py` |
| PDF генерация | `certificates/pdf.py` |
| `auto_now_add`, `unique_together` | `courses/models.py` |
| Management command | `seed_demo.py` |

---

## 📱 Скриншоты

- **Главная** — Hero-секция, статистика, фичи
- **Каталог курсов** — фильтры по категории и уровню, поиск
- **Страница курса** — программа, запись
- **Обучение** — боковое меню, прогресс-бар, AJAX
- **Урок с тестом** — вопросы, мгновенный результат
- **Сертификат** — золотое оформление, QR-верификация

---

## 🌟 Идеи для расширения

- [ ] Система рейтингов и отзывов
- [ ] Уведомления (Django Channels / email)
- [ ] Платные курсы (Stripe)
- [ ] Мобильное приложение (React Native + REST API)
- [ ] Видеохостинг (AWS S3 + CloudFront)

---

*Проект создан как портфолио-демонстрация навыков Django.*
