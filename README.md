# CodeLab — «Программалау пәнінен виртуальды зертхана құру»

Толыққанды, жұмыс істейтін интеллектуалды виртуальды программалау зертханасы:
студент браузерде код жазады, оны қауіпсіз sandbox-та орындайды, автоматты
бағалау алады, AI көмекшісінен қатесін түсінеді, ал оқытушы курстар мен
тапсырмаларды басқарып, студенттердің прогресін бақылайды және қолмен
бағалай алады.

Бұл құжат — жобаның **түбірлік (root)** README-і: екі бөлек бөлікті
(`backend/`, `virtual-lab/`) бір тұтас жұмыс істейтін қосымша ретінде қалай
іске қосу керектігін сипаттайды. Әр бөліктің өз, толығырақ README-і бар:
[`backend/README.md`](backend/README.md), [`virtual-lab/README.md`](virtual-lab/README.md).

## Технологиялар

| Қабат | Технология |
|---|---|
| Frontend | React 19 + TypeScript + Vite, Tailwind CSS v4, Monaco Editor, React Router v7, Recharts |
| Backend | Python 3.12 + FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, JWT (python-jose) |
| Дерекқор | PostgreSQL 16 |
| Код орындау | subprocess (әдепкі) / Docker sandbox / Judge0 CE — ауыстырылатын 3 backend |
| AI | AI Programming Assistant — mock / OpenAI-үйлесімді / Anthropic (Claude) провайдері |
| Контейнерлеу | Docker + Docker Compose |

## Жобаның түбірлік файлдық құрылымы

```
.
├── docker-compose.yml         # Толық стек: db + backend + frontend (бір команда)
├── .env.example                # Docker Compose үшін root .env үлгісі
├── README.md                   # ← осы файл
│
├── backend/                     # FastAPI + PostgreSQL + AI Assistant
│   ├── app/
│   │   ├── main.py              # Кіру нүктесі (FastAPI app, CORS, роутерлер)
│   │   ├── core/                # config, database, security, dependencies, exceptions
│   │   ├── models/               # SQLAlchemy модельдері (User, Course, Lesson, Task, Submission, ...)
│   │   ├── schemas/               # Pydantic схемалары (request/response)
│   │   ├── repositories/          # Дерекқор CRUD сұраныстары
│   │   ├── services/              # Бизнес-логика (auth, course, lesson, task, submission, progress)
│   │   ├── ai_assistant/           # AI Programming Assistant — ОҚШАУЛАНҒАН модуль
│   │   │   ├── models.py            # AIInteraction (тарих + rate-limit)
│   │   │   ├── schemas.py            # AIMode + 7 функцияның схемалары
│   │   │   ├── prompts.py            # System/user промпт шаблондары ("hint-first")
│   │   │   ├── llm_client.py          # mock / openai / anthropic провайдер клиенті
│   │   │   ├── mock_responses.py      # API кілтісіз демо-жауаптар
│   │   │   ├── rate_limiter.py        # Сағаттық сұраныс лимиті
│   │   │   └── router.py              # /api/v1/ai/* endpoint-тері
│   │   ├── utils/executors/           # Код орындау sandbox (subprocess/docker/judge0)
│   │   └── api/v1/                    # FastAPI роутерлері (auth, users, courses, lessons,
│   │                                   #  tasks, submissions, progress, ai)
│   ├── alembic/versions/               # 4 миграция (init → submission rework → AI → teacher grading)
│   ├── docker/                         # Sandbox runner Dockerfile-дері + docker/README.md
│   ├── tests/                          # pytest (94 тест: API сценарийлері + курстар мазмұны)
│   ├── scripts/seed_data.py            # Демо деректер + курстар каталогы (бір команда)
│   ├── scripts/course_content/         # Курстар мазмұны: JavaScript, C++, C#, Java, Алгоритмдеу
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── docker-compose.yml              # Backend-ті жеке іске қосу үшін баламалы нұсқа
│   └── .env.example
│
└── virtual-lab/                   # React + TypeScript + Vite frontend
    ├── src/
    │   ├── pages/                   # LandingPage, Login/Register, Dashboard, Courses,
    │   │                             # Lessons, LabPage, AIAssistantPage, TeacherPage, Profile
    │   ├── components/
    │   │   ├── layout/                # Sidebar, Topbar, AppLayout
    │   │   ├── ui/                     # Button, Badge, ProgressBar, StatCard
    │   │   └── lab/                     # TaskDescriptionPanel, ConsolePanel, AIAssistantPanel
    │   ├── hooks/useAIAssistant.ts       # AI чат/әрекеттер state-і
    │   ├── context/                      # AuthContext (JWT), ThemeContext
    │   ├── lib/                          # api.ts (HTTP клиент), adapters.ts, aiApi.ts
    │   ├── routes/ProtectedRoute.tsx
    │   └── types/index.ts
    ├── Dockerfile                    # Көп сатылы: Vite build → Nginx
    ├── nginx.conf
    ├── package.json
    └── .env.example
```

