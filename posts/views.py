"""
Центральный файл проекта. 
У меня здесь вся логика работы с БД:
- ORM-запросы для курсов, студентов и журнала; 
- словарь QUERIES со всеми SQL-запросами из ЛР1 и ЛР2; 
- функция run_query которая выполняет любой запрос из словаря; 
- OLAP-функции с Roll-up через представления БД и срезами через параметризованный SQL.
"""


from django.shortcuts import render
from django.db import connection
from .models import Course, Student, StudentCourse

def home(request):
    return render(request, "home.html")

def index(request):
 courses = Course.objects.all().order_by("course_name")
 return render(request, "courses.html", {
 "courses": courses
 })

def students_list(request):
 students = Student.objects.all().order_by("last_name")
 return render(request, "students.html", {
 "students": students
 })

def enrollments(request):
 enrollments = StudentCourse.objects.select_related(
 "student",
 "course"
 ).all()
 
 return render(request, "enrollments.html", {
 "enrollments": enrollments
 })

def lr1_index(request):
    return render(request, "lr1_index.html")

def lr2_index(request):
    return render(request, "lr2_index.html")

def run_query(request):
    query_id = request.GET.get("id", "")
    title = request.GET.get("title", query_id)

    QUERIES = {
        # ЛР1 — просмотр содержимого таблиц (Задание 5)
        "lr1_all_students": "SELECT * FROM students",
        "lr1_all_courses": "SELECT * FROM courses",
        "lr1_all_enrollments": "SELECT * FROM student_courses",

        # ЛР1 — структура таблиц (Задание 6)
        "lr1_students_structure": """
            SELECT column_name AS "Столбец", data_type AS "Тип данных",
            is_nullable AS "Допускает NULL", column_default AS "Значение по умолчанию"
            FROM information_schema.columns
            WHERE table_name = 'students' ORDER BY ordinal_position
        """,
        "lr1_courses_structure": """
            SELECT column_name AS "Столбец", data_type AS "Тип данных",
            is_nullable AS "Допускает NULL", column_default AS "Значение по умолчанию"
            FROM information_schema.columns
            WHERE table_name = 'courses' ORDER BY ordinal_position
        """,

        # ЛР2 — Задание 1: простые запросы SELECT
        "lr2_all_students": "SELECT * FROM students",
        "lr2_columns_aliases": """
            SELECT first_name AS "Имя", last_name AS "Фамилия",
            email AS "Email" FROM students
        """,

        # ЛР2 — Задание 2: условия WHERE
        "lr2_where_name": "SELECT * FROM students WHERE first_name = 'Иван'",
        "lr2_where_enrollment": "SELECT * FROM students WHERE enrollment_date > '2023-01-01'",
        "lr2_where_between": """
            SELECT * FROM students WHERE birth_date
            BETWEEN '2000-01-01' AND '2001-12-31'
        """,
        "lr2_where_in": """
            SELECT * FROM students WHERE first_name IN ('Иван', 'Мария')
        """,
        "lr2_where_like": """
            SELECT * FROM students WHERE first_name LIKE 'И%'
        """,

        # ЛР2 — Задание 3: сортировка ORDER BY
        "lr2_order_lastname": "SELECT * FROM students ORDER BY last_name",
        "lr2_order_enrollment_desc": """
            SELECT * FROM students ORDER BY enrollment_date DESC
        """,

        # ЛР2 — Задание 4: LIMIT и OFFSET
        "lr2_limit": """
            SELECT * FROM students ORDER BY last_name LIMIT 2
        """,
        "lr2_offset": """
            SELECT * FROM students ORDER BY last_name LIMIT 2 OFFSET 2
        """,

        # ЛР2 — Задание 5: агрегатные функции
        "lr2_count": "SELECT COUNT(*) AS \"Всего студентов\" FROM students",
        "lr2_avg_grade": "SELECT AVG(grade) AS \"Средний балл\" FROM student_courses",
        "lr2_min_max_grade": """
            SELECT MIN(grade) AS "Мин балл",
            MAX(grade) AS "Макс балл" FROM student_courses
        """,

        # ЛР2 — Задание 6: GROUP BY и HAVING
        "lr2_group_by": """
            SELECT course_id, COUNT(*) AS "Кол-во студентов"
            FROM student_courses GROUP BY course_id
        """,
        "lr2_having": """
            SELECT course_id, COUNT(*) AS "Кол-во студентов"
            FROM student_courses GROUP BY course_id HAVING COUNT(*) > 1
        """,

        # ЛР2 — Задание 7: JOIN и подзапросы
        "lr2_inner_join": """
            SELECT s.first_name, s.last_name, c.course_name, sc.grade
            FROM students s
            INNER JOIN student_courses sc ON s.id = sc.student_id
            INNER JOIN courses c ON sc.course_id = c.id
        """,
        "lr2_left_join": """
            SELECT s.first_name, s.last_name, c.course_name, sc.grade
            FROM students s
            LEFT JOIN student_courses sc ON s.id = sc.student_id
            LEFT JOIN courses c ON sc.course_id = c.id
        """,
        "lr2_subquery": """
            SELECT * FROM students WHERE id IN (
                SELECT student_id FROM student_courses WHERE course_id = (
                    SELECT id FROM courses WHERE course_name = 'Базы данных'
                )
            )
        """,

        # ЛР2 — Задание 8: сложные запросы с множественными JOIN
        "lr3_complex_join": """
            SELECT s.first_name AS "Имя студента", s.last_name AS "Фамилия студента",
            c.course_name AS "Курс", t.first_name AS "Имя преподавателя",
            t.last_name AS "Фамилия преподавателя", sc.grade AS "Оценка"
            FROM students s
            INNER JOIN student_courses sc ON s.id = sc.student_id
            INNER JOIN courses c ON sc.course_id = c.id
            LEFT JOIN teachers t ON c.teacher_id = t.id
            ORDER BY s.last_name
        """,

        # ЛР2 — Задание 9: подзапросы
        "lr3_scalar_subquery": """
            SELECT s.first_name, s.last_name,
            (SELECT AVG(grade) FROM student_courses WHERE student_id = s.id)
            AS "Средний балл"
            FROM students s
        """,
        "lr3_subquery_having": """
            SELECT s.first_name, s.last_name, AVG(sc.grade) AS "Средний балл"
            FROM students s
            INNER JOIN student_courses sc ON s.id = sc.student_id
            GROUP BY s.id, s.first_name, s.last_name
            HAVING AVG(sc.grade) > (SELECT AVG(grade) FROM student_courses)
        """,
        "lr3_exists": """
            SELECT * FROM students s WHERE EXISTS (
                SELECT 1 FROM student_courses sc WHERE sc.student_id = s.id
            )
        """,

        # ЛР2 — Задание 10: представления VIEW
        "lr3_view_courses": "SELECT * FROM student_courses_view",
        "lr3_view_statistics": """
            SELECT * FROM student_statistics ORDER BY "Средний балл" DESC NULLS LAST
        """,
    }

    sql = QUERIES.get(query_id)
    columns = []
    rows = []

    if sql:
        with connection.cursor() as cursor:
            cursor.execute(sql)
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()

    return render(request, "query_result.html", {
        "title": title,
        "columns": columns,
        "rows": rows,
        "sql_code": sql.strip() if sql else "",
    })


