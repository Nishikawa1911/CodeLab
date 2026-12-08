"""«JavaScript негіздері» курсының толық мазмұны.

Бұл курс `seed_more_courses.py`-де 2 сабақпен құрылған. Мұнда сол екі
сабақтың теориясы толықтырылады (тек қысқа үлгі мәтін болса) және жаңа
сабақтар мен тапсырмалар қосылады.
"""


def _js(sig: str) -> dict:
    return {"javascript": f"function {sig} {{\n  // Кодты осында жазыңыз\n}}\n"}


COURSE = {
    "title": "JavaScript негіздері",
    "description": "Айнымалылар, функциялар, шарттар мен циклдар, массивтер, объектілер, жолдар және жоғары ретті функциялар",
    "category": "Frontend",
    "icon": "🟨",
    "cover_color": "from-yellow-500 to-amber-600",
    "level": "beginner",
    "language": "javascript",
    "duration_weeks": 8,
    "rating": 4.6,
    "lessons": [
        {
            "title": "Айнымалылар және функциялар",
            "description": "let/const, функция жариялау, шартты операторлар",
            "duration_minutes": 45,
            "theory": r"""# JavaScript негіздері

JavaScript — веб-беттерді интерактивті ететін және сервер жағында (Node.js) да жұмыс істейтін тіл.

## Айнымалылар

```javascript
let age = 18;          // мәні өзгеретін айнымалы
const name = "Айжан";  // тұрақты — қайта меншіктеуге болмайды
age = 19;              // ✔
// name = "Дана";      // ✘ TypeError
```

> `var` — ескі тәсіл, жаңа кодта `let` пен `const` қолданыңыз.

## Деректер типтері

`number`, `string`, `boolean`, `undefined`, `null`, `object` (массивтер мен объектілер), `bigint`.

```javascript
typeof 42        // "number"
typeof "мәтін"   // "string"
typeof true      // "boolean"
```

## Функциялар

```javascript
function add(a, b) {        // функцияны жариялау
  return a + b;
}

const mul = (a, b) => a * b; // стрелкалы (arrow) функция

console.log(add(2, 3), mul(4, 5)); // 5 20
```

## Салыстыру

`===` (қатаң теңдік) қолданыңыз: `"5" == 5` — `true`, бірақ `"5" === 5` — `false`.
""",
            "tasks": [],
        },
        {
            "title": "Массивтермен жұмыс",
            "description": "map, filter, reduce әдістері",
            "duration_minutes": 55,
            "theory": r"""# Массивтер

```javascript
const nums = [3, 1, 4, 1, 5];
nums.length;          // 5
nums[0];              // 3
nums.push(9);         // соңына қосу
nums.pop();           // соңғысын алып тастау
nums.includes(4);     // true
nums.indexOf(1);      // 1
```

## Аралау

```javascript
for (const x of nums) console.log(x);
nums.forEach((x, i) => console.log(i, x));
```

## map, filter, reduce

```javascript
const doubled = nums.map((x) => x * 2);             // [6, 2, 8, 2, 10]
const evens   = nums.filter((x) => x % 2 === 0);    // [4]
const sum     = nums.reduce((acc, x) => acc + x, 0); // 14
```

## Сұрыптау

```javascript
[10, 9, 1].sort();                  // [1, 10, 9] — жол ретінде сұрыптайды!
[10, 9, 1].sort((a, b) => a - b);   // [1, 9, 10] — сандар үшін дұрыс тәсіл
```

`join` массивті жолға біріктіреді: `[1, 2, 3].join(",")` → `"1,2,3"`.
""",
            "tasks": [],
        },
        {
            "title": "Шарттар мен циклдар",
            "description": "if / else, тернарлы оператор, switch, for, while, for...of",
            "duration_minutes": 50,
            "theory": r"""# Шартты операторлар

```javascript
if (score >= 90) {
  grade = "A";
} else if (score >= 75) {
  grade = "B";
} else {
  grade = "C";
}

const status = age >= 18 ? "кәмелетке толған" : "жасөспірім"; // тернарлы оператор
```

## switch

```javascript
switch (day) {
  case 6:
  case 7:
    console.log("Демалыс");
    break;
  default:
    console.log("Жұмыс күні");
}
```

# Циклдар

```javascript
for (let i = 1; i <= 5; i++) console.log(i);

let n = 1234, sum = 0;
while (n > 0) {
  sum += n % 10;
  n = Math.floor(n / 10);   // JS-те бүтін бөлу операторы жоқ
}

for (const ch of "сәлем") console.log(ch);
```

> **Truthy / falsy:** `0`, `""`, `null`, `undefined`, `NaN`, `false` — шартта жалған болып саналады.
""",
            "tasks": [
                {
                    "title": "Цифрлар қосындысы",
                    "description": "Теріс емес бүтін сан `n` берілген. Оның цифрларының қосындысын қайтаратын `solve(n)` функциясын жазыңыз.\n\n**Мысал:** `solve(1234)` → `10`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "while (n > 0) { sum += n % 10; n = Math.floor(n / 10); }",
                    "starter": _js("solve(n)"),
                    "solution": {"javascript": "function solve(n) { let s = 0; while (n > 0) { s += n % 10; n = Math.floor(n / 10); } return s; }"},
                    "tests": [("solve(1234)", "10", False), ("solve(0)", "0", False), ("solve(99999)", "45", True)],
                },
                {
                    "title": "Апта күнінің атауы",
                    "description": "Апта күнінің нөмірі `d` (1–7) берілген. `solve(d)` функциясы күннің атауын қайтарсын: 1 → `Дүйсенбі`, 2 → `Сейсенбі`, 3 → `Сәрсенбі`, 4 → `Бейсенбі`, 5 → `Жұма`, 6 → `Сенбі`, 7 → `Жексенбі`. Басқа сан үшін `Қате`.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "switch операторын немесе атаулар массивін қолданыңыз: days[d - 1].",
                    "starter": _js("solve(d)"),
                    "solution": {"javascript": "function solve(d) { const n = ['Дүйсенбі','Сейсенбі','Сәрсенбі','Бейсенбі','Жұма','Сенбі','Жексенбі']; return n[d - 1] ?? 'Қате'; }"},
                    "tests": [("solve(1)", "Дүйсенбі", False), ("solve(5)", "Жұма", False), ("solve(7)", "Жексенбі", True), ("solve(8)", "Қате", True)],
                },
                {
                    "title": "Жұлдызшалар үшбұрышы",
                    "description": "Сан `n` берілген. `solve(n)` функциясы n жолдан тұратын үшбұрышты **бір жол** ретінде қайтарсын: i-жолда i жұлдызша `*`, жолдар `\\n` арқылы бөлінген.\n\n**Мысал:** `solve(3)` →\n```\n*\n**\n***\n```",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "\"*\".repeat(i) әдісі жолды i рет қайталайды. Жолдарды массивке жинап, join(\"\\n\") жасаңыз.",
                    "starter": _js("solve(n)"),
                    "solution": {"javascript": "function solve(n) { const r = []; for (let i = 1; i <= n; i++) r.push('*'.repeat(i)); return r.join('\\n'); }"},
                    "tests": [("solve(3)", "*\n**\n***", False), ("solve(1)", "*", True)],
                },
            ],
        },
        {
            "title": "Объектілер",
            "description": "Объект құру, қасиеттерге қол жеткізу, Object.keys / values / entries, объектілер массиві",
            "duration_minutes": 55,
            "theory": r"""# Объектілер

Объект — «кілт: мән» жұптарының жиыны.

```javascript
const student = {
  name: "Айжан",
  age: 20,
  grades: [90, 85, 77],
};

student.name;            // "Айжан"
student["age"];          // 20
student.group = "ИС-21"; // жаңа қасиет қосу
delete student.age;      // қасиетті өшіру
```

## Объектіні аралау

```javascript
Object.keys(student);    // ["name", "grades", "group"]
Object.values(student);  // ["Айжан", [90, 85, 77], "ИС-21"]

for (const [key, value] of Object.entries(student)) {
  console.log(key, value);
}
```

## Объектілер массиві

```javascript
const products = [
  { name: "Нан", price: 250 },
  { name: "Сүт", price: 480 },
];
const total = products.reduce((s, p) => s + p.price, 0); // 730
const names = products.map((p) => p.name).join(", ");    // "Нан, Сүт"
```

## Деструктуризация

```javascript
const { name, grades } = student;
const [first, second] = grades;
```
""",
            "tasks": [
                {
                    "title": "Объект қасиеттерінің саны",
                    "description": "Объект `obj` берілген. Оның қасиеттерінің (кілттерінің) санын қайтаратын `solve(obj)` функциясын жазыңыз.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Object.keys(obj).length",
                    "starter": _js("solve(obj)"),
                    "solution": {"javascript": "function solve(o) { return Object.keys(o).length; }"},
                    "tests": [("solve({ name: 'Айжан', age: 20, city: 'Алматы' })", "3", False), ("solve({})", "0", True)],
                },
                {
                    "title": "Ең қымбат тауар",
                    "description": "`{ name, price }` объектілерінің массиві берілген. Ең қымбат тауардың атауын қайтаратын `solve(products)` функциясын жазыңыз.",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "reduce арқылы бағасы үлкен объектіні сақтап отырыңыз: (best, p) => p.price > best.price ? p : best.",
                    "starter": _js("solve(products)"),
                    "solution": {"javascript": "function solve(p) { return p.reduce((b, x) => (x.price > b.price ? x : b)).name; }"},
                    "tests": [
                        ("solve([{ name: 'Нан', price: 250 }, { name: 'Ірімшік', price: 2100 }, { name: 'Сүт', price: 480 }])", "Ірімшік", False),
                        ("solve([{ name: 'Алма', price: 900 }])", "Алма", True),
                    ],
                },
                {
                    "title": "Студенттің орташа бағасы",
                    "description": "Объект `student` берілген: `{ name, grades }`, мұндағы `grades` — бағалар массиві. `solve(student)` функциясы `<аты>: <орташа>` жолын қайтарсын, орташа мән бүтін санға дейін дөңгелектенеді.\n\n**Мысал:** `{ name: 'Дана', grades: [90, 85, 77] }` → `Дана: 84`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "Деструктуризация: const { name, grades } = student; орташа үшін Math.round(sum / grades.length).",
                    "starter": _js("solve(student)"),
                    "solution": {"javascript": "function solve({ name, grades }) { return `${name}: ${Math.round(grades.reduce((a, b) => a + b, 0) / grades.length)}`; }"},
                    "tests": [("solve({ name: 'Дана', grades: [90, 85, 77] })", "Дана: 84", False), ("solve({ name: 'Ерлан', grades: [100] })", "Ерлан: 100", True)],
                },
            ],
        },
        {
            "title": "Жолдармен жұмыс",
            "description": "String әдістері: length, toUpperCase, split, slice, includes, replace, шаблонды жолдар",
            "duration_minutes": 50,
            "theory": r"""# Жолдар (string)

```javascript
const s = "Сәлем, әлем!";
s.length;              // 12
s.toUpperCase();       // "СӘЛЕМ, ӘЛЕМ!"
s.includes("әлем");    // true
s.indexOf(",");        // 5
s.slice(0, 5);         // "Сәлем"
s.replace("әлем", "JS");      // "Сәлем, JS!"
s.split(", ");         // ["Сәлем", "әлем!"]
"  мәтін ".trim();     // "мәтін"
```

## Шаблонды жолдар (template literals)

```javascript
const name = "Айжан", age = 20;
console.log(`${name} ${age} жаста`);  // Айжан 20 жаста
```

## Жолды кері аудару

```javascript
const reversed = [..."абв"].reverse().join("");   // "вба"
```

> `[...s]` жолды символдарға бөледі. Жолдар **өзгермейді** (immutable): әдістер әрқашан жаңа жол қайтарады.
""",
            "tasks": [
                {
                    "title": "Әр сөзді бас әріппен",
                    "description": "Бос орындармен бөлінген сөздерден тұратын жол `s` берілген. Әр сөздің бірінші әрпін бас әріпке айналдырып қайтаратын `solve(s)` функциясын жазыңыз.\n\n**Мысал:** `solve('сәлем әлем')` → `Сәлем Әлем`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "s.split(' ').map(w => w[0].toUpperCase() + w.slice(1)).join(' ')",
                    "starter": _js("solve(s)"),
                    "solution": {"javascript": "function solve(s) { return s.split(' ').map((w) => (w ? w[0].toUpperCase() + w.slice(1) : w)).join(' '); }"},
                    "tests": [("solve('сәлем әлем')", "Сәлем Әлем", False), ("solve('javascript тілі қызық')", "Javascript Тілі Қызық", True)],
                },
                {
                    "title": "Палиндром",
                    "description": "Жол `s` берілген. Бос орындар мен әріп регистрін ескермегенде ол палиндром болса `Иә`, әйтпесе `Жоқ` деп қайтаратын `solve(s)` функциясын жазыңыз.\n\n**Мысал:** `solve('А роза упала на лапу Азора')` → `Иә`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "Алдымен s.toLowerCase().replaceAll(' ', '') жасап, содан кейін оны кері аударылған нұсқасымен салыстырыңыз.",
                    "starter": _js("solve(s)"),
                    "solution": {"javascript": "function solve(s) { const t = s.toLowerCase().replaceAll(' ', ''); return t === [...t].reverse().join('') ? 'Иә' : 'Жоқ'; }"},
                    "tests": [("solve('А роза упала на лапу Азора')", "Иә", False), ("solve('JavaScript')", "Жоқ", False), ("solve('Тот')", "Иә", True)],
                },
                {
                    "title": "Әріптерді санау",
                    "description": "Жол `s` және бір символ `ch` берілген. `ch` символының жолда неше рет кездесетінін (регистрге қарамай) қайтаратын `solve(s, ch)` функциясын жазыңыз.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Екі жолды да toLowerCase() жасап, for...of циклімен санаңыз.",
                    "starter": _js("solve(s, ch)"),
                    "solution": {"javascript": "function solve(s, ch) { const c = ch.toLowerCase(); return [...s.toLowerCase()].filter((x) => x === c).length; }"},
                    "tests": [("solve('Алматы', 'а')", "2", False), ("solve('Hello', 'z')", "0", True)],
                },
            ],
        },
        {
            "title": "Жоғары ретті функциялар",
            "description": "Функцияны аргумент ретінде беру, map/filter/reduce тізбегі, sort салыстырғышы, тұйықтама (closure)",
            "duration_minutes": 60,
            "theory": r"""# Жоғары ретті функциялар

**Жоғары ретті функция** — басқа функцияны аргумент ретінде қабылдайтын немесе функция қайтаратын функция.

```javascript
function applyTwice(fn, x) {
  return fn(fn(x));
}
applyTwice((x) => x * 3, 2);   // 18
```

## Әдістер тізбегі (chaining)

```javascript
const result = [1, 2, 3, 4, 5, 6]
  .filter((x) => x % 2 === 0)   // [2, 4, 6]
  .map((x) => x * x)            // [4, 16, 36]
  .reduce((s, x) => s + x, 0);  // 56
```

## sort және салыстырғыш

```javascript
const people = [{ name: "Дана", age: 22 }, { name: "Асқар", age: 19 }];
people.sort((a, b) => a.age - b.age);               // жасы бойынша
people.sort((a, b) => a.name.localeCompare(b.name)); // аты бойынша
```

## Тұйықтама (closure)

Ішкі функция сыртқы функцияның айнымалыларын «есте сақтайды»:

```javascript
function counter() {
  let count = 0;
  return () => ++count;
}
const next = counter();
next(); // 1
next(); // 2
```
""",
            "tasks": [
                {
                    "title": "Жұп сандардың квадраттарының қосындысы",
                    "description": "Сандар массиві `arr` берілген. Жұп элементтердің квадраттарының қосындысын `filter`, `map` және `reduce` арқылы есептейтін `solve(arr)` функциясын жазыңыз.\n\n**Мысал:** `solve([1, 2, 3, 4])` → `20`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "arr.filter(...).map(...).reduce((s, x) => s + x, 0)",
                    "starter": _js("solve(arr)"),
                    "solution": {"javascript": "function solve(a) { return a.filter((x) => x % 2 === 0).map((x) => x * x).reduce((s, x) => s + x, 0); }"},
                    "tests": [("solve([1, 2, 3, 4])", "20", False), ("solve([1, 3, 5])", "0", False), ("solve([-2, 10])", "104", True)],
                },
                {
                    "title": "Ұзын сөздер",
                    "description": "Сөздер массиві `words` берілген. 3 әріптен ұзын сөздерді алфавит ретімен сұрыптап, үтір арқылы біріктірілген жол түрінде қайтаратын `solve(words)` функциясын жазыңыз.\n\n**Мысал:** `solve(['үй', 'мектеп', 'кітап', 'ат'])` → `кітап,мектеп`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "filter(w => w.length > 3), содан кейін sort((a, b) => a.localeCompare(b)) және join(',').",
                    "starter": _js("solve(words)"),
                    "solution": {"javascript": "function solve(w) { return w.filter((x) => x.length > 3).sort((a, b) => a.localeCompare(b)).join(','); }"},
                    "tests": [("solve(['үй', 'мектеп', 'кітап', 'ат'])", "кітап,мектеп", False), ("solve(['banana', 'kiwi', 'fig', 'apple'])", "apple,banana,kiwi", True)],
                },
                {
                    "title": "Функция композициясы",
                    "description": "`solve(x)` функциясының ішінде `compose(f, g)` көмекші функциясын жазыңыз: ол `x => f(g(x))` функциясын қайтарсын. Содан кейін `compose(double, inc)(x)` нәтижесін қайтарыңыз, мұндағы `double = x => x * 2`, `inc = x => x + 1`.\n\n**Мысал:** `solve(5)` → `12`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "const compose = (f, g) => (x) => f(g(x)); — функция қайтаратын функция.",
                    "starter": {"javascript": "function solve(x) {\n  const double = (n) => n * 2;\n  const inc = (n) => n + 1;\n  const compose = (f, g) => {\n    // Кодты осында жазыңыз\n  };\n  return compose(double, inc)(x);\n}\n"},
                    "solution": {"javascript": "function solve(x) { const compose = (f, g) => (y) => f(g(y)); return compose((n) => n * 2, (n) => n + 1)(x); }"},
                    "tests": [("solve(5)", "12", False), ("solve(0)", "2", True), ("solve(-1)", "0", True)],
                },
            ],
        },
    ],
}
