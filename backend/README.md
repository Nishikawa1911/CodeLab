# CodeLab Backend — «Программалау пәнінен виртуалды зертхана» REST API

Курстық жұмыстың Backend бөлігі. **Frontend** (React + TS + Vite) жобасымен толық
интеграцияға дайын.

## Технологиялар

- **Python 3.12+** / **FastAPI** — веб-framework
- **SQLAlchemy 2.0** — ORM
- **Alembic** — дерекқор миграциялары
- **PostgreSQL** — дерекқор
- **Pydantic v2** — валидация/схемалар
- **python-jose + passlib(bcrypt)** — JWT аутентификация
- **pytest** — тестілеу

## Архитектура

Жоба 3 қабатты (layered) архитектура бойынша құрылған:

```
Router (app/api/v1)       → HTTP сұраныс/жауап, валидация, RBAC тексеру
    ↓
Service (app/services)     → Бизнес-логика, транзакциялар, ережелер
    ↓
Repository (app/repositories) → Таза SQLAlchemy сұраныстары (CRUD)
    ↓
Model (app/models)         → SQLAlchemy ORM кестелері
```

Бұл бөліну тестілеуді жеңілдетеді (әр қабатты бөлек mock-таута болады) және
бизнес-логиканы HTTP-тен тәуелсіз етеді.

## Файлдық құрылым

```
backend/
├── alembic/                    # Дерекқор миграциялары
│   ├── versions/
│   └── env.py
├── app/
│   ├── main.py                 # Кіру нүктесі, CORS, роутерлер
│   ├── core/
│   │   ├── config.py           # .env негізіндегі баптаулар (Settings)
│   │   ├── database.py         # SQLAlchemy Engine/Session/Base
│   │   ├── security.py         # JWT, password hashing
│   │   ├── dependencies.py     # get_current_user, require_roles (RBAC)
│   │   └── exceptions.py       # Custom exceptions + handler-лер
│   ├── models/                 # SQLAlchemy модельдері
│   │   ├── user.py / course.py / lesson.py / task.py / submission.py
│   │   ├── enrollment.py / enums.py / mixins.py
│   ├── schemas/                # Pydantic схемалары (request/response)
│   ├── repositories/           # Дерекқор сұраныстары (CRUD)
│   ├── services/                # Бизнес-логика
│   │   ├── auth_service.py, user_service.py, course_service.py
│   │   ├── lesson_service.py, task_service.py, submission_service.py
│   │   ├── progress_service.py
│   ├── ai_assistant/             # AI Programming Assistant — ОҚШАУЛАНҒАН модуль (төменде толық)
│   │   ├── models.py, schemas.py, prompts.py, llm_client.py
│   │   ├── rate_limiter.py, mock_responses.py, service.py, router.py
│   ├── utils/
│   │   └── executors/           # Код орындау sandbox (subprocess/docker/judge0)
│   └── api/v1/                  # FastAPI роутерлері
│       ├── auth.py, users.py, courses.py, lessons.py
│       ├── tasks.py, submissions.py, progress.py
│       ├── ai.py                 # DEPRECATED shim → app.ai_assistant.router
├── scripts/
│   └── seed_data.py            # Демо деректермен дерекқорды толтыру
├── tests/                       # pytest тесттері (нақты Postgres-пен тексерілген)
├── requirements.txt
├── alembic.ini
├── .env.example
├── Dockerfile
└── docker-compose.yml
```

## Іске қосу (жергілікті, Docker-сіз)

```bash
# 1. Виртуалды орта
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Конфигурация
cp .env.example .env
# .env файлын ашып, PostgreSQL деректерін (POSTGRES_USER/PASSWORD/DB) өзіңізге
# сай баптаңыз. PostgreSQL алдын ала орнатылған және іске қосылған болуы керек.

# 3. Дерекқор кестелерін құру
alembic upgrade head

# 4. (Міндетті емес) Демо деректермен толтыру
python -m scripts.seed_data

# 5. Серверді іске қосу
uvicorn app.main:app --reload
```

Swagger құжаттамасы: **http://localhost:8000/docs**
ReDoc:               **http://localhost:8000/redoc**

## Іске қосу (Docker Compose арқылы)

```bash
cp .env.example .env
docker compose up --build
```

Бұл PostgreSQL контейнерін көтереді, миграцияларды автоматты қолданады және
API-ды `http://localhost:8000` мекенжайында іске қосады.

