"""«Алгоритмдеу негіздері» курсының мазмұны.

Тапсырмалар функция стилінде (`solve(...)`): тест `input` өрісі — функцияны
шақыру өрнегі, ол Python-да да, JavaScript-те де бірдей жұмыс істейді.
Сондықтан студент екі тілдің кез келгенін таңдай алады. Нәтиже тілдерге
тәуелсіз болуы үшін функциялар сан немесе жол (string) қайтарады.
"""


def _starters(sig_py: str, sig_js: str) -> dict:
    return {
        "python": f"def {sig_py}:\n    # Кодты осында жазыңыз\n    pass\n",
        "javascript": f"function {sig_js} {{\n  // Кодты осында жазыңыз\n}}\n",
    }


COURSE = {
    "title": "Алгоритмдеу негіздері",
    "description": "Алгоритм ұғымы мен қасиеттері, блок-схемалар, сызықтық, тармақталған және циклдық алгоритмдер, сандық алгоритмдер (Python немесе JavaScript)",
    "category": "Алгоритмдер",
    "icon": "🧭",
    "cover_color": "from-emerald-500 to-teal-600",
    "level": "beginner",
    "language": "python",
    "duration_weeks": 8,
    "rating": 4.8,
    "lessons": [
        {
            "title": "Алгоритм ұғымы және сызықтық алгоритмдер",
            "description": "Алгоритм анықтамасы, қасиеттері, берілу тәсілдері, блок-схема элементтері",
            "duration_minutes": 45,
            "theory": r"""# Алгоритм деген не?

**Алгоритм** — қойылған есепті шешуге апаратын, орындаушыға түсінікті, нақты әрекеттердің реттелген тізбегі.

## Алгоритмнің қасиеттері

1. **Дискреттілік** — алгоритм жеке қадамдарға бөлінеді.
2. **Түсініктілік** — әр қадам орындаушыға түсінікті.
3. **Анықтылық (детерминделгендік)** — әр қадам бір мағыналы, бірдей кіріс әрқашан бірдей нәтиже береді.
4. **Нәтижелілік** — алгоритм шектеулі қадамнан кейін нәтижеге жетеді.
5. **Жалпылық (көпшілікке арналғандық)** — бір типтегі есептердің барлығына қолданылады.

## Берілу тәсілдері

* сөзбен (табиғи тілде);
* **блок-схема** түрінде;
* псевдокод;
* программалау тілінде.

## Блок-схема элементтері

| Фигура | Мағынасы |
|---|---|
| Сопақ (овал) | Басы / Соңы |
| Параллелограмм | Енгізу / Шығару |
| Тіктөртбұрыш | Әрекет (есептеу) |
| Ромб | Шарт (тармақталу) |

## Сызықтық алгоритм

Әрекеттер ешбір шартсыз, біртіндеп орындалады:

```python
def solve(minutes):
    h = minutes // 60      # толық сағаттар
    m = minutes % 60       # қалған минуттар
    return f"{h}:{m:02d}"
```

`//` — бүтін бөлу, `%` — бөлгендегі қалдық. JavaScript-те бүтін бөлу: `Math.floor(a / b)`.
""",
            "tasks": [
                {
                    "title": "Минуттарды сағатқа айналдыру",
                    "description": "Минуттар саны `m` берілген. Оны `H:MM` форматындағы жолға айналдыратын `solve(m)` функциясын жазыңыз (минуттар әрқашан екі цифрмен).\n\n**Мысал:** `solve(125)` → `2:05`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Сағат = m // 60, минут = m % 60. Python: f\"{h}:{mm:02d}\"; JS: String(mm).padStart(2, '0').",
                    "starter": _starters("solve(m)", "solve(m)"),
                    "solution": {
                        "python": "def solve(m):\n    return f\"{m // 60}:{m % 60:02d}\"",
                        "javascript": "function solve(m) { return `${Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')}`; }",
                    },
                    "tests": [("solve(125)", "2:05", False), ("solve(60)", "1:00", False), ("solve(0)", "0:00", True), ("solve(1439)", "23:59", True)],
                },
                {
                    "title": "Үш таңбалы санның цифрлары",
                    "description": "Үш таңбалы натурал сан `n` берілген. Оның цифрларының қосындысын қайтаратын `solve(n)` функциясын **циклсыз** (тек арифметикалық амалдармен) жазыңыз.\n\n**Мысал:** `solve(472)` → `13`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Жүздіктер = n // 100, ондықтар = n // 10 % 10, бірліктер = n % 10.",
                    "starter": _starters("solve(n)", "solve(n)"),
                    "solution": {
                        "python": "def solve(n):\n    return n // 100 + n // 10 % 10 + n % 10",
                        "javascript": "function solve(n) { return Math.floor(n / 100) + Math.floor(n / 10) % 10 + n % 10; }",
                    },
                    "tests": [("solve(472)", "13", False), ("solve(100)", "1", True), ("solve(999)", "27", True)],
                },
            ],
        },
        {
            "title": "Тармақталған алгоритмдер",
            "description": "Шартқа байланысты әрекеттер: толық және қысқа тармақталу, күрделі шарттар",
            "duration_minutes": 50,
            "theory": r"""# Тармақталған алгоритм

Шарттың ақиқат не жалған болуына байланысты әр түрлі әрекет орындалады. Блок-схемада шарт **ромбпен** белгіленеді.

* **Толық тармақталу:** `егер ... онда ... әйтпесе ...`
* **Қысқа тармақталу:** `егер ... онда ...`

```python
def solve(a, b, c):
    # Үшбұрыш теңсіздігі: кез келген екі қабырғаның қосындысы үшіншісінен үлкен
    if a + b > c and a + c > b and b + c > a:
        return "Иә"
    return "Жоқ"
```

```javascript
function solve(a, b, c) {
  if (a + b > c && a + c > b && b + c > a) return "Иә";
  return "Жоқ";
}
```

## Күрделі шарттар

| Python | JavaScript | Мағынасы |
|---|---|---|
| `and` | `&&` | және |
| `or` | `\|\|` | немесе |
| `not` | `!` | емес |

> **Кеңес:** шарттарды тексеру ретіне мән беріңіз — ең қатаң шартты бірінші тексеріңіз.
""",
            "tasks": [
                {
                    "title": "Үшбұрыш бола ма?",
                    "description": "Үш кесіндінің ұзындықтары `a`, `b`, `c` берілген. Олардан үшбұрыш құруға бола ма? `solve(a, b, c)` функциясы `Иә` немесе `Жоқ` деген жол қайтарсын.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Үшбұрыш теңсіздігі: кез келген екі қабырғаның қосындысы үшінші қабырғадан қатаң үлкен.",
                    "starter": _starters("solve(a, b, c)", "solve(a, b, c)"),
                    "solution": {
                        "python": "def solve(a, b, c):\n    return \"Иә\" if a + b > c and a + c > b and b + c > a else \"Жоқ\"",
                        "javascript": "function solve(a, b, c) { return a + b > c && a + c > b && b + c > a ? 'Иә' : 'Жоқ'; }",
                    },
                    "tests": [("solve(3, 4, 5)", "Иә", False), ("solve(1, 2, 3)", "Жоқ", False), ("solve(10, 1, 1)", "Жоқ", True), ("solve(5, 5, 5)", "Иә", True)],
                },
                {
                    "title": "Квадрат теңдеудің түбірлер саны",
                    "description": "`ax² + bx + c = 0` теңдеуінің коэффициенттері берілген (a ≠ 0). Нақты түбірлер санын (0, 1 немесе 2) қайтаратын `solve(a, b, c)` функциясын жазыңыз.",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "Дискриминант D = b² − 4ac. D > 0 — екі түбір, D = 0 — бір түбір, D < 0 — түбір жоқ.",
                    "starter": _starters("solve(a, b, c)", "solve(a, b, c)"),
                    "solution": {
                        "python": "def solve(a, b, c):\n    d = b * b - 4 * a * c\n    return 2 if d > 0 else 1 if d == 0 else 0",
                        "javascript": "function solve(a, b, c) { const d = b * b - 4 * a * c; return d > 0 ? 2 : d === 0 ? 1 : 0; }",
                    },
                    "tests": [("solve(1, -3, 2)", "2", False), ("solve(1, 2, 1)", "1", False), ("solve(1, 0, 4)", "0", True)],
                },
                {
                    "title": "Бағаны әріпке айналдыру",
                    "description": "Студенттің балы `score` (0–100) берілген. `solve(score)` функциясы бағаны қайтарсын: 90–100 → `A`, 80–89 → `B`, 70–79 → `C`, 50–69 → `D`, 0–49 → `F`.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Шарттарды үлкеннен кішіге қарай тексеріңіз: if score >= 90 ... elif score >= 80 ...",
                    "starter": _starters("solve(score)", "solve(score)"),
                    "solution": {
                        "python": "def solve(s):\n    return 'A' if s >= 90 else 'B' if s >= 80 else 'C' if s >= 70 else 'D' if s >= 50 else 'F'",
                        "javascript": "function solve(s) { return s >= 90 ? 'A' : s >= 80 ? 'B' : s >= 70 ? 'C' : s >= 50 ? 'D' : 'F'; }",
                    },
                    "tests": [("solve(95)", "A", False), ("solve(72)", "C", False), ("solve(50)", "D", True), ("solve(49)", "F", True), ("solve(80)", "B", True)],
                },
            ],
        },
        {
            "title": "Циклдық алгоритмдер",
            "description": "Параметрлі цикл (for), шартты цикл (while), жинақтау және санау",
            "duration_minutes": 55,
            "theory": r"""# Циклдық алгоритм

Бір әрекетті бірнеше рет қайталау қажет болғанда цикл қолданылады.

* **Параметрлі цикл** (`for`) — қайталану саны алдын ала белгілі.
* **Шартты цикл** (`while`) — шарт ақиқат болғанша қайталанады.

## Жинақтау (қосынды)

```python
def solve(n):          # 1 + 2 + ... + n
    s = 0
    for i in range(1, n + 1):
        s += i
    return s
```

## Цифрлармен жұмыс (while)

```python
def solve(n):          # цифрлар саны
    count = 0
    while n > 0:
        count += 1
        n //= 10       # соңғы цифрды алып тастау
    return count
```

```javascript
function solve(n) {
  let count = 0;
  while (n > 0) { count++; n = Math.floor(n / 10); }
  return count;
}
```

> **Шексіз цикл қаупі:** while ішінде шартқа әсер ететін айнымалы міндетті түрде өзгеруі керек.
""",
            "tasks": [
                {
                    "title": "Жұп сандардың қосындысы",
                    "description": "Натурал сан `n` берілген. 1-ден n-ге дейінгі (n-ді қоса) жұп сандардың қосындысын қайтаратын `solve(n)` функциясын жазыңыз.\n\n**Мысал:** `solve(10)` → `30`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "for i in range(2, n + 1, 2) — 2-ден бастап 2 қадаммен.",
                    "starter": _starters("solve(n)", "solve(n)"),
                    "solution": {
                        "python": "def solve(n):\n    return sum(range(2, n + 1, 2))",
                        "javascript": "function solve(n) { let s = 0; for (let i = 2; i <= n; i += 2) s += i; return s; }",
                    },
                    "tests": [("solve(10)", "30", False), ("solve(1)", "0", False), ("solve(7)", "12", True)],
                },
                {
                    "title": "Цифрлар саны",
                    "description": "Натурал сан `n` берілген. Оның цифрларының санын **цикл арқылы** есептейтін `solve(n)` функциясын жазыңыз.\n\n**Мысал:** `solve(2024)` → `4`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "n нөлден үлкен болғанша санауышты 1-ге арттырып, n-ді 10-ға бүтін бөліңіз.",
                    "starter": _starters("solve(n)", "solve(n)"),
                    "solution": {
                        "python": "def solve(n):\n    c = 0\n    while n > 0:\n        c += 1\n        n //= 10\n    return c",
                        "javascript": "function solve(n) { let c = 0; while (n > 0) { c++; n = Math.floor(n / 10); } return c; }",
                    },
                    "tests": [("solve(2024)", "4", False), ("solve(7)", "1", False), ("solve(1000000)", "7", True)],
                },
                {
                    "title": "Коллатц тізбегі",
                    "description": "Натурал сан `n` берілген. Егер n жұп болса, оны 2-ге бөлеміз, тақ болса — 3n + 1 аламыз. n = 1 болғанша неше қадам қажет? Қадамдар санын қайтаратын `solve(n)` функциясын жазыңыз.\n\n**Мысал:** `solve(6)` → `8` (6→3→10→5→16→8→4→2→1)",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "while n != 1: ... қадамдар санауышын арттырыңыз. Бүтін бөлуді ұмытпаңыз.",
                    "starter": _starters("solve(n)", "solve(n)"),
                    "solution": {
                        "python": "def solve(n):\n    s = 0\n    while n != 1:\n        n = n // 2 if n % 2 == 0 else 3 * n + 1\n        s += 1\n    return s",
                        "javascript": "function solve(n) { let s = 0; while (n !== 1) { n = n % 2 === 0 ? n / 2 : 3 * n + 1; s++; } return s; }",
                    },
                    "tests": [("solve(6)", "8", False), ("solve(1)", "0", False), ("solve(27)", "111", True)],
                },
            ],
        },
        {
            "title": "Сандық алгоритмдер",
            "description": "Бөлгіштер, жай сандар, ЕҮОБ (Евклид алгоритмі), жетілген сандар",
            "duration_minutes": 60,
            "theory": r"""# Сандық алгоритмдер

## Бөлгіштерді табу

`d` саны `n`-нің бөлгіші, егер `n % d == 0`.

```python
def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]
```

## Жай сан

Тек 1-ге және өзіне бөлінетін 1-ден үлкен сан. Тексеру үшін `√n`-ге дейін бөлу жеткілікті:

```python
def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True
```

## Евклид алгоритмі (ЕҮОБ)

Екі санның ең үлкен ортақ бөлгіші: `ЕҮОБ(a, b) = ЕҮОБ(b, a mod b)`, ал `ЕҮОБ(a, 0) = a`.

```javascript
function gcd(a, b) {
  while (b !== 0) [a, b] = [b, a % b];
  return a;
}
```

ЕКОЕ (ең кіші ортақ еселік): `a * b / ЕҮОБ(a, b)`.

## Жетілген сан

Өзінен басқа бөлгіштерінің қосындысына тең сан: `6 = 1 + 2 + 3`, `28 = 1 + 2 + 4 + 7 + 14`.
""",
            "tasks": [
                {
                    "title": "Санның бөлгіштері",
                    "description": "Натурал сан `n` берілген. Оның барлық бөлгіштерін өсу ретімен бос орын арқылы біріктірілген **жол** түрінде қайтаратын `solve(n)` функциясын жазыңыз.\n\n**Мысал:** `solve(12)` → `1 2 3 4 6 12`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Python: \" \".join(str(d) for d in ...); JavaScript: массивке жинап, .join(\" \").",
                    "starter": _starters("solve(n)", "solve(n)"),
                    "solution": {
                        "python": "def solve(n):\n    return ' '.join(str(d) for d in range(1, n + 1) if n % d == 0)",
                        "javascript": "function solve(n) { const r = []; for (let d = 1; d <= n; d++) if (n % d === 0) r.push(d); return r.join(' '); }",
                    },
                    "tests": [("solve(12)", "1 2 3 4 6 12", False), ("solve(1)", "1", False), ("solve(13)", "1 13", True)],
                },
                {
                    "title": "Ең кіші ортақ еселік (ЕКОЕ)",
                    "description": "Екі натурал сан `a` және `b` берілген. Олардың ЕКОЕ-сін қайтаратын `solve(a, b)` функциясын Евклид алгоритмін қолданып жазыңыз.\n\n**Мысал:** `solve(4, 6)` → `12`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "ЕКОЕ(a, b) = a / ЕҮОБ(a, b) * b. Алдымен ЕҮОБ-ті Евклид алгоритмімен табыңыз.",
                    "starter": _starters("solve(a, b)", "solve(a, b)"),
                    "solution": {
                        "python": "def solve(a, b):\n    x, y = a, b\n    while y:\n        x, y = y, x % y\n    return a // x * b",
                        "javascript": "function solve(a, b) { let x = a, y = b; while (y) [x, y] = [y, x % y]; return a / x * b; }",
                    },
                    "tests": [("solve(4, 6)", "12", False), ("solve(7, 3)", "21", False), ("solve(12, 12)", "12", True), ("solve(21, 6)", "42", True)],
                },
                {
                    "title": "Жетілген сан",
                    "description": "Натурал сан `n` берілген. Ол жетілген сан болса `Иә`, әйтпесе `Жоқ` деп қайтаратын `solve(n)` функциясын жазыңыз.",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "1-ден n − 1-ге дейінгі бөлгіштерді қосып, n-мен салыстырыңыз. 1 саны жетілген емес.",
                    "starter": _starters("solve(n)", "solve(n)"),
                    "solution": {
                        "python": "def solve(n):\n    return 'Иә' if n > 1 and sum(d for d in range(1, n) if n % d == 0) == n else 'Жоқ'",
                        "javascript": "function solve(n) { let s = 0; for (let d = 1; d < n; d++) if (n % d === 0) s += d; return n > 1 && s === n ? 'Иә' : 'Жоқ'; }",
                    },
                    "tests": [("solve(6)", "Иә", False), ("solve(12)", "Жоқ", False), ("solve(28)", "Иә", True), ("solve(1)", "Жоқ", True)],
                },
            ],
        },
        {
            "title": "Массивтерді өңдеу алгоритмдері",
            "description": "Сызықтық іздеу, санау, максимумды табу, жиілік кестесі",
            "duration_minutes": 60,
            "theory": r"""# Массивтерді (тізімдерді) өңдеу

## Сызықтық іздеу

Элементтерді басынан бастап біртіндеп тексереміз. Күрделілігі — **O(n)**.

```python
def find(lst, target):
    for i in range(len(lst)):
        if lst[i] == target:
            return i
    return -1            # табылмады
```

## Максимумды табу

```javascript
function maxOf(arr) {
  let best = arr[0];
  for (const x of arr) if (x > best) best = x;
  return best;
}
```

## Жиілік кестесі

Әр элемент неше рет кездесетінін сөздікке (Python `dict`, JavaScript объект немесе `Map`) жинаймыз:

```python
freq = {}
for x in lst:
    freq[x] = freq.get(x, 0) + 1
```

## Алгоритмнің күрделілігі

| Белгілеу | Мағынасы | Мысал |
|---|---|---|
| O(1) | тұрақты | индекс бойынша элемент алу |
| O(n) | сызықтық | сызықтық іздеу |
| O(n²) | квадраттық | көпіршікті сұрыптау |
| O(log n) | логарифмдік | екілік іздеу |
""",
            "tasks": [
                {
                    "title": "Сызықтық іздеу",
                    "description": "Тізім `lst` және сан `target` берілген. `target` алғаш кездесетін индексті (0-ден бастап), ал ол жоқ болса `-1` қайтаратын `solve(lst, target)` функциясын жазыңыз. Дайын `index`/`indexOf` әдістерін қолданбаңыз.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Индекс бойынша цикл жүргізіп, lst[i] == target болғанда i-ді қайтарыңыз.",
                    "starter": _starters("solve(lst, target)", "solve(lst, target)"),
                    "solution": {
                        "python": "def solve(lst, t):\n    for i, x in enumerate(lst):\n        if x == t:\n            return i\n    return -1",
                        "javascript": "function solve(lst, t) { for (let i = 0; i < lst.length; i++) if (lst[i] === t) return i; return -1; }",
                    },
                    "tests": [("solve([4, 8, 15, 16, 23, 42], 16)", "3", False), ("solve([1, 2, 3], 7)", "-1", False), ("solve([5, 5, 5], 5)", "0", True)],
                },
                {
                    "title": "Орташадан үлкен элементтер",
                    "description": "Сандар тізімі `lst` берілген. Тізімнің орташа арифметикалық мәнінен қатаң үлкен элементтер санын қайтаратын `solve(lst)` функциясын жазыңыз.\n\n**Мысал:** `solve([1, 2, 3, 4, 10])` → `1` (орташа = 4)",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "Алдымен қосындыны тауып, тізім ұзындығына бөліңіз, содан кейін екінші циклмен санаңыз.",
                    "starter": _starters("solve(lst)", "solve(lst)"),
                    "solution": {
                        "python": "def solve(lst):\n    avg = sum(lst) / len(lst)\n    return sum(1 for x in lst if x > avg)",
                        "javascript": "function solve(lst) { const avg = lst.reduce((a, b) => a + b, 0) / lst.length; return lst.filter((x) => x > avg).length; }",
                    },
                    "tests": [("solve([1, 2, 3, 4, 10])", "1", False), ("solve([5, 5, 5])", "0", False), ("solve([1, 2, 3, 4])", "2", True)],
                },
                {
                    "title": "Ең жиі кездесетін элемент",
                    "description": "Бүтін сандар тізімі `lst` берілген. Ең жиі кездесетін элементті қайтаратын `solve(lst)` функциясын жазыңыз. Бірнеше элемент бірдей жиі кездессе, олардың ішіндегі **ең кішісін** қайтарыңыз.",
                    "difficulty": "hard",
                    "points": 20,
                    "hint": "Жиілік кестесін құрып, (жиілік үлкен, мән кіші) ережесімен ең жақсы элементті таңдаңыз.",
                    "starter": _starters("solve(lst)", "solve(lst)"),
                    "solution": {
                        "python": "def solve(lst):\n    f = {}\n    for x in lst:\n        f[x] = f.get(x, 0) + 1\n    return min(f, key=lambda x: (-f[x], x))",
                        "javascript": "function solve(lst) { const f = new Map(); for (const x of lst) f.set(x, (f.get(x) || 0) + 1); let best = null; for (const [x, c] of f) if (best === null || c > f.get(best) || (c === f.get(best) && x < best)) best = x; return best; }",
                    },
                    "tests": [("solve([1, 3, 2, 3, 3, 2])", "3", False), ("solve([4, 4, 1, 1])", "1", False), ("solve([7])", "7", True), ("solve([-1, -1, 2, 2, 0])", "-1", True)],
                },
            ],
        },
    ],
}
