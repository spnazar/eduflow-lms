from django import forms
from .models import Course, Lesson


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ('title', 'description', 'category', 'level', 'thumbnail',
                  'what_you_learn', 'requirements', 'is_published')
        widgets = {
            'description':    forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'what_you_learn': forms.Textarea(attrs={'rows': 4, 'class': 'form-control',
                                                     'placeholder': 'Каждый пункт с новой строки'}),
            'requirements':   forms.Textarea(attrs={'rows': 3, 'class': 'form-control',
                                                     'placeholder': 'Каждый пункт с новой строки'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name not in ('description', 'what_you_learn', 'requirements', 'is_published'):
                field.widget.attrs.update({'class': 'form-control'})


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ('title', 'content_type', 'text_content', 'video_url', 'duration_minutes')
        widgets = {
            'text_content': forms.Textarea(attrs={'rows': 8, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name not in ('text_content',):
                field.widget.attrs.update({'class': 'form-control'})


# Legacy aliases (used in imports)
ModuleFormSet = None
QuestionFormSet = None