## Тестілеу

```bash
pytest tests/ -v
```

Тесттер нақты PostgreSQL дерекқорына қарсы жұмыс істейді (register → login →
курс/сабақ/тапсырма құру → код жіберу → прогресс есептеу толық сценарийі
қамтылған; барлығы 94 тест, барлығы өтеді).

## Курстар каталогы

`python -m scripts.seed_data` демо аккаунттармен бірге курстар каталогын да
толық толтырады (скрипттер идемпотентті, қайта іске қосу қауіпсіз):

| Курс | Тіл | Сабақ | Тапсырма |
|---|---|---|---|
| Python негіздері | Python | 5 | 16 |
| Алгоритмдер және деректер құрылымдары | Python | 3 | 8 |
| ООП негіздері (Python) | Python | 2 | 4 |
| JavaScript негіздері | JavaScript | 6 | 18 |
| C++ тілінде программалау | C++ | 4 | 11 |
| C# тілінде программалау | C# | 4 | 10 |
| Java тілінде программалау | Java | 3 | 7 |
| Алгоритмдеу негіздері | Python / JavaScript | 5 | 14 |

Жаңа курстардың мазмұны (Markdown теория, тапсырмалар, тесттер, эталон
шешімдер) `scripts/course_content/` бумасында. Оларды дерекқорға
`python -m scripts.seed_language_courses` жазады, ал
`tests/test_course_content.py` әр эталон шешімнің барлық тесттен өтетінін
тексереді.

## Демо аккаунттар (seed_data.py іске қосылғаннан кейін)

| Рөл       | Email             | Құпия сөз    |
|-----------|-------------------|--------------|
| Оқытушы   | teacher@edu.kz    | password123  |
| Студент   | student@edu.kz    | password123  |
| Әкімші    | admin@edu.kz      | password123  |

## API Endpoint-тер (қысқаша тізім)

### Authentication
| Method | Endpoint                    | Сипаттама                          |
|--------|------------------------------|-------------------------------------|
| POST   | `/api/v1/auth/register`      | Жаңа пайдаланушыны тіркеу           |
| POST   | `/api/v1/auth/login`         | Жүйеге кіру                         |
| POST   | `/api/v1/auth/refresh`       | Access токенді жаңарту              |
| POST   | `/api/v1/auth/logout`        | Жүйеден шығу                        |
| GET    | `/api/v1/auth/me`            | Ағымдағы профиль                    |

### Users
| Method | Endpoint                         | Сипаттама                         |
|--------|-----------------------------------|------------------------------------|
| GET    | `/api/v1/users/me`                | Өз профилім                        |
| PATCH  | `/api/v1/users/me`                | Профильді өңдеу                    |
| GET    | `/api/v1/users`                   | Барлық пайдаланушылар (әкімші)     |
| PATCH  | `/api/v1/users/{id}/role`         | Рөлді өзгерту (әкімші)             |
| DELETE | `/api/v1/users/{id}`              | Бұғаттау (әкімші)                  |

### Courses
| Method | Endpoint                               | Сипаттама                       |
|--------|------------------------------------------|-----------------------------------|
| GET    | `/api/v1/courses`                        | Барлық курстар                   |
| GET    | `/api/v1/courses/my`                     | Менің тіркелген курстарым        |
| GET    | `/api/v1/courses/{id}`                   | Курс туралы толық ақпарат        |
| POST   | `/api/v1/courses`                        | Курс құру (оқытушы)              |
| PATCH  | `/api/v1/courses/{id}`                   | Курсты өңдеу (авторы)            |
| DELETE | `/api/v1/courses/{id}`                   | Курсты жою (авторы)              |
| POST   | `/api/v1/courses/{id}/enroll`            | Курсқа тіркелу (студент)         |
| DELETE | `/api/v1/courses/{id}/enroll`            | Тіркелуді болдырмау              |

### Lessons / Tasks / Submissions / Progress / AI
| Method | Endpoint                          | Сипаттама                              |
|--------|-------------------------------------|------------------------------------------|
| GET    | `/api/v1/lessons?course_id=`        | Курс бойынша сабақтар                    |
| GET    | `/api/v1/tasks?lesson_id=`          | Сабақ бойынша тапсырмалар                |
| GET    | `/api/v1/tasks/{id}`                | Тапсырманың толық сипаттамасы            |
| POST   | `/api/v1/submissions`               | Код жіберу (`is_final`: орындау/тапсыру) |
| POST   | `/api/v1/submissions/execute`       | Еркін stdin-мен жай орындау (Input өрісі)|
| GET    | `/api/v1/progress`                  | Студенттің жалпы прогресі (Dashboard)    |

