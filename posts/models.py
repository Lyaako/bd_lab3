"""
Описание таблиц БД в Django
"""

from django.db import models
import datetime
# Create your models here.

class Course(models.Model):
    course_name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    credits = models.IntegerField()
    created_at = models.DateTimeField(null=True, blank=True)
    teacher_id = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = 'courses'
        managed = False

    def __str__(self):
        return self.course_name

class Teacher(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(max_length=100, null=True, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        db_table = 'teachers'
        managed = False

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Student(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(max_length=100)
    birth_date = models.DateField(null=True, blank=True)
    enrollment_date = models.DateField(default=datetime.date.today)

    class Meta:
        db_table = 'students'
        managed = False

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class StudentCourse(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        db_column='student_id'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        db_column='course_id'
    )
    grade = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    enrollment_date = models.DateField(default=datetime.date.today)

    class Meta:
        db_table = 'student_courses'
        managed = False

    def __str__(self):
        return f"{self.student} - {self.course}"