## Render-ге орналастыру (онлайн сілтеме)

Репозиторийдің түбірінде `render.yaml` (Blueprint) және бір сервистік
`Dockerfile` бар: React сайты мен FastAPI API **бір адрестен** таратылады.
Дерекқор — сыртқы PostgreSQL, мысалы [Neon](https://neon.tech) тегін жоспары.

1. Neon-да жоба ашып, **Connection string** (`postgresql://...`) мәнін көшіріңіз.
2. https://dashboard.render.com → **New → Blueprint** → осы репозиторийді таңдаңыз,
   `DATABASE_URL` өрісіне Neon жолын қойыңыз → **Apply**.
3. Алғашқы құрастыру ~10 минут алады. Іске қосылғанда сервис өзі миграцияларды
   орындап, демо аккаунттар мен курстар каталогын толтырады.
4. Сайт: `https://codelab-XXXX.onrender.com` (Render беретін адрес).

Демо аккаунттар: `teacher@edu.kz`, `student@edu.kz`, `admin@edu.kz`. Олардың
құпиясөзі — Render-дегі **codelab → Environment → `SEED_DEMO_PASSWORD`** мәні
(ашық интернетте `password123` қолданылмайды). Студенттер сайтта өздері де тіркеле алады.

Шектеулер (тегін жоспар): сервис 15 минут белсенділік болмаса «ұйықтайды»
(алғашқы ашылу ~1 минут); Neon-ның тегін дерекқоры да әрекетсіз кезде
ұйықтайды (бірінші сұраныс сәл баяу); 512 МБ жады — Java тапсырмаларын тексеру баяулау болуы мүмкін.
Студент коды контейнер ішінде артықшылықсыз `coderunner` пайдаланушысы атынан,
серверлік құпия айнымалыларсыз, уақыт/жады шектеулерімен орындалады.

## Жобаны іске қосу

### Нұсқа A — Docker Compose арқылы (бір команда, ешнәрсе орнатудың қажеті жоқ)

```bash
cp .env.example .env
# .env ішінде JWT_SECRET_KEY-ді өзгертіңіз (production үшін міндетті)

docker compose up --build
```

Іске қосылғаннан кейін:
- Frontend: http://localhost:5173
- Backend (Swagger): http://localhost:8000/docs
- PostgreSQL: `localhost:5432` (`codelab_user` / `.env`-дегі құпиясөз)

Алғашқы іске қосуда демо деректермен толтыру қаласаңыз:

```bash
docker compose exec backend python scripts/seed_data.py
```

> **Ескерту:** бұл Dockerfile-дер `python:3.12-slim`, `node:20-alpine`,
> `nginx:1.27-alpine` базалық образдарын Docker Hub-тан тартады (pull). Бұл
> әзірлеу ортасының (осы сессияның cloud sandbox-ының) желілік рұқсат
> тізімінде Docker Hub жоқ болғандықтан, build осы ортада толық тексерілмеді
> (тек Dockerfile синтаксисі мен `docker compose config` тексерілді, қатесіз).
> Сіздің жеке компьютеріңізде (Docker Desktop + әдеттегі интернет) бұл
> шектеу болмайды.

### Нұсқа B — Docker-сіз, жеке-жеке (venv + npm) — Windows-та қолмен орнату кезінде қолданылған нұсқа

**1) PostgreSQL** — орнатылған және `codelab_db` дерекқоры мен `codelab_user`
пайдаланушысы құрылған болуы керек (`backend/README.md`-дегі "Іске қосу
(жергілікті, Docker-сіз)" бөлімін қараңыз).

**2) Backend:**

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # мәндерді өз PostgreSQL-іңізге сай баптаңыз