### AI Programming Assistant (`app/ai_assistant/`)
| Method | Endpoint                     | Функция                                                  |
|--------|-------------------------------|-----------------------------------------------------------|
| POST   | `/api/v1/ai/explain`          | 1) Explain Code — кодты жол-жолымен түсіндіру              |
| POST   | `/api/v1/ai/debug`            | 2) Debug Assistant — қатені талдау                         |
| POST   | `/api/v1/ai/hint`             | 3) Hint Generator — бағыттаушы кеңес (толық шешім бермейді)|
| POST   | `/api/v1/ai/review`           | 4) Code Review — код сапасы/құрылымы/тиімділігі            |
| POST   | `/api/v1/ai/algorithm`        | 5) Algorithm Explanation — алгоритмді түсіндіру            |
| POST   | `/api/v1/ai/complexity`       | 6) Complexity Analysis — Time/Space Complexity             |
| POST   | `/api/v1/ai/chat`             | 7) AI Chat — еркін сұрақ-жауап (тарихпен)                  |
| GET    | `/api/v1/ai/usage`            | Ағымдағы сағаттық лимит күйі                               |

Толық тізім мен сұраныс/жауап схемалары — **/docs** (Swagger UI) бетінде.

## AI Programming Assistant модулі

Модуль толығымен оқшауланған пакетте орналасқан — `app/ai_assistant/`:

```
app/ai_assistant/
├── models.py          # AIInteraction (тарих + rate-limit есептеу үшін PostgreSQL кестесі)
├── schemas.py          # AIMode enum + 7 функцияның әрқайсысына request/response схемасы
├── prompts.py          # Әр режимге system/user промпт шаблоны ("hint-first" ережесі осында)
├── llm_client.py        # LLM провайдерімен байланыс (mock / openai / anthropic)
├── mock_responses.py     # AI_API_KEY жоқ кезіндегі демо-жауаптар (graceful fallback)
├── rate_limiter.py      # Сағатына N сұраныс лимиті (PostgreSQL-ден санау, Redis керек емес)
└── router.py            # /api/v1/ai/... FastAPI endpoint-тері
```

**Жұмыс алгоритмі** (техникалық тапсырмада сұралғандай):
```
Студент кодты енгізеді
  → Frontend Backend-ке сұраныс жібереді (code, language, task_id, execution_output, error_message)
    → Backend тапсырма контекстін жинайды (Task.description — БД-дан)
      → rate limit тексеріледі (сағатына AI_RATE_LIMIT_PER_HOUR)
        → промпт құрылады (system + user, режимге сай)
          → AI провайдеріне сұраныс жіберіледі
            → провайдер қолжетімсіз болса — mock жауапқа graceful fallback
              → нәтиже ai_interactions кестесіне сақталады
                → AIResponse (answer, suggestions, is_partial_hint, remaining_requests) қайтарылады
```

**AI провайдерін қосу (`.env`):**

```ini
# AI_PROVIDER=mock болғанда API кілтісіз-ақ демо-жауаптар қайтарылады (әдепкі, қауіпсіз)
AI_PROVIDER=mock
AI_API_KEY=
AI_API_BASE_URL=
AI_MODEL=gpt-4o-mini
AI_RATE_LIMIT_PER_HOUR=30
```

Нақты LLM қосу үшін екі нұсқаның бірін таңдаңыз:

1. **OpenAI (немесе кез-келген OpenAI-үйлесімді API):**
   ```ini
   AI_PROVIDER=openai
   AI_API_KEY=sk-...
   AI_API_BASE_URL=https://api.openai.com/v1
   AI_MODEL=gpt-4o-mini
   ```
2. **Anthropic (Claude):**
   ```ini
   AI_PROVIDER=anthropic
   AI_API_KEY=sk-ant-...
   AI_API_BASE_URL=https://api.anthropic.com/v1
   AI_MODEL=claude-sonnet-4-5
   ```

`.env` өзгерткеннен кейін сервер жаңа мәндерді көру үшін бір рет қайта іске
қосылуы керек (`--reload` режимінде автоматты болады).

