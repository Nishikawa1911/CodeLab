"""«C++ тілінде программалау» курсының мазмұны.

Компиляцияланатын тілдердегі тапсырмалар олимпиадалық стильде: тесттің
`input` мәні бағдарламаның stdin-іне беріледі, stdout `expected_output`-пен
салыстырылады. `solution` — оқытушыға арналған эталон шешім (дерекқорға
сақталмайды, тек тесттердің дұрыстығын тексеру үшін қолданылады).
"""

STARTER = """#include <iostream>
using namespace std;

int main() {
    // Кодты осында жазыңыз

    return 0;
}
"""

COURSE = {
    "title": "C++ тілінде программалау",
    "description": "C++ синтаксисі, енгізу-шығару, шарттар, циклдар, массивтер, vector, функциялар және рекурсия",
    "category": "C++",
    "icon": "⚙️",
    "cover_color": "from-sky-500 to-blue-700",
    "level": "beginner",
    "language": "cpp",
    "duration_weeks": 10,
    "rating": 4.7,
    "lessons": [
        {
            "title": "Енгізу-шығару және айнымалылар",
            "description": "C++ бағдарламасының құрылымы, cin/cout, деректер типтері, арифметикалық амалдар",
            "duration_minutes": 45,
            "theory": r"""# C++ бағдарламасының құрылымы

Әрбір C++ бағдарламасы `main()` функциясынан басталады:

```cpp
#include <iostream>   // енгізу-шығару кітапханасы
using namespace std;

int main() {
    cout << "Сәлем, әлем!" << endl;
    return 0;          // 0 — бағдарлама сәтті аяқталды
}
```

## Деректер типтері

| Тип | Мағынасы | Мысал |
|---|---|---|
| `int` | бүтін сан (≈ ±2·10⁹) | `int age = 18;` |
| `long long` | үлкен бүтін сан (≈ ±9·10¹⁸) | `long long big = 1e18;` |
| `double` | нақты сан | `double pi = 3.14;` |
| `char` | бір символ | `char c = 'A';` |
| `bool` | ақиқат/жалған | `bool ok = true;` |
| `string` | мәтін (`#include <string>`) | `string name = "Асқар";` |

## Енгізу және шығару

```cpp
int a, b;
cin >> a >> b;              // бос орын немесе жаңа жол арқылы бөлінген екі сан
cout << a + b << "\n";     // нәтижені шығару
```

## Арифметикалық амалдар

`+ - * /` және `%` (бөлгендегі қалдық). Екі бүтін санды бөлгенде нәтиже де бүтін болады:
`7 / 2 == 3`, ал `7 % 2 == 1`. Нақты нәтиже керек болса: `7.0 / 2 == 3.5`.

> **Кеңес:** сандар үлкен болуы мүмкін болса, `int` орнына `long long` қолданыңыз.
""",
            "tasks": [
                {
                    "title": "Тіктөртбұрыштың ауданы мен периметрі",
                    "description": "Тіктөртбұрыштың екі қабырғасы `a` және `b` (бүтін сандар) бір жолда берілген. Алдымен ауданын, сосын периметрін бос орын арқылы шығарыңыз.\n\n**Мысал:** кіріс `3 4` → шығыс `12 14`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "Аудан = a * b, периметр = 2 * (a + b). Үлкен сандар үшін long long қолданыңыз.",
                    "starter": {"cpp": STARTER},
                    "solution": {"cpp": "#include <iostream>\nusing namespace std;\nint main(){ long long a,b; cin>>a>>b; cout<<a*b<<\" \"<<2*(a+b)<<\"\\n\"; }"},
                    "tests": [("3 4", "12 14", False), ("1 1", "1 4", False), ("100000 300000", "30000000000 800000", True)],
                },
                {
                    "title": "Секундтарды уақытқа айналдыру",
                    "description": "Тәулік басынан өткен секундтар саны `n` (0 ≤ n < 86400) берілген. Уақытты `H:MM:SS` форматында шығарыңыз (минут пен секунд әрқашан екі цифрмен).\n\n**Мысал:** `3725` → `1:02:05`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "Сағат = n / 3600, минут = n % 3600 / 60, секунд = n % 60. Санның алдына 0 қосу үшін: if (m < 10) cout << 0;",
                    "starter": {"cpp": STARTER},
                    "solution": {"cpp": "#include <iostream>\nusing namespace std;\nint main(){ int n; cin>>n; int h=n/3600,m=n%3600/60,s=n%60; cout<<h<<':'<<(m<10?\"0\":\"\")<<m<<':'<<(s<10?\"0\":\"\")<<s<<\"\\n\"; }"},
                    "tests": [("3725", "1:02:05", False), ("0", "0:00:00", False), ("86399", "23:59:59", True), ("600", "0:10:00", True)],
                },
            ],
        },
        {
            "title": "Шартты операторлар және циклдар",
            "description": "if / else, switch, for, while, do-while, break және continue",
            "duration_minutes": 55,
            "theory": r"""# Шартты операторлар

```cpp
if (x > 0) {
    cout << "оң";
} else if (x < 0) {
    cout << "теріс";
} else {
    cout << "нөл";
}
```

Салыстыру амалдары: `==  !=  <  >  <=  >=`. Логикалық амалдар: `&&` (және), `||` (немесе), `!` (емес).

## switch

```cpp
switch (day) {
    case 6: case 7: cout << "демалыс"; break;
    default:        cout << "жұмыс күні";
}
```

# Циклдар

```cpp
for (int i = 1; i <= n; i++) {   // санауышы бар цикл
    cout << i << " ";
}

while (n > 0) {                   // шарт ақиқат болғанша қайталанады
    sum += n % 10;                // соңғы цифр
    n /= 10;                      // соңғы цифрды алып тастау
}
```

* `break` — циклды бірден тоқтатады;
* `continue` — келесі итерацияға өтеді.

> **Типтік қате:** `if (x = 5)` — бұл салыстыру емес, меншіктеу! Салыстыру үшін `==` жазыңыз.
""",
            "tasks": [
                {
                    "title": "Жұп па, тақ па?",
                    "description": "Бүтін сан `n` берілген. Ол жұп болса `Жұп`, тақ болса `Тақ` деп шығарыңыз.",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "n % 2 == 0 болса, сан жұп. Теріс сандарды да ескеріңіз: -3 % 2 == -1.",
                    "starter": {"cpp": STARTER},
                    "solution": {"cpp": "#include <iostream>\nusing namespace std;\nint main(){ long long n; cin>>n; cout<<(n%2==0?\"Жұп\":\"Тақ\")<<\"\\n\"; }"},
                    "tests": [("4", "Жұп", False), ("7", "Тақ", False), ("-3", "Тақ", True), ("0", "Жұп", True)],
                },
                {
                    "title": "Цифрлар қосындысы",
                    "description": "Теріс емес бүтін сан `n` (n ≤ 10¹⁸) берілген. Оның цифрларының қосындысын шығарыңыз.\n\n**Мысал:** `12345` → `15`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "while циклінде n % 10 арқылы соңғы цифрды алып, n /= 10 арқылы оны алып тастаңыз.",
                    "starter": {"cpp": STARTER},
                    "solution": {"cpp": "#include <iostream>\nusing namespace std;\nint main(){ unsigned long long n; cin>>n; int s=0; while(n){s+=n%10;n/=10;} cout<<s<<\"\\n\"; }"},
                    "tests": [("12345", "15", False), ("0", "0", False), ("999999999999999999", "162", True)],
                },
                {
                    "title": "FizzBuzz",
                    "description": "Сан `n` берілген. 1-ден n-ге дейінгі сандарды әр жолға шығарыңыз, бірақ 3-ке еселі сандардың орнына `Fizz`, 5-ке еселілердің орнына `Buzz`, ал 15-ке еселілердің орнына `FizzBuzz` деп жазыңыз.",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "Алдымен 15-ке бөлінуін тексеріңіз, әйтпесе 15 саны үшін тек Fizz шығып қалады.",
                    "starter": {"cpp": STARTER},
                    "solution": {"cpp": "#include <iostream>\nusing namespace std;\nint main(){ int n; cin>>n; for(int i=1;i<=n;i++){ if(i%15==0) cout<<\"FizzBuzz\"; else if(i%3==0) cout<<\"Fizz\"; else if(i%5==0) cout<<\"Buzz\"; else cout<<i; cout<<\"\\n\"; } }"},
                    "tests": [("5", "1\n2\nFizz\n4\nBuzz", False), ("15", "1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz", True)],
                },
            ],
        },
        {
            "title": "Массивтер және vector",
            "description": "Статикалық массивтер, vector, элементтерді аралау және сұрыптау",
            "duration_minutes": 60,
            "theory": r"""# Массивтер

Массив — бір типті элементтердің тізбегі. Индекстер **0-ден** басталады.

```cpp
int a[5] = {3, 1, 4, 1, 5};
cout << a[0];          // 3
```

# vector — өлшемі өзгеретін массив

```cpp
#include <vector>
#include <algorithm>

int n;
cin >> n;
vector<int> v(n);            // n элементтен тұратын vector
for (int i = 0; i < n; i++) cin >> v[i];

v.push_back(10);             // соңына қосу
cout << v.size();            // элементтер саны

for (int x : v) cout << x << " ";   // range-for арқылы аралау

sort(v.begin(), v.end());    // өсу ретімен сұрыптау
int mx = *max_element(v.begin(), v.end());
```

> **Есте сақтаңыз:** `v[n]` — шекарадан тыс элемент! Соңғы элемент — `v[n - 1]`.
""",
            "tasks": [
                {
                    "title": "Ең үлкен және ең кіші элемент",
                    "description": "Бірінші жолда `n` (1 ≤ n ≤ 1000), екінші жолда n бүтін сан берілген. Ең үлкен және ең кіші элементті бос орын арқылы шығарыңыз.\n\n**Мысал:** `5` / `3 9 -2 7 4` → `9 -2`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "mx мен mn айнымалыларын бірінші элементпен бастап, қалғандарымен салыстырыңыз.",
                    "starter": {"cpp": STARTER},
                    "solution": {"cpp": "#include <iostream>\n#include <vector>\n#include <algorithm>\nusing namespace std;\nint main(){ int n; cin>>n; vector<long long> v(n); for(auto&x:v) cin>>x; cout<<*max_element(v.begin(),v.end())<<\" \"<<*min_element(v.begin(),v.end())<<\"\\n\"; }"},
                    "tests": [("5\n3 9 -2 7 4", "9 -2", False), ("1\n42", "42 42", False), ("4\n-5 -1 -10 -3", "-1 -10", True)],
                },
                {
                    "title": "Сандарды сұрыптау",
                    "description": "Бірінші жолда `n`, екінші жолда n бүтін сан берілген. Оларды өсу ретімен бос орын арқылы шығарыңыз.",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "#include <algorithm> қосып, sort(v.begin(), v.end()) қолданыңыз. Немесе көпіршікті сұрыптауды өзіңіз жазып көріңіз.",
                    "starter": {"cpp": STARTER},
                    "solution": {"cpp": "#include <iostream>\n#include <vector>\n#include <algorithm>\nusing namespace std;\nint main(){ int n; cin>>n; vector<int> v(n); for(auto&x:v) cin>>x; sort(v.begin(),v.end()); for(int i=0;i<n;i++) cout<<v[i]<<(i+1<n?\" \":\"\\n\"); }"},
                    "tests": [("5\n5 3 1 4 2", "1 2 3 4 5", False), ("3\n0 -1 -1", "-1 -1 0", True)],
                },
                {
                    "title": "Екінші ең үлкен сан",
                    "description": "Бірінші жолда `n`, екінші жолда n бүтін сан берілген. Ең үлкен мәннен кейінгі **екінші ең үлкен әртүрлі** мәнді шығарыңыз. Ондай мән әрқашан бар деп есептеңіз.\n\n**Мысал:** `5 5 3 1` → `3`",
                    "difficulty": "medium",
                    "points": 20,
                    "hint": "Екі айнымалы ұстаңыз: first және second. Жаңа сан first-тен үлкен болса, second = first, first = x. Тең мәндерді өткізіп жіберіңіз.",
                    "starter": {"cpp": STARTER},
                    "solution": {"cpp": "#include <iostream>\n#include <set>\nusing namespace std;\nint main(){ int n; cin>>n; set<long long> s; for(int i=0;i<n;i++){long long x; cin>>x; s.insert(x);} auto it=s.rbegin(); ++it; cout<<*it<<\"\\n\"; }"},
                    "tests": [("4\n5 5 3 1", "3", False), ("5\n1 2 3 4 5", "4", False), ("6\n-1 -1 -2 -2 -1 -3", "-2", True)],
                },
            ],
        },
        {
            "title": "Функциялар және рекурсия",
            "description": "Функция жариялау, параметрлер (мән және сілтеме арқылы), рекурсия",
            "duration_minutes": 60,
            "theory": r"""# Функциялар

Функция — қайта қолдануға болатын код бөлігі.

```cpp
int square(int x) {          // қайтаратын тип, атауы, параметрлері
    return x * x;
}

void hello(string name) {    // void — ештеңе қайтармайды
    cout << "Сәлем, " << name << "\n";
}
```

## Мән және сілтеме арқылы беру

```cpp
void inc(int x)  { x++; }    // көшірме өзгереді, түпнұсқа өзгермейді
void inc(int& x) { x++; }    // & — сілтеме: түпнұсқа өзгереді
```

# Рекурсия

Рекурсия — функцияның өзін-өзі шақыруы. Оның міндетті түрде **тоқтау шарты** (базалық жағдайы) болуы керек:

```cpp
long long fact(int n) {
    if (n <= 1) return 1;        // базалық жағдай
    return n * fact(n - 1);      // рекурсивті қадам
}
```

Тоқтау шарты болмаса, бағдарлама стек толып (stack overflow) құлайды.
""",
            "tasks": [
                {
                    "title": "Факториал",
                    "description": "Сан `n` (0 ≤ n ≤ 20) берілген. `n!` мәнін шығарыңыз. Шешімді рекурсивті функция арқылы жазып көріңіз.\n\n**Мысал:** `5` → `120`",
                    "difficulty": "easy",
                    "points": 10,
                    "hint": "0! = 1. 20! int-ке сыймайды — long long қолданыңыз.",
                    "starter": {"cpp": "#include <iostream>\nusing namespace std;\n\nlong long fact(int n) {\n    // Кодты осында жазыңыз\n    return 1;\n}\n\nint main() {\n    int n;\n    cin >> n;\n    cout << fact(n) << endl;\n    return 0;\n}\n"},
                    "solution": {"cpp": "#include <iostream>\nusing namespace std;\nlong long fact(int n){ return n<=1?1:n*fact(n-1);} int main(){int n;cin>>n;cout<<fact(n)<<endl;}"},
                    "tests": [("5", "120", False), ("0", "1", False), ("20", "2432902008176640000", True)],
                },
                {
                    "title": "Жай сандар",
                    "description": "Сан `n` (2 ≤ n ≤ 10000) берілген. n-нен аспайтын барлық жай сандарды бос орын арқылы шығарыңыз.\n\n**Мысал:** `10` → `2 3 5 7`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "bool isPrime(int x) функциясын жазыңыз: x-ті 2-ден √x-ке дейінгі сандарға бөліп тексеріңіз (i * i <= x).",
                    "starter": {"cpp": "#include <iostream>\nusing namespace std;\n\nbool isPrime(int x) {\n    // Кодты осында жазыңыз\n    return false;\n}\n\nint main() {\n    int n;\n    cin >> n;\n    // isPrime функциясын қолданыңыз\n    return 0;\n}\n"},
                    "solution": {"cpp": "#include <iostream>\nusing namespace std;\nbool p(int x){ if(x<2) return false; for(int i=2;i*i<=x;i++) if(x%i==0) return false; return true;} int main(){int n;cin>>n; bool f=true; for(int i=2;i<=n;i++) if(p(i)){ if(!f) cout<<' '; cout<<i; f=false;} cout<<\"\\n\";}"},
                    "tests": [("10", "2 3 5 7", False), ("2", "2", False), ("30", "2 3 5 7 11 13 17 19 23 29", True)],
                },
                {
                    "title": "Палиндром сөз",
                    "description": "Бір жолда латын әріптерінен тұратын сөз берілген. Ол палиндром болса (солдан оңға және оңнан солға бірдей оқылса) `YES`, әйтпесе `NO` деп шығарыңыз.\n\n**Мысал:** `level` → `YES`",
                    "difficulty": "medium",
                    "points": 15,
                    "hint": "Екі индекс ұстаңыз: i = 0 және j = s.size() - 1, оларды бір-біріне қарай жылжытып, s[i] мен s[j]-ді салыстырыңыз.",
                    "starter": {"cpp": "#include <iostream>\n#include <string>\nusing namespace std;\n\nbool isPalindrome(const string& s) {\n    // Кодты осында жазыңыз\n    return false;\n}\n\nint main() {\n    string s;\n    cin >> s;\n    cout << (isPalindrome(s) ? \"YES\" : \"NO\") << endl;\n    return 0;\n}\n"},
                    "solution": {"cpp": "#include <iostream>\n#include <string>\nusing namespace std;\nint main(){string s;cin>>s; string r(s.rbegin(),s.rend()); cout<<(s==r?\"YES\":\"NO\")<<endl;}"},
                    "tests": [("level", "YES", False), ("code", "NO", False), ("a", "YES", True), ("abba", "YES", True)],
                },
            ],
        },
    ],
}