alembic upgrade head
python scripts/seed_data.py   # (міндетті емес) демо деректер
uvicorn app.main:app --reload
```

Backend: http://localhost:8000 (Swagger: `/docs`)

**3) Frontend (жаңа терминалда):**

```bash
cd virtual-lab
npm install
cp .env.example .env   # VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
npm run dev
```

Frontend: http://localhost:5173

## .env файлдары — қайсысы қайда

| Файл | Қашан қолданылады |
|---|---|
| `.env.example` (root) | Тек `docker compose up` (Нұсқа A) үшін |
| `backend/.env.example` | Backend-ті жеке, venv-мен іске қосқанда (Нұсқа B) |
| `virtual-lab/.env.example` | Frontend-ті жеке, `npm run dev`-мен іске қосқанда (Нұсқа B) |

## Авторизация мен рөлдер

JWT негізінде (access + refresh токен). Үш рөл: `student`, `teacher`,
`admin`. `require_student` / `require_teacher` / `require_admin`
dependency-лары FastAPI деңгейінде әр endpoint үшін рұқсатты тексереді
(`app/core/dependencies.py`). Тіркелу кезінде рөл таңдалады
(`POST /api/v1/auth/register`), өзгерту тек admin-ге рұқсат етілген.

## Толық жұмыс істеу сценарийі

```
Студент тіркеледі (POST /auth/register, role=student)
  → курс таңдайды (GET /courses → POST /courses/{id}/enroll)
    → тапсырманы ашады (GET /tasks/{id})
      → код жазады (Monaco Editor, Frontend-те)
        → кодты орындайды (POST /submissions, is_final=false → sandbox-та орындалады)
          → автоматты бағалау алады (status: accepted/wrong_answer/runtime_error/
            time_limit_exceeded/compilation_error — POST /submissions, is_final=true)
            → AI арқылы қатесін түсінеді (POST /ai/debug — кодын, қатесін контекст
              ретінде жібереді, hint-first принципімен бағыттаушы түсіндірме алады)
              → нәтижесі профилінде сақталады (GET /progress — ұпай, аяқталған
                тапсырмалар, апталық белсенділік графигі)

Қатар, оқытушы:
  тіркеледі (role=teacher)
    → курс/сабақ/тапсырма құрады (POST /courses, /lessons, /tasks)
      → студенттердің тізімі мен прогресін көреді (GET /courses/{id}/students)
        → қажет болса, шешімді қолмен бағалайды + пікір қалдырады
          (PATCH /submissions/{id}/grade)
```

Бұл сценарийдің **әрбір қадамы** нақты backend-ке қарсы (pytest + curl
арқылы) тексерілді — төмендегі "Тестілеу жоспары" бөлімін қараңыз.

## API endpoint-тер (толық тізім)

Толық, интерактивті тізім — http://localhost:8000/docs (Swagger UI).
Қысқаша шолу:

| Модуль | Негізгі endpoint-тер |
|---|---|
| Auth | `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `GET /auth/me` |
| Users | `GET/PATCH /users/me`, `GET /users` (admin), `PATCH /users/{id}/role` (admin) |
| Courses | `GET/POST /courses`, `GET/PATCH/DELETE /courses/{id}`, `POST/DELETE /courses/{id}/enroll`, `GET /courses/{id}/students` (teacher) |
| Lessons | `GET/POST /lessons`, `GET/PATCH/DELETE /lessons/{id}` |
| Tasks | `GET/POST /tasks`, `GET/PATCH/DELETE /tasks/{id}` |
| Submissions | `POST /submissions`, `POST /submissions/execute`, `GET /submissions`, `GET /submissions/{id}`, `PATCH /submissions/{id}/grade` (teacher) |
| Progress | `GET /progress` |
| AI Assistant | `POST /ai/explain`, `/debug`, `/hint`, `/review`, `/algorithm`, `/complexity`, `/chat`, `GET /ai/usage` |

## Тестілеу жоспары

### Автоматты тесттер (backend, pytest — нақты PostgreSQL-ге қарсы)

```bash
cd backend
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pytest -v
```

| Файл | Нені тексереді |
|---|---|
| `test_auth.py` | Тіркелу, кіру, қате пароль, токен жаңарту |
| `test_courses_and_submissions.py` | Курс→сабақ→тапсырма→submission толық циклі, жасырын тесттер студентке көрінбеуі, дұрыс/қате код статустары |
| `test_ai_assistant.py` | Барлық 7 AI функциясы, hint-first ережесі (толық код берілмейді), rate limit (429), аутентификация талабы |
| `test_teacher_grading.py` | Оқытушы кабинеті: студенттер тізімі, иелік тексеруі (403 бөтен курс үшін), қолмен бағалау |

