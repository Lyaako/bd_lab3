"""
Регистрация моделей в Django-админке. 
У меня зарегистрированы Course, Student, StudentCourse — их можно просматривать и редактировать через /admin/.
"""

from django.contrib import admin
from .models import Course, Student, StudentCourse, Teacher

admin.site.register(Teacher)
admin.site.register(Course)
admin.site.register(Student)
admin.site.register(StudentCourse)