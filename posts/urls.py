"""
Таблица маршрутов приложения. 
У меня здесь 9 маршрутов — главная, курсы, студенты, журнал, ЛР1, ЛР2, 
универсальная страница результата, OLAP главная и OLAP результат.
"""

from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path("", views.home),
    path("courses/", views.index),
    path("students/", views.students_list),
    path("enrollments/", views.enrollments),

    path("lr1/", views.lr1_index),        # список запросов ЛР1
    path("lr2/", views.lr2_index),        # список запросов ЛР2
    path("olap/query/", views.olap_query), # OLAP результат
    path("olap/", views.olap_index),      # OLAP главная
    path("query/", views.run_query),      # страница результата запроса
]