**Қауіпсіздік талаптары (толығымен орындалды):**
- AI API кілті тек `.env` файлында, backend ортасында сақталады — Frontend-ке
  ешқашан жіберілмейді (Frontend тек `/api/v1/ai/...` endpoint-терін ғана біледі).
- Барлық AI сұраныстары JWT арқылы аутентификацияланады (`get_current_user`).
- Пайдаланушыға сағатына `AI_RATE_LIMIT_PER_HOUR` (әдепкі 30) сұраныстан артық
  рұқсат етілмейді — асып кетсе, HTTP 429 (`AI_RATE_LIMIT_EXCEEDED`) қайтарылады.
- **Hint Generator** режимі студентке дайын толық шешімді (жұмыс істейтін
  кодты) ешқашан бірден бермейді — тек бағыттаушы кеңес береді
  (`app/ai_assistant/prompts.py` ішіндегі `_HINT_GUARD`, mock режимде де сақталады).
- LLM провайдері қолжетімсіз болса (желі қатесі, лимит, т.б.), қолданушы
  тәжірибесі үзілмес үшін жүйе автоматты түрде mock-жауапқа ауысады
  (`is_mock: true` жауапта белгіленеді).

## Код орындау sandbox (Virtual Lab) — Docker / Judge0 интеграциясы

Код орындау логикасы `app/utils/executors/` пакетінде, үш ауыстырылатын
backend түрінде іске асырылған (`.env`-дегі `CODE_EXECUTION_BACKEND`):

- **`subprocess`** (әдепкі) — ештеңе орнатудың қажеті жоқ, хост процесінде
  timeout-пен орындайды. Жылдам жергілікті демо үшін.
- **`docker`** — әр submission үшін оқшауланған, желісіз, RAM/CPU/PID
  лимитті Docker контейнерінде орындайды (нағыз sandbox).
- **`judge0`** — сыртқы [Judge0](https://github.com/judge0/judge0)
  қызметіне (REST API) жіберіп орындатады.

Автоматты бағалау статустары: `accepted`, `wrong_answer`,
`runtime_error`, `time_limit_exceeded`, `compilation_error`.

**Docker және Judge0-ды орнату мен қосудың толық нұсқаулығы:
[`docker/README.md`](docker/README.md).**

## Жауап форматы (бірыңғай конверт)

**Сәтті жауап:**
```json
{ "success": true, "data": { ... } }
```

**Қате жауап:**
```json
{
  "success": false,
  "error": { "code": "NOT_FOUND", "message": "Курс табылмады", "details": null }
}
```

## Frontend-пен интеграция

React Frontend-те `.env` файлына мынаны қосыңыз:

```
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Содан соң `mockData.ts` орнына `axios`/`fetch` арқылы осы endpoint-тарды
шақырып, токенді `Authorization: Bearer <access_token>` тақырыбында жіберу
жеткілікті — барлық жауап пішіні (`CourseWithProgress`, `TaskDetail`, т.б.)
Frontend типтеріне сәйкес жобаланған.

## Код орындау туралы маңызды ескертпе

`app/utils/code_executor.py` ішінде көрсетілгендей, қазіргі іске асыру
жергілікті subprocess арқылы жұмыс істейді: Python/JavaScript тапсырмалары
функция стилінде (`solve(...)`), ал C++ (g++), Java (javac/java) және C#
(Mono: mcs/mono) тапсырмалары олимпиадалық стильде тексеріледі — тест
кірісі stdin-ге беріледі, stdout күтілетін нәтижемен салыстырылады.
Компилятор серверде орнатылмаса, жүйе «орындау ортасы қолжетімсіз» деп
хабарлайды (backend `Dockerfile`-ында барлық компиляторлар орнатылады). **Production** ортасына шығармас бұрын оқшауланған
орындау ортасын (Docker sandbox, Judge0, Piston API) міндетті түрде қосу
керек — бұл қауіпсіздік үшін өте маңызды.

## Келесі кезеңдер (roadmap)

- [ ] Code execution engine-ді Docker sandbox/Judge0-ге көшіру
- [ ] Redis негізінде кэштеу (progress, курстар тізімі)
- [ ] WebSocket арқылы нақты уақыттағы AI chat
- [ ] Rate limiting және refresh token blacklist
- [ ] Файлдарды жүктеу (аватар, тапсырма қоса берілген файлдар) үшін S3/MinIO
