"""
Курстар каталогын кеңейту: қосымша курстар, сабақтар және
студенттің деңгейіне сай күрделірек тапсырмалар қосады.

Іске қосу:
    python -m scripts.seed_more_courses

Скрипт идемпотентті: әр курс/сабақ/тапсырма тек атауы бойынша
бұрын жоқ болса ғана қосылады, сондықтан қайта іске қосу қауіпсіз.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.core.database import SessionLocal
from app.models.course import Course
from app.models.enums import CourseLevel, ProgrammingLanguage, TaskDifficulty
from app.models.lesson import Lesson
from app.models.task import Task, TaskTest
from app.models.user import User


def get_or_create_course(db, **kwargs):
    existing = db.query(Course).filter(Course.title == kwargs["title"]).first()
    if existing:
        return existing, False
    course = Course(**kwargs)
    db.add(course)
    db.commit()
    db.refresh(course)
    return course, True


def get_or_create_lesson(db, course, **kwargs):
    existing = (
        db.query(Lesson)
        .filter(Lesson.course_id == course.id, Lesson.title == kwargs["title"])
        .first()
    )
    if existing:
        return existing, False
    lesson = Lesson(course_id=course.id, **kwargs)
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return lesson, True


def add_task(db, lesson, teacher, title, description, difficulty, points, hint, starter_code, tests):
    existing = db.query(Task).filter(Task.lesson_id == lesson.id, Task.title == title).first()
    if existing:
        return existing
    task = Task(
        lesson_id=lesson.id,
        created_by_id=teacher.id,
        title=title,
        description=description,
        difficulty=difficulty,
        points=points,
        hint=hint,
        starter_code=starter_code,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    db.add_all(
        [
            TaskTest(task_id=task.id, input=inp, expected_output=out, is_hidden=hidden)
            for inp, out, hidden in tests
        ]
    )
    db.commit()
    return task


def py(code: str) -> dict:
    return {"python": code}


def js(code: str) -> dict:
    return {"javascript": code}


def run() -> None:
    db = SessionLocal()
    try:
        teacher = db.query(User).filter(User.email == "teacher@edu.kz").first()
        if teacher is None:
            print("Алдымен негізгі демо деректерді қосыңыз: python -m scripts.seed_data")
            return

        # ------------------------------------------------------------------
        # 1. "Python негіздері" курсына қосымша сабақтар мен күрделірек
        #    тапсырмалар қосу (бұрын тек 1 сабақ, 1 оңай тапсырма болды)
        # ------------------------------------------------------------------
        py_course = db.query(Course).filter(Course.title == "Python негіздері").first()

        lesson1 = db.query(Lesson).filter(Lesson.course_id == py_course.id, Lesson.order == 1).first()
        add_task(
            db, lesson1, teacher,
            "Ең үлкен ортақ бөлгіш (GCD)",
            "Евклид алгоритмі арқылы екі натурал санның ең үлкен ортақ бөлгішін (ЕҮОБ) табатын `solve(a, b)` функциясын жазыңыз.",
            TaskDifficulty.MEDIUM, 15,
            "Евклид алгоритмі: gcd(a, b) = gcd(b, a % b), ал b == 0 болғанда нәтиже — a.",
            py("def solve(a, b):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve(48, 18)", "6", False), ("solve(17, 5)", "1", False), ("solve(100, 75)", "25", True)],
        )
        add_task(
            db, lesson1, teacher,
            "Жай сан тексеру",
            "Берілген натурал санның жай сан (простое число) екенін тексеретін `solve(n)` функциясын жазыңыз. Нәтиже — True немесе False.",
            TaskDifficulty.MEDIUM, 15,
            "Санды 2-ден бастап оның квадрат түбіріне дейінгі сандарға бөлуге тырысыңыз.",
            py("def solve(n):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve(29)", "True", False), ("solve(1)", "False", False), ("solve(15)", "False", True)],
        )

        lesson2, _ = get_or_create_lesson(
            db, py_course,
            title="Циклдар және тізімдермен жұмыс",
            description="for/while циклдары, тізім (list) әдістері, тізімді аралау",
            theory_content="# Циклдар және тізімдер\n\nPython-да `for` циклі кез келген итерацияланатын нысан (тізім, жол, range) бойынша жүреді...",
            order=2, duration_minutes=60,
        )
        add_task(
            db, lesson2, teacher, "Тізімдегі ең үлкен элемент",
            "Сандар тізімінен ең үлкен мәнді қайтаратын `solve(lst)` функциясын жазыңыз (кірістірілген `max()` функциясын қолдануға болады).",
            TaskDifficulty.EASY, 10, "Python-дың кірістірілген max() функциясын қолданыңыз.",
            py("def solve(lst):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([3, 7, 2, 9, 4])", "9", False), ("solve([-5, -1, -10])", "-1", True)],
        )
        add_task(
            db, lesson2, teacher, "Тізімді кері ретпен шығару",
            "Берілген тізімді кері ретпен үтірмен бөлінген жол түрінде қайтаратын `solve(lst)` функциясын жазыңыз. Мысалы, [1,2,3] үшін нәтиже — \"3,2,1\".",
            TaskDifficulty.EASY, 10, "Срез `lst[::-1]` тізімді кері аударады, одан кейін `\",\".join(...)` қолданыңыз.",
            py("def solve(lst):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([1, 2, 3, 4])", "4,3,2,1", False), ("solve([5])", "5", True)],
        )
        add_task(
            db, lesson2, teacher, "Жұп сандардың қосындысы",
            "Тізімдегі тек жұп сандардың қосындысын қайтаратын `solve(lst)` функциясын жазыңыз.",
            TaskDifficulty.MEDIUM, 15, "Модуль операторы `%` арқылы санның жұп-тақтығын тексеруге болады.",
            py("def solve(lst):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([1, 2, 3, 4, 5, 6])", "12", False), ("solve([1, 3, 5])", "0", True)],
        )
        add_task(
            db, lesson2, teacher, "Фибоначчи саны (итеративті)",
            "n-ші Фибоначчи санын итеративті (циклмен, рекурсиясыз) есептейтін `solve(n)` функциясын жазыңыз. Нөмірлеу 0-ден басталады: F(0)=0, F(1)=1.",
            TaskDifficulty.MEDIUM, 15, "Екі айнымалыны (a, b) сақтап, циклде a, b = b, a + b деп жаңартыңыз.",
            py("def solve(n):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve(10)", "55", False), ("solve(1)", "1", True)],
        )
        add_task(
            db, lesson2, teacher, "Жай сандар елегі (Решето Эратосфена)",
            "Эратосфен елегі алгоритмі арқылы n-ге дейінгі (қоса алғанда) барлық жай сандарды үтірмен бөлінген жол түрінде қайтаратын `solve(n)` функциясын жазыңыз.",
            TaskDifficulty.HARD, 25, "Алдымен барлық санды «жай» деп белгілеп, әр жай санның еселіктерін «жай емес» деп өшіріп шығыңыз.",
            py("def solve(n):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve(30)", "2,3,5,7,11,13,17,19,23,29", False), ("solve(10)", "2,3,5,7", True)],
        )

        lesson3, _ = get_or_create_lesson(
            db, py_course,
            title="Жолдармен (string) жұмыс",
            description="Жолдарды өңдеу, срездер, жолдық әдістер",
            theory_content="# Жолдармен жұмыс\n\nPython-да жол (string) — өзгермейтін (immutable) тізбек...",
            order=3, duration_minutes=50,
        )
        add_task(
            db, lesson3, teacher, "Палиндром тексеру",
            "Берілген жолдың палиндром (екі жағынан бірдей оқылатын сөз) екенін тексеретін `solve(s)` функциясын жазыңыз (регистрді елемеу керек).",
            TaskDifficulty.EASY, 10, "`s.lower()` арқылы кіші әріпке түрлендіріп, `s == s[::-1]` салыстырыңыз.",
            py("def solve(s):\n    # Кодты осында жазыңыз\n    pass"),
            [('solve("Анна")', "True", False), ('solve("Hello")', "False", True)],
        )
        add_task(
            db, lesson3, teacher, "Анаграмма тексеру",
            "Екі жолдың бір-бірінің анаграммасы (бірдей әріптерден тұратынын, тек ретпен ауыстырылған) екенін тексеретін `solve(a, b)` функциясын жазыңыз.",
            TaskDifficulty.MEDIUM, 15, "Екі жолды да кіші әріпке түрлендіріп, `sorted()` арқылы салыстырыңыз.",
            py("def solve(a, b):\n    # Кодты осында жазыңыз\n    pass"),
            [('solve("listen", "silent")', "True", False), ('solve("abc", "abd")', "False", True)],
        )
        add_task(
            db, lesson3, teacher, "Сөздердің бірінші әрпін үлкейту",
            "Жолдағы әр сөздің бірінші әрпін үлкейтіп қайтаратын `solve(s)` функциясын жазыңыз. Мысалы, \"python programming is fun\" → \"Python Programming Is Fun\".",
            TaskDifficulty.MEDIUM, 15, "`str.split()` арқылы сөздерге бөліп, әрқайсысына `.capitalize()` қолданып, `\" \".join(...)` арқылы қайта біріктіріңіз.",
            py("def solve(s):\n    # Кодты осында жазыңыз\n    pass"),
            [('solve("python programming is fun")', "Python Programming Is Fun", False)],
        )

        lesson4, _ = get_or_create_lesson(
            db, py_course,
            title="Сөздіктер мен жиындар (dict, set)",
            description="Сөздік (dict) және жиын (set) деректер типтерімен жұмыс",
            theory_content="# Сөздіктер мен жиындар\n\nСөздік — кілт-мән жұптарынан тұратын деректер құрылымы...",
            order=4, duration_minutes=55,
        )
        add_task(
            db, lesson4, teacher, "Екі тізімнің ортақ элементтері",
            "Екі тізімде де кездесетін элементтерді сұрыпталған, үтірмен бөлінген жол түрінде қайтаратын `solve(a, b)` функциясын жазыңыз.",
            TaskDifficulty.EASY, 10, "`set(a) & set(b)` екі жиынның қиылысуын (ортақ бөлігін) табады.",
            py("def solve(a, b):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([1, 2, 3, 4], [3, 4, 5, 6])", "3,4", False)],
        )
        add_task(
            db, lesson4, teacher, "Ең жиі кездесетін элемент",
            "Тізімде ең жиі қайталанатын элементті қайтаратын `solve(lst)` функциясын жазыңыз.",
            TaskDifficulty.MEDIUM, 15, "`collections.Counter` немесе қарапайым сөздік арқылы әр элементтің қайталану санын есептеңіз.",
            py("def solve(lst):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([1, 3, 2, 3, 3, 2])", "3", False)],
        )
        add_task(
            db, lesson4, teacher, "Сөздікті мәні бойынша сұрыптау",
            "Сөздікті мәндері бойынша өсу ретімен сұрыптап, \"кілт:мән\" түрінде үтірмен біріктіріп қайтаратын `solve(d)` функциясын жазыңыз.",
            TaskDifficulty.HARD, 25, "`sorted(d.items(), key=lambda kv: kv[1])` сөздік элементтерін мән бойынша сұрыптайды.",
            py("def solve(d):\n    # Кодты осында жазыңыз\n    pass"),
            [('solve({"a": 3, "b": 1, "c": 2})', "b:1,c:2,a:3", False)],
        )

        lesson5, _ = get_or_create_lesson(
            db, py_course,
            title="Рекурсия негіздері",
            description="Рекурсивті функциялар, факториал, Фибоначчи, мемоизация",
            theory_content="# Рекурсия\n\nРекурсия — функцияның өзін-өзі шақыруы...",
            order=5, duration_minutes=55,
        )
        add_task(
            db, lesson5, teacher, "Факториал (рекурсивті)",
            "n санының факториалын (n!) рекурсивті тәсілмен есептейтін `solve(n)` функциясын жазыңыз.",
            TaskDifficulty.EASY, 10, "Базалық жағдай: solve(0) == 1 немесе solve(1) == 1. Басқа жағдайда: n * solve(n-1).",
            py("def solve(n):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve(5)", "120", False), ("solve(0)", "1", True)],
        )
        add_task(
            db, lesson5, teacher, "Фибоначчи (мемоизациямен)",
            "n-ші Фибоначчи санын мемоизация (нәтижелерді кэштеу) қолдана отырып, тиімді рекурсивті тәсілмен есептейтін `solve(n)` функциясын жазыңыз.",
            TaskDifficulty.HARD, 25, "Сөздікті (dict) кэш ретінде қолданып, бұрын есептелген мәндерді қайта есептемеңіз.",
            py("def solve(n, memo=None):\n    if memo is None:\n        memo = {}\n    # Кодты осында жазыңыз\n    pass"),
            [("solve(20)", "6765", False), ("solve(30)", "832040", True)],
        )

        # ------------------------------------------------------------------
        # 2. Жаңа курс: "Алгоритмдер және деректер құрылымдары" (Python)
        # ------------------------------------------------------------------
        algo_course, created = get_or_create_course(
            db,
            title="Алгоритмдер және деректер құрылымдары",
            description="Сұрыптау мен іздеу алгоритмдері, стек, кезек және олардың қолданылуы",
            category="Алгоритмдер",
            icon="🧮",
            cover_color="from-purple-500 to-fuchsia-600",
            level=CourseLevel.INTERMEDIATE,
            language=ProgrammingLanguage.PYTHON,
            duration_weeks=6,
            rating=4.7,
            teacher_id=teacher.id,
        )

        algo_l1, _ = get_or_create_lesson(
            db, algo_course,
            title="Сұрыптау алгоритмдері",
            description="Көпіршік, енгізу арқылы және жылдам сұрыптау (bubble, insertion, quicksort)",
            theory_content="# Сұрыптау алгоритмдері\n\nСұрыптау — деректерді белгілі бір ретпен орналастыру процесі...",
            order=1, duration_minutes=60,
        )
        add_task(
            db, algo_l1, teacher, "Көпіршік сұрыптау (bubble sort)",
            "Көпіршік сұрыптау алгоритмі арқылы тізімді өсу ретімен сұрыптап, үтірмен бөлінген жол түрінде қайтаратын `solve(lst)` функциясын жазыңыз.",
            TaskDifficulty.EASY, 15, "Көршілес элементтерді салыстырып, керек болса орындарын ауыстырып, бұны тізім толық сұрыпталғанша қайталаңыз.",
            py("def solve(lst):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([5, 2, 9, 1, 5, 6])", "1,2,5,5,6,9", False)],
        )
        add_task(
            db, algo_l1, teacher, "Енгізу арқылы сұрыптау (insertion sort)",
            "Енгізу арқылы сұрыптау алгоритмін іске асыратын `solve(lst)` функциясын жазыңыз, нәтижені үтірмен бөлінген жол түрінде қайтарыңыз.",
            TaskDifficulty.MEDIUM, 20, "Әр келесі элементті сұрыпталған бөліктің ішінде дұрыс орнына қойыңыз.",
            py("def solve(lst):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([8, 4, 23, 42, 16, 15])", "4,8,15,16,23,42", False)],
        )
        add_task(
            db, algo_l1, teacher, "Жылдам сұрыптау (quicksort)",
            "«Бөл де билеле» (divide and conquer) принципіне негізделген жылдам сұрыптау (quicksort) алгоритмін рекурсивті түрде іске асыратын `solve(lst)` функциясын жазыңыз, нәтижені үтірмен бөлінген жол түрінде қайтарыңыз.",
            TaskDifficulty.HARD, 25, "Тірек элементті (pivot) таңдап, тізімді одан кіші, тең және үлкен үш бөлікке бөліп, әр бөлікті рекурсивті сұрыптаңыз.",
            py("def solve(lst):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([10, 7, 8, 9, 1, 5])", "1,5,7,8,9,10", False)],
        )

        algo_l2, _ = get_or_create_lesson(
            db, algo_course,
            title="Іздеу алгоритмдері",
            description="Сызықтық және бинарлық іздеу, екі меңзер әдісі",
            theory_content="# Іздеу алгоритмдері\n\nІздеу — берілген мәннің деректер жиынында бар-жоғын және орнын анықтау...",
            order=2, duration_minutes=50,
        )
        add_task(
            db, algo_l2, teacher, "Сызықтық іздеу",
            "Тізімнен берілген мәннің индексін сызықтық іздеу арқылы табатын `solve(lst, target)` функциясын жазыңыз. Табылмаса -1 қайтарыңыз.",
            TaskDifficulty.EASY, 10, "Тізімді бастан-аяқ аралап, әр элементті target-пен салыстырыңыз.",
            py("def solve(lst, target):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([4, 2, 7, 1, 9], 7)", "2", False), ("solve([4, 2, 7, 1, 9], 100)", "-1", True)],
        )
        add_task(
            db, algo_l2, teacher, "Бинарлық іздеу",
            "Сұрыпталған тізімнен берілген мәннің индексін бинарлық іздеу (binary search) арқылы табатын `solve(lst, target)` функциясын жазыңыз. Табылмаса -1 қайтарыңыз.",
            TaskDifficulty.MEDIUM, 20, "Тізімнің ортаңғы элементімен салыстырып, іздеу аумағын әр қадамда екі есе қысқартыңыз.",
            py("def solve(lst, target):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([1, 3, 5, 7, 9, 11, 13], 9)", "4", False), ("solve([1, 3, 5, 7, 9, 11, 13], 4)", "-1", True)],
        )
        add_task(
            db, algo_l2, teacher, "Екі меңзер әдісі: қосындысы берілгенге тең жұптар саны",
            "Тізімнен қосындысы target-ке тең болатын элемент жұптарының санын табатын `solve(lst, target)` функциясын жазыңыз.",
            TaskDifficulty.HARD, 25, "Әр элемент үшін оған жету үшін керек жұбы (target - элемент) бұрын кездескенін `set` арқылы тексеріңіз.",
            py("def solve(lst, target):\n    # Кодты осында жазыңыз\n    pass"),
            [("solve([2, 7, 11, 15, 1, 8], 9)", "2", False)],
        )

        algo_l3, _ = get_or_create_lesson(
            db, algo_course,
            title="Стек және кезек",
            description="Стек (LIFO) пен кезек (FIFO) деректер құрылымдары, олардың қолданылуы",
            theory_content="# Стек және кезек\n\nСтек (stack) — «соңғы кірген бірінші шығады» (LIFO) принципімен жұмыс істейтін құрылым...",
            order=3, duration_minutes=55,
        )
        add_task(
            db, algo_l3, teacher, "Жақшалардың теңгерімділігін тексеру",
            "Жолдағы (){}[] жақшаларының дұрыс ашылып-жабылғанын (теңгерімді екенін) стек арқылы тексеретін `solve(s)` функциясын жазыңыз.",
            TaskDifficulty.MEDIUM, 20, "Ашылатын жақшаны стекке салыңыз, жабылатын жақша кезінде стектің үстіндегі элементпен сәйкестігін тексеріңіз.",
            py("def solve(s):\n    # Кодты осында жазыңыз\n    pass"),
            [('solve("(a[b]{c})")', "True", False), ('solve("(a[b)]")', "False", True)],
        )
        add_task(
            db, algo_l3, teacher, "Өрнекті есептеу (кері поляк жазуы, RPN)",
            "Кері поляк жазуындағы (Reverse Polish Notation) арифметикалық өрнекті стек арқылы есептейтін `solve(tokens)` функциясын жазыңыз. `tokens` — сандар мен +,-,*,/ операторларынан тұратын жолдар тізімі.",
            TaskDifficulty.HARD, 25, "Сандарды стекке салыңыз, операторды көргенде стектен екі санды алып, амалды орындап, нәтижені қайта стекке салыңыз.",
            py("def solve(tokens):\n    # Кодты осында жазыңыз\n    pass"),
            [('solve(["2", "1", "+", "3", "*"])', "9", False)],
        )

        # ------------------------------------------------------------------
        # 3. Жаңа курс: "ООП негіздері" (Python)
        # ------------------------------------------------------------------
        oop_course, _ = get_or_create_course(
            db,
            title="ООП негіздері (Python)",
            description="Кластар, объекттер, мұрагерлік, полиморфизм және инкапсуляция",
            category="ООП",
            icon="🏛️",
            cover_color="from-emerald-500 to-teal-600",
            level=CourseLevel.INTERMEDIATE,
            language=ProgrammingLanguage.PYTHON,
            duration_weeks=5,
            rating=4.6,
            teacher_id=teacher.id,
        )

        oop_l1, _ = get_or_create_lesson(
            db, oop_course,
            title="Кластар мен объекттер",
            description="Класс анықтау, __init__ конструкторы, әдістер мен атрибуттар",
            theory_content="# Кластар мен объекттер\n\nКласс — объекттердің «сызбасы» (blueprint)...",
            order=1, duration_minutes=50,
        )
        add_task(
            db, oop_l1, teacher, "Тіктөртбұрыш класы",
            "Ені мен биіктігін қабылдайтын `Rectangle` класын жазыңыз, оның `area()` (аудан) және `perimeter()` (периметр) әдістері болуы керек. `solve(w, h)` функциясы \"аудан,периметр\" форматында жол қайтарсын.",
            TaskDifficulty.EASY, 15, "`__init__(self, w, h)` ішінде `self.w` мен `self.h`-ты сақтаңыз, `area` мен `perimeter` формулаларын қолданыңыз.",
            py("class Rectangle:\n    def __init__(self, w, h):\n        # Кодты осында жазыңыз\n        pass\n\n\ndef solve(w, h):\n    r = Rectangle(w, h)\n    return f\"{r.area()},{r.perimeter()}\""),
            [("solve(4, 5)", "20,18", False)],
        )
        add_task(
            db, oop_l1, teacher, "Банктік шот класы",
            "`BankAccount` класын жазыңыз: `deposit(amount)` балансты арттырады, `withdraw(amount)` жеткілікті қаражат болса азайтады, әйтпесе \"Қаражат жеткіліксіз\" деп қайтарады. `solve()` функциясы 100 бастапқы баланспен шот ашып, 50 салып, 30 алып, нәтижесінде қалған балансты қайтарсын.",
            TaskDifficulty.MEDIUM, 20, "`withdraw` ішінде `amount > self.balance` жағдайын алдымен тексеріңіз.",
            py("class BankAccount:\n    def __init__(self, balance=0):\n        # Кодты осында жазыңыз\n        pass\n\n\ndef solve():\n    acc = BankAccount(100)\n    acc.deposit(50)\n    return acc.withdraw(30)"),
            [("solve()", "120", False)],
        )

        oop_l2, _ = get_or_create_lesson(
            db, oop_course,
            title="Мұрагерлік және полиморфизм",
            description="class Child(Parent), әдістерді қайта анықтау (override), полиморфизм",
            theory_content="# Мұрагерлік және полиморфизм\n\nМұрагерлік арқылы бір класс екінші класстың қасиеттері мен әдістерін мұра етіп алады...",
            order=2, duration_minutes=55,
        )
        add_task(
            db, oop_l2, teacher, "Жануарлар иерархиясы",
            "`Animal` негізгі класынан `Dog` және `Cat` кластарын мұралаңыз, әрқайсысының өз `speak()` әдісі болсын. `solve()` функциясы Dog(\"Рекс\") мен Cat(\"Мурка\") объекттерінің speak() нәтижелерін үтірмен біріктіріп қайтарсын.",
            TaskDifficulty.MEDIUM, 20, "`Dog` пен `Cat` кластарында `Animal`-дың `speak()` әдісін қайта анықтаңыз (override).",
            py("class Animal:\n    def __init__(self, name):\n        self.name = name\n    def speak(self):\n        return f\"{self.name} дыбыс шығарады\"\n\n\nclass Dog(Animal):\n    def speak(self):\n        # Кодты осында жазыңыз\n        pass\n\n\nclass Cat(Animal):\n    def speak(self):\n        # Кодты осында жазыңыз\n        pass\n\n\ndef solve():\n    animals = [Dog(\"Рекс\"), Cat(\"Мурка\")]\n    return \",\".join(a.speak() for a in animals)"),
            [("solve()", "Рекс: Ау-ау!,Мурка: Мияу!", False)],
        )
        add_task(
            db, oop_l2, teacher, "Пішіндер иерархиясы",
            "`Shape` негізгі класынан `Circle` және `Square` кластарын мұралап, әрқайсысының өз `area()` есептеу формуласы болсын (Circle радиусты, Square қабырғаны қабылдайды). `solve()` функциясы Circle(3) мен Square(4) аудандарын (дөңгелек ауданы 2 ондық таңбаға дейін дөңгеленген) үтірмен біріктіріп қайтарсын.",
            TaskDifficulty.HARD, 25, "`math.pi` тұрақтысын қолданыңыз, дөңгелектеу үшін `round(x, 2)` функциясын пайдаланыңыз.",
            py("import math\n\n\nclass Shape:\n    def area(self):\n        return 0\n\n\nclass Circle(Shape):\n    def __init__(self, r):\n        self.r = r\n    def area(self):\n        # Кодты осында жазыңыз\n        pass\n\n\nclass Square(Shape):\n    def __init__(self, s):\n        self.s = s\n    def area(self):\n        # Кодты осында жазыңыз\n        pass\n\n\ndef solve():\n    shapes = [Circle(3), Square(4)]\n    return \",\".join(str(s.area()) for s in shapes)"),
            [("solve()", "28.27,16", False)],
        )

        # ------------------------------------------------------------------
        # 4. Жаңа курс: "JavaScript негіздері" (Frontend)
        # ------------------------------------------------------------------
        js_course, _ = get_or_create_course(
            db,
            title="JavaScript негіздері",
            description="Айнымалылар, функциялар, массивтер және объекттермен жұмыс",
            category="Frontend",
            icon="🟨",
            cover_color="from-yellow-500 to-amber-600",
            level=CourseLevel.BEGINNER,
            language=ProgrammingLanguage.JAVASCRIPT,
            duration_weeks=6,
            rating=4.5,
            teacher_id=teacher.id,
        )

        js_l1, _ = get_or_create_lesson(
            db, js_course,
            title="Айнымалылар және функциялар",
            description="let/const, функция жариялау, шартты операторлар",
            theory_content="# JavaScript негіздері\n\nJavaScript-те айнымалы `let` немесе `const` кілт сөздерімен жарияланады...",
            order=1, duration_minutes=45,
        )
        add_task(
            db, js_l1, teacher, "Екі санды көбейту",
            "Екі санды қабылдап, олардың көбейтіндісін қайтаратын `solve(a, b)` функциясын жазыңыз.",
            TaskDifficulty.EASY, 10, "JavaScript-те көбейту үшін `*` операторын қолданыңыз.",
            js("function solve(a, b) {\n  // Кодты осында жазыңыз\n}"),
            [("solve(6, 7)", "42", False), ("solve(-3, 4)", "-12", True)],
        )
        add_task(
            db, js_l1, teacher, "Үш санның ең үлкенін табу",
            "Үш санды қабылдап, олардың ішіндегі ең үлкенін қайтаратын `solve(a, b, c)` функциясын жазыңыз.",
            TaskDifficulty.EASY, 10, "`Math.max(a, b, c)` функциясын қолдануға болады.",
            js("function solve(a, b, c) {\n  // Кодты осында жазыңыз\n}"),
            [("solve(4, 9, 2)", "9", False)],
        )
        add_task(
            db, js_l1, teacher, "Жұп/тақ тексеру",
            "Санды қабылдап, ол жұп болса \"жұп\", тақ болса \"тақ\" деп қайтаратын `solve(n)` функциясын жазыңыз.",
            TaskDifficulty.EASY, 10, "`n % 2 === 0` шарты арқылы жұп-тақтықты тексеруге болады.",
            js("function solve(n) {\n  // Кодты осында жазыңыз\n}"),
            [("solve(7)", "тақ", False), ("solve(10)", "жұп", True)],
        )

        js_l2, _ = get_or_create_lesson(
            db, js_course,
            title="Массивтермен жұмыс",
            description="map, filter, reduce әдістері",
            theory_content="# Массивтермен жұмыс\n\nJavaScript массивтерінде `map`, `filter`, `reduce` сияқты функционалды әдістер бар...",
            order=2, duration_minutes=55,
        )
        add_task(
            db, js_l2, teacher, "Массив элементтерінің қосындысы",
            "Сандар массивін қабылдап, барлық элементтердің қосындысын қайтаратын `solve(arr)` функциясын жазыңыз.",
            TaskDifficulty.EASY, 10, "`arr.reduce((a, b) => a + b, 0)` әдісін қолдануға болады.",
            js("function solve(arr) {\n  // Кодты осында жазыңыз\n}"),
            [("solve([1, 2, 3, 4, 5])", "15", False)],
        )
        add_task(
            db, js_l2, teacher, "Тек жұп сандарды сүзу",
            "Массивтен тек жұп сандарды алып, үтірмен біріктірілген жол түрінде қайтаратын `solve(arr)` функциясын жазыңыз.",
            TaskDifficulty.MEDIUM, 15, "`arr.filter(x => x % 2 === 0).join(\",\")` қолдануға болады.",
            js("function solve(arr) {\n  // Кодты осында жазыңыз\n}"),
            [("solve([1, 2, 3, 4, 5, 6])", "2,4,6", False)],
        )
        add_task(
            db, js_l2, teacher, "Ең жиі кездесетін элемент",
            "Массивте ең жиі қайталанатын санды қайтаратын `solve(arr)` функциясын жазыңыз.",
            TaskDifficulty.HARD, 20, "Объект арқылы әр элементтің қайталану санын санап, ең көбін табыңыз.",
            js("function solve(arr) {\n  // Кодты осында жазыңыз\n}"),
            [("solve([1, 3, 2, 3, 3, 2])", "3", False)],
        )

        print("✅ Қосымша курстар, сабақтар және тапсырмалар сәтті қосылды.")
        for c in db.query(Course).all():
            print(f"   - {c.title}: {len(c.lessons)} сабақ, {sum(len(l.tasks) for l in c.lessons)} тапсырма")
    finally:
        db.close()


if __name__ == "__main__":
    run()
