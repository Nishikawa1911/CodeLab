"""«Java тілінде программалау» курсының мазмұны (тесттер stdin/stdout арқылы).

Java-да класс міндетті түрде `Main` деп аталуы керек (файл Main.java ретінде
компиляцияланады).
"""

STARTER = """import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        // Кодты осында жазыңыз
    }
}
"""

COURSE = {
    "title": "Java тілінде программалау",
    "description": "Java негіздері: бағдарлама құрылымы, Scanner, шарттар, циклдар, массивтер және String әдістері",
    "category": "Java",
    "icon": "☕",
    "cover_color": "from-orange-500 to-red-600",
    "level": "beginner",
    "language": "java",
    "duration_weeks": 8,
    "rating": 4.5,
    "lessons": [
        {
            "title": "Java бағдарламасының құрылымы",
            "description": "Main класы, main әдісі, Scanner арқылы енгізу, System.out арқылы шығару",
            "duration_minutes": 45,
            "theory": r"""# Java бағдарламасының құрылымы

Java-да барлық код кластың ішінде жазылады. Бағдарлама `main` әдісінен басталады:

```java
public class Main {
    public static void main(String[] args) {
        System.out.println("Сәлем, әлем!");
    }
}
```

> CodeLab-та класс міндетті түрде **`Main`** деп аталуы керек.

## Деректер типтері

`int`, `long`, `double`, `boolean`, `char` — қарапайым (примитив) типтер; `String` — мәтін (объект).

## Scanner арқылы енгізу

```java
import java.util.Scanner;

Scanner sc = new Scanner(System.in);
int a = sc.nextInt();          // бүтін сан
long b = sc.nextLong();        // үлкен бүтін сан
double d = sc.nextDouble();    // нақты сан
String w = sc.next();          // бір сөз
String line = sc.nextLine();   // бүкіл жол
```

## Шығару

```java
System.out.println(a + b);             // жаңа жолмен
System.out.print("жол соңы жоқ ");
System.out.printf("%.2f%n", 3.14159);  // форматпен: 3.14
```
""",
            "tasks": [
                {
                    "title": "Екі санның қосындысы",
                    "description": "Бір жолда екі бүтін сан `a` және `b` (|a|, |b| ≤ 10¹⁸ / 2) берілген. Олардың қосындысын шығарыңыз.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Сандар үлкен болуы мүмкін — sc.nextLong() қолданыңыз.",
                    "starter": {"java": STARTER},
                    "solution": {"java": "import java.util.*;\npublic class Main{ public static void main(String[] x){ Scanner s=new Scanner(System.in); System.out.println(s.nextLong()+s.nextLong()); } }"},
                    "tests": [("2 3", "5", False), ("-10 4", "-6", False), ("400000000000000000 100000000000000000", "500000000000000000", True)],
                },
                {
                    "title": "Цельсийден Фаренгейтке",
                    "description": "Температура Цельсий бойынша бүтін сан `c` түрінде берілген. Оны Фаренгейтке айналдырып, нүктеден кейін бір таңбамен шығарыңыз: F = C × 9 / 5 + 32.\n\n**Мысал:** `37` → `98.6`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Бүтін санға бөлмеу үшін 9.0 / 5 жазыңыз. Шығару: System.out.printf(Locale.US, \"%.1f%n\", f);",
                    "starter": {"java": STARTER},
                    "solution": {"java": "import java.util.*;\npublic class Main{ public static void main(String[] x){ Scanner s=new Scanner(System.in); int c=s.nextInt(); System.out.printf(Locale.US,\"%.1f%n\", c*9.0/5+32); } }"},
                    "tests": [("37", "98.6", False), ("100", "212.0", False), ("-40", "-40.0", True)],
                },
            ],
        },
        {
            "title": "Шарттар мен циклдар",
            "description": "if / else, логикалық амалдар, for, while, do-while",
            "duration_minutes": 50,
            "theory": r"""# Шарттар

```java
if (year % 400 == 0 || (year % 4 == 0 && year % 100 != 0)) {
    System.out.println("Кібісе жыл");
} else {
    System.out.println("Кәдімгі жыл");
}
```

Логикалық амалдар: `&&` (және), `||` (немесе), `!` (емес).

# Циклдар

```java
for (int i = 0; i < n; i++) { ... }

while (n > 0) {
    int digit = n % 10;   // соңғы цифр
    n /= 10;
}

do {
    // кем дегенде бір рет орындалады
} while (шарт);
```

> **Ескерту:** Java-да жолдарды `==` арқылы емес, `s.equals("мәтін")` арқылы салыстырыңыз.
""",
            "tasks": [
                {
                    "title": "Кібісе жыл",
                    "description": "Жыл `y` берілген. Ол кібісе жыл болса `Иә`, әйтпесе `Жоқ` деп шығарыңыз.\n\nЖыл кібісе: 400-ге бөлінсе, немесе 4-ке бөлініп, 100-ге бөлінбесе.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Шарт: (y % 400 == 0) || (y % 4 == 0 && y % 100 != 0).",
                    "starter": {"java": STARTER},
                    "solution": {"java": "import java.util.*;\npublic class Main{ public static void main(String[] x){ int y=new Scanner(System.in).nextInt(); System.out.println((y%400==0||(y%4==0&&y%100!=0))?\"Иә\":\"Жоқ\"); } }"},
                    "tests": [("2024", "Иә", False), ("1900", "Жоқ", False), ("2000", "Иә", True), ("2023", "Жоқ", True)],
                },
                {
                    "title": "Санды кері аудару",
                    "description": "Натурал сан `n` берілген. Оның цифрларын кері ретпен жазғанда шығатын санды шығарыңыз (алдыңғы нөлдер жазылмайды).\n\n**Мысал:** `1230` → `321`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "rev = rev * 10 + n % 10; n /= 10; — n нөлге тең болғанша қайталаңыз.",
                    "starter": {"java": STARTER},
                    "solution": {"java": "import java.util.*;\npublic class Main{ public static void main(String[] x){ long n=new Scanner(System.in).nextLong(),r=0; while(n>0){r=r*10+n%10;n/=10;} System.out.println(r); } }"},
                    "tests": [("1230", "321", False), ("7", "7", False), ("1000000", "1", True), ("987654321", "123456789", True)],
                },
            ],
        },
        {
            "title": "Массивтер және жолдар",
            "description": "Массив жариялау, аралау, String әдістері: length, charAt, split, toLowerCase",
            "duration_minutes": 60,
            "theory": r"""# Массивтер

```java
int n = sc.nextInt();
int[] a = new int[n];
for (int i = 0; i < n; i++) a[i] = sc.nextInt();

int sum = 0;
for (int x : a) sum += x;      // for-each

java.util.Arrays.sort(a);       // сұрыптау
```

# String әдістері

```java
String s = "Hello World";
s.length();              // 11
s.charAt(0);             // 'H'
s.toLowerCase();         // "hello world"
s.contains("World");     // true
s.split(" ");            // ["Hello", "World"]
s.trim();                // басы мен соңындағы бос орындарды алып тастау
```

Символдарды аралау:

```java
for (char c : s.toCharArray()) {
    if ("aeiou".indexOf(c) >= 0) count++;
}
```
""",
            "tasks": [
                {
                    "title": "Дауысты әріптер саны",
                    "description": "Бір жолда латын әріптері мен бос орындардан тұратын мәтін берілген. Ондағы дауысты әріптер (`a e i o u`, бас әріптер де) санын шығарыңыз.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Жолды sc.nextLine() арқылы оқып, toLowerCase() жасаңыз да, әр символды \"aeiou\".indexOf(c) арқылы тексеріңіз.",
                    "starter": {"java": STARTER},
                    "solution": {"java": "import java.util.*;\npublic class Main{ public static void main(String[] x){ String s=new Scanner(System.in).nextLine().toLowerCase(); int c=0; for(char ch: s.toCharArray()) if(\"aeiou\".indexOf(ch)>=0) c++; System.out.println(c); } }"},
                    "tests": [("Hello World", "3", False), ("rhythm", "0", False), ("AEIOU aeiou", "10", True)],
                },
                {
                    "title": "Сөздер саны",
                    "description": "Бір жолда мәтін берілген. Ондағы сөздер санын шығарыңыз. Сөздер бір немесе бірнеше бос орын арқылы бөлінген.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "s.trim().split(\"\\\\s+\") — бір немесе бірнеше бос орын бойынша бөледі. Бос жолды ескеріңіз.",
                    "starter": {"java": STARTER},
                    "solution": {"java": "import java.util.*;\npublic class Main{ public static void main(String[] x){ Scanner sc=new Scanner(System.in); String s=sc.hasNextLine()?sc.nextLine().trim():\"\"; System.out.println(s.isEmpty()?0:s.split(\"\\\\s+\").length); } }"},
                    "tests": [("Java тілі өте қызық", "4", False), ("  бір   екі  ", "2", True)],
                },
                {
                    "title": "Жұп элементтердің қосындысы",
                    "description": "Бірінші жолда `n`, екінші жолда n бүтін сан берілген. Жұп сандардың қосындысын шығарыңыз.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "x % 2 == 0 шартын тексеріңіз (теріс жұп сандар да жұп!).",
                    "starter": {"java": STARTER},
                    "solution": {"java": "import java.util.*;\npublic class Main{ public static void main(String[] x){ Scanner s=new Scanner(System.in); int n=s.nextInt(); long t=0; for(int i=0;i<n;i++){ long v=s.nextLong(); if(v%2==0) t+=v; } System.out.println(t); } }"},
                    "tests": [("5\n1 2 3 4 5", "6", False), ("4\n-2 -3 7 10", "8", True)],
                },
            ],
        },
    ],
}
