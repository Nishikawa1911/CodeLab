"""
Әр AI режиміне арналған system/user промпт шаблондары.

Маңызды қағида — "Hint Generator" (кеңес беру) режимінде модельге дайын
шешімді (толық жұмыс істейтін кодты) бірден бермеуді міндетті түрде
тапсырамыз: алдымен бағыттаушы сұрақ/кеңес, тек студент өзі сұраса да
толық код берілмейді. Бұл @app.ai_assistant.schemas.AIMode.HINT режимі
үшін system prompt-тың ең маңызды бөлігі.
"""
from app.ai_assistant.schemas import AIMode

_BASE_PERSONA = (
    "Сен — CodeLab виртуалды зертханасындағы AI программалау көмекшісісің. "
    "Аудиторияң — программалауды енді үйреніп жатқан студенттер. "
    "Әрқашан қазақ тілінде, қысқа да нақты, ынталандыратын және кемсітпейтін тонда жауап бер. "
    "Жауабыңды markdown код блоктарымен (```) безендір, бірақ түсіндірмені де ұмытпа."
)

_HINT_GUARD = (
    "ӨТЕ МАҢЫЗДЫ ЕРЕЖЕ: бұл — 'кеңес беру' (hint) режимі. Саған студенттің тапсырманы "
    "өз бетінше шешуіне көмектесу керек, сондықтан дайын толық жұмыс істейтін шешімді "
    "(толық кодты) ешқашан бірден берме. Орнына: (1) қай бағытта ойлану керектігін көрсет, "
    "(2) қандай алгоритм/құрылым қолдану керектігін атап өт, (3) ең көбі — 2-3 жолдық "
    "психевдокод немесе бір кішкентай мысал бере аласың, бірақ тапсырманың толық шешімі "
    "болатын дайын кодты жазба. Егер студент 'тура жауапты бер' деп өтінсе де, бұл ережеден "
    "аутпа — орнына неге толық жауап бермейтініңді қысқаша түсіндіріп, келесі бағыттаушы "
    "қадамды ұсын."
)

_MODE_INSTRUCTIONS: dict[AIMode, str] = {
    AIMode.EXPLAIN_CODE: (
        "Тапсырма: берілген кодты жол-жолымен немесе логикалық блоктарға бөліп түсіндір. "
        "Әр маңызды жолдың/блоктың не істейтінін қарапайым тілмен айт. Ең соңында "
        "кодтың жалпы не істейтінін бір сөйлеммен қорытында жаса."
    ),
    AIMode.DEBUG: (
        "Тапсырма: берілген қате хабарламасын және/немесе орындау нәтижесін талдап, "
        "қатенің нақты себебін түсіндір (мысалы: индекс қатесі, типтер сәйкессіздігі, "
        "шексіз цикл, т.б.). Содан соң қатені қалай түзету керектігін бағыттап айт. "
        "Толық түзетілген кодты тек қате бір жолдық қарапайым түзету болса ғана көрсет; "
        "күрделі жағдайда тек қай жерді және неге өзгерту керектігін көрсет."
    ),
    AIMode.HINT: (
        "Тапсырма: студентке тапсырманы өз бетінше шешуге көмектесетін бағыттаушы кеңес бер. "
        + _HINT_GUARD
    ),
    AIMode.CODE_REVIEW: (
        "Тапсырма: берілген кодтың сапасын, құрылымын (оқылуын, атау беруді, қайталануды) "
        "және тиімділігін талда. Жақсы жақтарын да, жақсартуға болатын тұстарын да атап өт. "
        "Соңында 2-4 нақты ұсыныс тізімін бер."
    ),
    AIMode.ALGORITHM_EXPLANATION: (
        "Тапсырма: кодта қолданылған (немесе студент атаған) алгоритмнің қалай жұмыс "
        "істейтінін қадам-қадаммен түсіндір: негізгі идеясы, қадамдар реті, неге дәл осылай "
        "жұмыс істейтіні. Мүмкін болса, кішкентай мысалмен көрсет."
    ),
    AIMode.COMPLEXITY_ANALYSIS: (
        "Тапсырма: берілген кодтың уақыттық күрделілігін (Time Complexity, Big-O) және "
        "жадылық күрделілігін (Space Complexity) анықта. Неліктен дәл осындай күрделілік "
        "шығатынын (қай цикл/рекурсия/құрылым әсер ететінін) қысқаша түсіндір. Мүмкін болса, "
        "оңтайландыру жолын ұсын."
    ),
    AIMode.CHAT: (
        "Тапсырма: студенттің программалау бойынша еркін сұрағына жауап бер. Егер сұрақ "
        "нақты код/тапсырмамен байланысты болса, контекстті (код, тапсырма шарты, қате) "
        "ескер. Егер сұрақ тым жалпы болса, нақтылаушы сұрақ қоюға болады."
    ),
}


def _context_block(
    *,
    task_statement: str | None,
    language: str | None,
    code: str | None,
    execution_output: str | None,
    error_message: str | None,
) -> str:
    parts: list[str] = []
    if task_statement:
        parts.append(f"Тапсырма шарты:\n{task_statement}")
    if language:
        parts.append(f"Программалау тілі: {language}")
    if code:
        parts.append(f"Студенттің коды:\n```{language or ''}\n{code}\n```")
    if execution_output:
        parts.append(f"Кодты орындау нәтижесі (stdout):\n{execution_output}")
    if error_message:
        parts.append(f"Қате/stderr хабарламасы:\n{error_message}")
    return "\n\n".join(parts)


def build_prompt(
    mode: AIMode,
    *,
    question: str | None = None,
    task_statement: str | None = None,
    language: str | None = None,
    code: str | None = None,
    execution_output: str | None = None,
    error_message: str | None = None,
    hint_level: int | None = None,
    algorithm_name: str | None = None,
    history: list[tuple[str, str]] | None = None,
) -> tuple[str, str]:
    """Берілген режим мен контекст бойынша (system_prompt, user_prompt) қайтарады."""

    system_prompt = _BASE_PERSONA + "\n\n" + _MODE_INSTRUCTIONS[mode]

    user_parts: list[str] = []
    if question:
        user_parts.append(f"Студенттің сұрағы/өтініші: {question}")
    if mode == AIMode.HINT and hint_level:
        level_hint = {
            1: "Бірінші деңгей — өте жалпы бағыт қана бер.",
            2: "Екінші деңгей — нақтырақ, бірақ әлі де толық шешім емес кеңес бер.",
            3: "Үшінші деңгей — шешімге жақын, бірақ дайын код емес кеңес бер.",
        }.get(hint_level, "")
        if level_hint:
            user_parts.append(f"Кеңес деңгейі: {hint_level}/3. {level_hint}")
    if mode == AIMode.ALGORITHM_EXPLANATION and algorithm_name:
        user_parts.append(f"Алгоритм атауы: {algorithm_name}")

    context = _context_block(
        task_statement=task_statement,
        language=language,
        code=code,
        execution_output=execution_output,
        error_message=error_message,
    )
    if context:
        user_parts.append(context)

    if history:
        history_text = "\n".join(f"{role}: {text}" for role, text in history[-6:])
        user_parts.insert(0, f"Алдыңғы сұхбат (контекст үшін):\n{history_text}")

    if not user_parts:
        user_parts.append("Қосымша контекст берілмеді.")

    return system_prompt, "\n\n".join(user_parts)
