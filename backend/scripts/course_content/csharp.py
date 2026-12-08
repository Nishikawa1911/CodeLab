"""«C# тілінде программалау» курсының мазмұны (тесттер stdin/stdout арқылы)."""

def _fib(n: int) -> str:
    a, b, out = 0, 1, []
    for _ in range(n):
        out.append(str(a))
        a, b = b, a + b
    return " ".join(out)


STARTER = """using System;

class Program
{
    static void Main()
    {
        // Кодты осында жазыңыз
    }
}
"""

STARTER_NUMS = """using System;
using System.Linq;

class Program
{
    static void Main()
    {
        int n = int.Parse(Console.ReadLine());
        int[] a = Console.ReadLine().Split(' ', StringSplitOptions.RemoveEmptyEntries).Select(int.Parse).ToArray();
        // Кодты осында жазыңыз
    }
}
"""

COURSE = {
    "title": "C# тілінде программалау",
    "description": "C# және .NET негіздері: Console, деректер типтері, шарттар, циклдар, массивтер, List<T>, кластар және ООП",
    "category": "C#",
    "icon": "🟣",
    "cover_color": "from-violet-500 to-purple-700",
    "level": "beginner",
    "language": "csharp",
    "duration_weeks": 10,
    "rating": 4.6,
    "lessons": [
        {
            "title": "Console және деректер типтері",
            "description": "C# бағдарламасының құрылымы, Console.ReadLine / WriteLine, типтер, түрлендіру",
            "duration_minutes": 45,
            "theory": r"""# C# бағдарламасының құрылымы

```csharp
using System;

class Program
{
    static void Main()
    {
        Console.WriteLine("Сәлем, әлем!");
    }
}
```

## Негізгі типтер

| Тип | Мағынасы | Мысал |
|---|---|---|
| `int` | бүтін сан | `int age = 18;` |
| `long` | үлкен бүтін сан | `long big = 10000000000;` |
| `double` | нақты сан | `double pi = 3.14;` |
| `bool` | ақиқат/жалған | `bool ok = true;` |
| `char` | символ | `char c = 'A';` |
| `string` | мәтін | `string name = "Айжан";` |

## Енгізу және түрлендіру

`Console.ReadLine()` әрқашан **жол (string)** қайтарады, сондықтан санға түрлендіру керек:

```csharp
int n = int.Parse(Console.ReadLine());

// бір жолдағы бірнеше сан: "3 4"
string[] parts = Console.ReadLine().Split(' ');
int a = int.Parse(parts[0]);
int b = int.Parse(parts[1]);
```

## Жолды интерполяциялау

```csharp
string name = "Айжан";
Console.WriteLine($"Сәлем, {name}! Сенің жасың: {age}");
```

> **Ескерту:** нақты сандарды шығарғанда кейбір компьютерлерде үтір (3,5) шығады. Нүкте керек болса:
> `x.ToString("F2", System.Globalization.CultureInfo.InvariantCulture)`.
""",
            "tasks": [
                {
                    "title": "Сәлемдесу",
                    "description": "Бір жолда адамның аты берілген. `Сәлем, <аты>!` деп шығарыңыз.\n\n**Мысал:** `Айжан` → `Сәлем, Айжан!`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "string name = Console.ReadLine(); содан кейін $\"Сәлем, {name}!\" интерполяциясын қолданыңыз.",
                    "starter": {"csharp": STARTER},
                    "solution": {"csharp": "using System;\nclass Program{ static void Main(){ string n=Console.ReadLine(); Console.WriteLine($\"Сәлем, {n}!\"); } }"},
                    "tests": [("Айжан", "Сәлем, Айжан!", False), ("Dias", "Сәлем, Dias!", True)],
                },
                {
                    "title": "Үш санның орташа мәні",
                    "description": "Бір жолда үш бүтін сан берілген. Олардың орташа арифметикалық мәнін **нүктеден кейін 2 таңбамен** шығарыңыз.\n\n**Мысал:** `1 2 4` → `2.33`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "Қосындыны 3.0-ге бөліңіз (3-ке емес!), ал шығарғанда ToString(\"F2\", CultureInfo.InvariantCulture) қолданыңыз.",
                    "starter": {"csharp": STARTER},
                    "solution": {"csharp": "using System;\nusing System.Globalization;\nusing System.Linq;\nclass Program{ static void Main(){ var a=Console.ReadLine().Split(' ',StringSplitOptions.RemoveEmptyEntries).Select(long.Parse).ToArray(); double avg=(a[0]+a[1]+a[2])/3.0; Console.WriteLine(avg.ToString(\"F2\",CultureInfo.InvariantCulture)); } }"},
                    "tests": [("1 2 4", "2.33", False), ("5 5 5", "5.00", False), ("-1 0 2", "0.33", True)],
                },
            ],
        },
        {
            "title": "Шарттар мен циклдар",
            "description": "if / else, тернарлы оператор, switch, for, while, foreach",
            "duration_minutes": 55,
            "theory": r"""# Шартты операторлар

```csharp
if (score >= 90)
    Console.WriteLine("Өте жақсы");
else if (score >= 70)
    Console.WriteLine("Жақсы");
else
    Console.WriteLine("Қанағаттанарлық");

string parity = n % 2 == 0 ? "жұп" : "тақ";   // тернарлы оператор
```

## switch өрнегі (C# 8+)

```csharp
string name = day switch
{
    1 => "Дүйсенбі",
    6 or 7 => "Демалыс",
    _ => "Жұмыс күні"
};
```

# Циклдар

```csharp
for (int i = 1; i <= 10; i++)
    Console.WriteLine($"{n} x {i} = {n * i}");

int sum = 0;
while (n > 0) { sum += n % 10; n /= 10; }

foreach (int x in numbers)
    Console.Write(x + " ");
```
""",
            "tasks": [
                {
                    "title": "Үш санның ең үлкені",
                    "description": "Бір жолда үш бүтін сан берілген. Ең үлкенін шығарыңыз.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Math.Max(a, Math.Max(b, c)) немесе if операторларын қолданыңыз.",
                    "starter": {"csharp": STARTER},
                    "solution": {"csharp": "using System;\nusing System.Linq;\nclass Program{ static void Main(){ Console.WriteLine(Console.ReadLine().Split(' ',StringSplitOptions.RemoveEmptyEntries).Select(long.Parse).Max()); } }"},
                    "tests": [("3 9 4", "9", False), ("-5 -2 -7", "-2", False), ("7 7 7", "7", True)],
                },
                {
                    "title": "Көбейту кестесі",
                    "description": "Сан `n` берілген. Оның 1-ден 10-ға дейінгі көбейту кестесін `n x i = нәтиже` форматында әр жолға шығарыңыз.\n\n**Мысал** (`7` үшін алғашқы жолдар): `7 x 1 = 7`, `7 x 2 = 14`, ...",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "for (int i = 1; i <= 10; i++) циклінде $\"{n} x {i} = {n * i}\" шығарыңыз.",
                    "starter": {"csharp": STARTER},
                    "solution": {"csharp": "using System;\nclass Program{ static void Main(){ int n=int.Parse(Console.ReadLine()); for(int i=1;i<=10;i++) Console.WriteLine($\"{n} x {i} = {n*i}\"); } }"},
                    "tests": [
                        ("7", "\n".join(f"7 x {i} = {7 * i}" for i in range(1, 11)), False),
                        ("12", "\n".join(f"12 x {i} = {12 * i}" for i in range(1, 11)), True),
                    ],
                },
                {
                    "title": "Фибоначчи сандары",
                    "description": "Сан `n` (1 ≤ n ≤ 50) берілген. Фибоначчи тізбегінің алғашқы n мүшесін бос орын арқылы шығарыңыз. Тізбек 0 және 1-ден басталады.\n\n**Мысал:** `7` → `0 1 1 2 3 5 8`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "a = 0, b = 1 айнымалыларын ұстап, әр қадамда (a, b) = (b, a + b). 50-мүше int-ке сыймайды — long қолданыңыз.",
                    "starter": {"csharp": STARTER},
                    "solution": {"csharp": "using System;\nusing System.Collections.Generic;\nclass Program{ static void Main(){ int n=int.Parse(Console.ReadLine()); long a=0,b=1; var r=new List<string>(); for(int i=0;i<n;i++){ r.Add(a.ToString()); (a,b)=(b,a+b);} Console.WriteLine(string.Join(\" \",r)); } }"},
                    "tests": [("7", "0 1 1 2 3 5 8", False), ("1", "0", False), ("50", _fib(50), True)],
                },
            ],
        },
        {
            "title": "Массивтер және List<T>",
            "description": "Массив, List<T>, LINQ-тің қарапайым әдістері (Sum, Max, Where, Distinct)",
            "duration_minutes": 60,
            "theory": r"""# Массивтер

```csharp
int[] a = { 3, 1, 4, 1, 5 };
Console.WriteLine(a.Length);      // 5
Array.Sort(a);                    // 1 1 3 4 5
Array.Reverse(a);                 // 5 4 3 1 1
```

## Жолдан сандар массивін оқу

```csharp
using System.Linq;

int[] a = Console.ReadLine()
    .Split(' ', StringSplitOptions.RemoveEmptyEntries)
    .Select(int.Parse)
    .ToArray();
```

# List<T> — өлшемі өзгеретін тізім

```csharp
using System.Collections.Generic;

var list = new List<int>();
list.Add(10);
list.Add(20);
list.Remove(10);
Console.WriteLine(list.Count);    // 1
```

## LINQ қысқаша

```csharp
int sum = a.Sum();
int max = a.Max();
var even = a.Where(x => x % 2 == 0);    // жұп сандар
var uniq = a.Distinct();                // қайталанбайтындар
Console.WriteLine(string.Join(" ", even));
```
""",
            "tasks": [
                {
                    "title": "Оң сандар саны",
                    "description": "Бірінші жолда `n`, екінші жолда n бүтін сан берілген. Олардың ішінде нөлден үлкен сандар нешеу екенін шығарыңыз.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Циклмен санауыш қолданыңыз немесе a.Count(x => x > 0).",
                    "starter": {"csharp": STARTER_NUMS},
                    "solution": {"csharp": "using System;\nusing System.Linq;\nclass Program{ static void Main(){ Console.ReadLine(); Console.WriteLine(Console.ReadLine().Split(' ',StringSplitOptions.RemoveEmptyEntries).Select(int.Parse).Count(x=>x>0)); } }"},
                    "tests": [("6\n3 -1 0 5 -7 2", "3", False), ("3\n-1 -2 0", "0", True)],
                },
                {
                    "title": "Массивті кері аудару",
                    "description": "Бірінші жолда `n`, екінші жолда n бүтін сан берілген. Сандарды кері ретпен бос орын арқылы шығарыңыз.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Array.Reverse(a) немесе соңғы индекстен бастап кері цикл.",
                    "starter": {"csharp": STARTER_NUMS},
                    "solution": {"csharp": "using System;\nusing System.Linq;\nclass Program{ static void Main(){ Console.ReadLine(); var a=Console.ReadLine().Split(' ',StringSplitOptions.RemoveEmptyEntries); Array.Reverse(a); Console.WriteLine(string.Join(\" \",a)); } }"},
                    "tests": [("5\n1 2 3 4 5", "5 4 3 2 1", False), ("1\n7", "7", True)],
                },
                {
                    "title": "Қайталанбайтын элементтер",
                    "description": "Бірінші жолда `n`, екінші жолда n бүтін сан берілген. Әр мәнді бір рет қана, алғаш кездескен ретімен шығарыңыз.\n\n**Мысал:** `3 1 3 2 1` → `3 1 2`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "HashSet<int> арқылы бұрын кездескен сандарды белгілеңіз, немесе a.Distinct() қолданыңыз.",
                    "starter": {"csharp": STARTER_NUMS},
                    "solution": {"csharp": "using System;\nusing System.Linq;\nclass Program{ static void Main(){ Console.ReadLine(); Console.WriteLine(string.Join(\" \",Console.ReadLine().Split(' ',StringSplitOptions.RemoveEmptyEntries).Select(int.Parse).Distinct())); } }"},
                    "tests": [("5\n3 1 3 2 1", "3 1 2", False), ("4\n5 5 5 5", "5", True)],
                },
            ],
        },
        {
            "title": "Кластар мен объектілер (ООП)",
            "description": "Класс, конструктор, қасиеттер (properties), әдістер, инкапсуляция",
            "duration_minutes": 70,
            "theory": r"""# Класс және объект

**Класс** — объектінің сызбасы (шаблоны), ал **объект** — сол кластың нақты данасы.

```csharp
class Rectangle
{
    public int Width { get; }        // қасиет (property)
    public int Height { get; }

    public Rectangle(int w, int h)   // конструктор
    {
        Width = w;
        Height = h;
    }

    public int Area() => Width * Height;           // әдіс
    public int Perimeter() => 2 * (Width + Height);
}

var r = new Rectangle(3, 4);
Console.WriteLine(r.Area());    // 12
```

## Инкапсуляция

Объектінің ішкі күйін тек әдістер арқылы өзгертуге рұқсат береміз:

```csharp
class BankAccount
{
    private int balance;                    // сырттан қолжетімсіз
    public int Balance => balance;          // тек оқу үшін

    public void Deposit(int amount) => balance += amount;

    public bool Withdraw(int amount)
    {
        if (amount > balance) return false; // ақша жеткіліксіз
        balance -= amount;
        return true;
    }
}
```

ООП-тың төрт қағидасы: **инкапсуляция, мұрагерлік, полиморфизм, абстракция**.
""",
            "tasks": [
                {
                    "title": "Тіктөртбұрыш класы",
                    "description": "`Rectangle` класын аяқтаңыз: `Area()` және `Perimeter()` әдістерін жазыңыз. Бір жолда ені мен биіктігі берілген; `Ауданы: S, Периметрі: P` деп шығарыңыз.\n\n**Мысал:** `3 4` → `Ауданы: 12, Периметрі: 14`",
                    "difficulty": "easy",
                    "points": 15,
                    "hint": "Аудан = Width * Height, периметр = 2 * (Width + Height).",
                    "starter": {"csharp": "using System;\n\nclass Rectangle\n{\n    public int Width { get; }\n    public int Height { get; }\n\n    public Rectangle(int w, int h)\n    {\n        Width = w;\n        Height = h;\n    }\n\n    public int Area()\n    {\n        // Кодты осында жазыңыз\n        return 0;\n    }\n\n    public int Perimeter()\n    {\n        // Кодты осында жазыңыз\n        return 0;\n    }\n}\n\nclass Program\n{\n    static void Main()\n    {\n        string[] p = Console.ReadLine().Split(' ');\n        var r = new Rectangle(int.Parse(p[0]), int.Parse(p[1]));\n        Console.WriteLine($\"Ауданы: {r.Area()}, Периметрі: {r.Perimeter()}\");\n    }\n}\n"},
                    "solution": {"csharp": "using System;\nclass R{ public int W,H; public R(int w,int h){W=w;H=h;} public int A()=>W*H; public int P()=>2*(W+H);} class Program{ static void Main(){ var p=Console.ReadLine().Split(' '); var r=new R(int.Parse(p[0]),int.Parse(p[1])); Console.WriteLine($\"Ауданы: {r.A()}, Периметрі: {r.P()}\"); } }"},
                    "tests": [("3 4", "Ауданы: 12, Периметрі: 14", False), ("10 1", "Ауданы: 10, Периметрі: 22", True)],
                },
                {
                    "title": "Банк шоты",
                    "description": "`BankAccount` класын жазыңыз. Бірінші жолда бастапқы баланс, екінші жолда операциялар саны `n`, одан кейін n жолда `deposit X` немесе `withdraw X` операциялары берілген.\n\nЕгер шешуге ақша жеткіліксіз болса, `Қаражат жеткіліксіз` деп шығарып, операцияны орындамаңыз. Соңында `Баланс: X` деп шығарыңыз.",
                    "difficulty": "medium",
                    "points": 20,
                    "hint": "Withdraw әдісі bool қайтарсын: amount > balance болса false. Main ішінде false болса хабарлама шығарыңыз.",
                    "starter": {"csharp": "using System;\n\nclass BankAccount\n{\n    private int balance;\n\n    public BankAccount(int initial)\n    {\n        balance = initial;\n    }\n\n    public int Balance => balance;\n\n    public void Deposit(int amount)\n    {\n        // Кодты осында жазыңыз\n    }\n\n    public bool Withdraw(int amount)\n    {\n        // Кодты осында жазыңыз\n        return false;\n    }\n}\n\nclass Program\n{\n    static void Main()\n    {\n        var acc = new BankAccount(int.Parse(Console.ReadLine()));\n        int n = int.Parse(Console.ReadLine());\n        for (int i = 0; i < n; i++)\n        {\n            string[] op = Console.ReadLine().Split(' ');\n            // Операцияны орындаңыз\n        }\n        Console.WriteLine($\"Баланс: {acc.Balance}\");\n    }\n}\n"},
                    "solution": {"csharp": "using System;\nclass Program{ static void Main(){ int b=int.Parse(Console.ReadLine()); int n=int.Parse(Console.ReadLine()); for(int i=0;i<n;i++){ var o=Console.ReadLine().Split(' '); int x=int.Parse(o[1]); if(o[0]==\"deposit\") b+=x; else if(x>b) Console.WriteLine(\"Қаражат жеткіліксіз\"); else b-=x; } Console.WriteLine($\"Баланс: {b}\"); } }"},
                    "tests": [
                        ("100\n3\ndeposit 50\nwithdraw 30\nwithdraw 500", "Қаражат жеткіліксіз\nБаланс: 120", False),
                        ("0\n2\nwithdraw 1\ndeposit 5", "Қаражат жеткіліксіз\nБаланс: 5", True),
                    ],
                },
            ],
        },
    ],
}