**Нәтиже:** 94/94 тест өтеді (25 API сценарийі + 69 курс тапсырмасының эталон шешімі).

### Қолмен тексеру жоспары (Frontend + Backend бірге)

| № | Сценарий | Күтілетін нәтиже |
|---|---|---|
| 1 | Жаңа студент тіркеледі | Дашбордқа бағытталады, токен сақталады |
| 2 | Қате email/пароль форматымен тіркелу | 422, форма қатесі көрсетіледі |
| 3 | Бар email-мен қайта тіркелу | 409 (`ALREADY_EXISTS`) |
| 4 | Курс таңдап, тіркелу | Курс карточкасында "Тіркелгенсіз" белгісі пайда болады |
| 5 | Тапсырманы ашып, бос код жіберу (Орындау) | `wrong_answer`, консоль/тест панелінде қызыл белгі |
| 6 | Дұрыс код жіберу (Тапсыру) | `accepted`, ұпай қосылады, "Тамаша жұмыс!" модалы шығады |
| 7 | AI панеліндегі 6 батырманың әрқайсысы | Loading → жауап келеді, сәйкес бейдж (режим атауы) көрінеді |
| 8 | "Кеңес алу" 3 рет қатарынан басу | Деңгей 1→2→3 өседі, ешбірінде дайын код берілмейді |
| 9 | Сағаттық AI лимитінен асу (30+ сұраныс) | 429, чатта қате баннер |
| 10 | Dashboard-та прогресті тексеру | Ұпай, аяқталған тапсырма саны, апталық график жаңарады |
| 11 | Оқытушы ретінде кіріп, курс/сабақ/тапсырма құру | 201, жаңа тапсырма студентке көрінеді |
| 12 | Оқытушы кабинетінде студенттер тізімін ашу | Тіркелген студенттер, прогресс-бар, ұпай көрінеді |
| 13 | Бөтен оқытушының курсына students/grade шақыру | 403 (`FORBIDDEN`) |
| 14 | Желіні өшіріп backend-ке сұраныс жіберу | Frontend-те "Сервермен байланыс орнату мүмкін болмады" (Loading/Error UI) |
| 15 | Responsive — терезені тарылту (мобильді ен) | Sidebar жинақталады, Lab беті "Тапсырма/Редактор/AI" табтарына бөлінеді |

## Қателерді өңдеу және Loading/Error UI

- **Backend:** барлық домендік қателер (`NotFoundError`, `ForbiddenError`,
  `ValidationFailedError`, `RateLimitExceededError`, т.б.) орталықтан
  `app/core/exceptions.py`-та бірыңғай JSON форматқа түрленеді:
  `{"success": false, "error": {"code", "message", "details"}}`.
- **Frontend:** `src/lib/api.ts` барлық сұранысты осы конвертке сай оқиды,
  401 келсе автоматты refresh-token әрекетін жасайды. Әр бет/компонент
  (`LabPage`, `AIAssistantPanel`, `TeacherPage`, т.б.) өз `loading`/`error`
  күйлерін ұстайды — spinner немесе қате баннер түрінде көрсетіледі.

## Responsive дизайн

Tailwind-тің `sm:`/`lg:` breakpoint-тары арқылы: Sidebar мобильді енде
жасырылады, Lab беті "Тапсырма / Редактор / AI" табтарына бөлінеді
(`mobileTab` state, `LabPage.tsx`), кестелер (`TeacherPage`) `overflow-x-auto`
контейнерде скролданады.

## Белгілі шектеулер / келесі кезеңдер

- AI провайдер әдепкі бойынша `mock` режимде — нақты LLM үшін `.env`-де
  `AI_PROVIDER`/`AI_API_KEY` баптау қажет (`backend/README.md`).
- Docker/Judge0 sandbox толық құрастырылды және коды тексерілді, бірақ
  тек subprocess backend осы ортада толық орындаумен расталды (Docker
  Hub желілік шектеуі себепті — жоғарыдағы ескертуді қараңыз).
- Апталық белсенділік уақыты (минут) шамамен есептеледі (нақты сессия
  ұзақтығын трекинг келесі кезеңде қосылады).