def olap_index(request):
    courses = Course.objects.all().order_by("course_name")
    students = Student.objects.all().order_by("last_name")
    return render(request, "olap_index.html", {
        "courses": courses,
        "students": students,
    })


def olap_query(request):
    view = request.GET.get("view", "")
    course_id = request.GET.get("courseId")
    student_id = request.GET.get("studentId")

    OLAP_QUERIES = {
        # Roll-up запросы теперь используют представления из БД
        "rollup_course": (
            "Roll-up по курсу",
            "SELECT * FROM olap_rollup_course",
            None
        ),
        "rollup_student": (
            "Roll-up по студенту",
            "SELECT * FROM olap_rollup_student",
            None
        ),
        "rollup_year": (
            "Roll-up по году",
            "SELECT * FROM olap_rollup_year",
            None
        ),

        # Срезы параметризованы — представления не поддерживают параметры
        "slice_course": (
            "Срез по курсу",
            """
            SELECT (s.first_name || ' ' || s.last_name) AS "Студент",
            sc.grade AS "Оценка", sc.enrollment_date AS "Дата записи"
            FROM student_courses sc
            JOIN students s ON sc.student_id = s.id
            WHERE sc.course_id = %s ORDER BY sc.grade DESC
            """,
            course_id
        ),
        "slice_student": (
            "Срез по студенту",
            """
            SELECT c.course_name AS "Курс", sc.grade AS "Оценка",
            sc.enrollment_date AS "Дата записи"
            FROM student_courses sc
            JOIN courses c ON sc.course_id = c.id
            WHERE sc.student_id = %s ORDER BY c.course_name
            """,
            student_id
        ),

        # Таблица Курс × Студент тоже через представление из БД
        "cube_course_student": (
            "Таблица Курс × Студент",
            "SELECT * FROM olap_cube_course_student",
            None
        ),
    }

    title = "OLAP"
    columns = []
    rows = []

    if view in OLAP_QUERIES:
        title, sql, param = OLAP_QUERIES[view]
        with connection.cursor() as cursor:
            if param:
                cursor.execute(sql, [param])
            else:
                cursor.execute(sql)
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()

    return render(request, "query_result.html", {
        "title": title,
        "columns": columns,
        "rows": rows,
    })