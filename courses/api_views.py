from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from .models import Course, Enrollment, Category
from .serializers import (
    CourseListSerializer, CourseDetailSerializer,
    EnrollmentSerializer, CategorySerializer,
)
from users.models import User


class IsTeacherOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.teacher == request.user


class CourseListAPIView(generics.ListAPIView):
    """GET /api/courses/ — список всех опубликованных курсов"""
    serializer_class = CourseListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Course.objects.filter(is_published=True).select_related('teacher', 'category')
        category = self.request.query_params.get('category')
        level = self.request.query_params.get('level')
        if category:
            qs = qs.filter(category__slug=category)
        if level:
            qs = qs.filter(level=level)
        return qs


class CourseDetailAPIView(generics.RetrieveAPIView):
    """GET /api/courses/<slug>/ — детали курса с модулями"""
    serializer_class = CourseDetailSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Course.objects.filter(is_published=True)
    lookup_field = 'slug'


class CategoryListAPIView(generics.ListAPIView):
    """GET /api/categories/ — список категорий"""
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    queryset = Category.objects.all()


class EnrollmentListAPIView(generics.ListAPIView):
    """GET /api/my-courses/ — курсы текущего студента"""
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Enrollment.objects.filter(
            student=self.request.user
        ).select_related('course', 'course__teacher', 'course__category')


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def api_token_auth(request):
    """POST /api/auth/token/ — получить токен"""
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(username=username, password=password)
    if not user:
        return Response({'error': 'Неверные учётные данные'}, status=status.HTTP_401_UNAUTHORIZED)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({
        'token': token.key,
        'user_id': user.pk,
        'username': user.username,
        'role': user.role,
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def api_enroll(request, slug):
    """POST /api/courses/<slug>/enroll/ — записаться на курс"""
    if not request.user.is_student:
        return Response({'error': 'Только студенты могут записываться'}, status=400)
    try:
        course = Course.objects.get(slug=slug, is_published=True)
    except Course.DoesNotExist:
        return Response({'error': 'Курс не найден'}, status=404)

    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user, course=course
    )
    return Response({
        'enrolled': True,
        'created': created,
        'course': course.title,
    })
