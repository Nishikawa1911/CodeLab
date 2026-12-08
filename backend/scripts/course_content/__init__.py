"""Курстар каталогының мазмұны (теория, тапсырмалар, тесттер).

Әр модульде `COURSE` сөздігі бар. Оны `scripts/seed_language_courses.py`
дерекқорға жазады. Тапсырмадағы `solution` өрісі — оқытушыға арналған
эталон шешім: ол дерекқорға сақталмайды, тек `tests/test_course_content.py`
тесттердің дұрыстығын тексеру үшін қолданады.
"""
from scripts.course_content import algorithms, cpp, csharp, java, javascript

ALL_COURSES = [javascript.COURSE, cpp.COURSE, csharp.COURSE, java.COURSE, algorithms.COURSE]
