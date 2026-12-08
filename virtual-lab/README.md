# CodeLab — «Программалау пәнінен виртуалды зертхана» веб-платформасы

Курстық жұмыс бойынша фронтенд прототип. Бағыт: **Интеллектуалдық жүйелер мен жасанды интеллект**.

## Технологиялар

- **Frontend:** React 19 + TypeScript + Vite
- **Styling:** Tailwind CSS v4
- **Code Editor:** Monaco Editor (`@monaco-editor/react`)
- **Routing:** React Router v7
- **Графиктер:** Recharts
- **Иконкалар:** lucide-react

Backend (Python + FastAPI) және PostgreSQL дерекқоры келесі кезеңде қосылады — архитектура соған дайын
(`src/context/AuthContext.tsx` ішінде login/register функциялары `// Backend дайын болғанда...` деген
түсіндірмелермен белгіленген, нақты API шақыруларын сол жерге қою жеткілікті).

## Файлдық құрылым

```
src/
├── components/
│   ├── layout/        # Sidebar, Topbar, AppLayout (жалпы каркас)
│   ├── ui/             # Button, Badge, ProgressBar, StatCard (қайта қолданылатын UI)
│   └── lab/            # Виртуалды зертханаға арналған компоненттер
│       ├── TaskDescriptionPanel.tsx
│       ├── ConsolePanel.tsx
│       └── AIAssistantPanel.tsx   # AI Көмекші панелі (7 функция + чат)
├── hooks/
│   └── useAIAssistant.ts  # AI чат/әрекеттердің state-ін басқаратын хук
├── context/
│   ├── ThemeContext.tsx   # Қараңғы/ашық режим
│   └── AuthContext.tsx    # Нақты Backend-пен (JWT) жұмыс істейтін аутентификация
├── lib/
│   ├── api.ts              # Backend-пен байланысатын негізгі HTTP клиент (JWT, refresh)
│   ├── adapters.ts         # Backend ↔ Frontend типтерін сәйкестендіру
│   └── aiApi.ts            # AI Assistant endpoint-терінің типтелген клиенті
├── data/
│   └── mockData.ts       # Тек бастапқы/демо мәтіндер үшін қалған (нақты деректер Backend-тен)
├── pages/
│   ├── LandingPage.tsx
│   ├── LoginPage.tsx
│   ├── RegisterPage.tsx
│   ├── DashboardPage.tsx
│   ├── CoursesPage.tsx
│   ├── LessonsPage.tsx      # Сабақтар мен тапсырмалар (курс ішінде)
│   ├── LabPage.tsx          # Виртуалды зертхана (Monaco Editor)
│   ├── AIAssistantPage.tsx
│   ├── TeacherPage.tsx
│   └── ProfilePage.tsx
├── routes/
│   └── ProtectedRoute.tsx  # Авторизацияны тексеру
├── types/
│   └── index.ts            # TypeScript типтері (болашақ backend модельдеріне сәйкес)
├── App.tsx                  # Маршруттар (routes)
├── main.tsx
└── index.css                # Tailwind + түс палитрасы + анимациялар
```

## Іске қосу

```bash
npm install
npm run dev
```

Содан соң браузерде `http://localhost:5173` ашыңыз.

Production build:

```bash
npm run build
npm run preview
```

## Негізгі беттер

1. **Басты бет** (`/`) — платформаны таныстыратын landing page
2. **Кіру / Тіркелу** (`/login`, `/register`) — студент/оқытушы рөлін таңдау мүмкіндігімен
3. **Дашборд** (`/app/dashboard`) — статистика, графиктер, прогресс
4. **Курстар** (`/app/courses`) — сүзгілер мен іздеу бар курстар каталогы
5. **Сабақтар мен тапсырмалар** (`/app/courses/:id`) — курс ішіндегі сабақтар тізімі
6. **Виртуалды зертхана** (`/app/lab/:taskId`) — Monaco Editor, тіл таңдау, орындау/тапсыру, консоль,
   тест нәтижелері, **AI Assistant панелі** (оң жақта)
7. **AI Assistant** (`/app/ai-assistant`) — толық экранды еркін чат интерфейсі (`/ai/chat`)
8. **Оқытушы кабинеті** (`/app/teacher`) — студенттер тізімі мен үлгерім статистикасы
9. **Профиль** (`/app/profile`) — жеке ақпарат, жетістіктер, баптаулар

## AI Assistant панелі (Виртуалды зертханада)

Редактордың оң жағындағы AI панелінде 6 батырма + еркін чат бар — әрқайсысы
Backend-тегі өз endpoint-іне соғады (`src/lib/aiApi.ts`):

| Батырма          | Backend endpoint      | Контекст ретінде жіберіледі                         |
|------------------|------------------------|-------------------------------------------------------|
| Түсіндіру        | `POST /ai/explain`     | код, тіл, task_id                                     |
| Қатені талдау    | `POST /ai/debug`       | код, қате хабарламасы (тек қате болғанда белсенді)    |
| Кеңес алу        | `POST /ai/hint`        | код, деңгей (1→2→3, әр басқанда өседі)                |
| Код шолу         | `POST /ai/review`      | код                                                    |
| Алгоритм         | `POST /ai/algorithm`   | код                                                    |
| Күрделілік       | `POST /ai/complexity`  | код                                                    |
| (еркін чат өрісі)| `POST /ai/chat`        | сұрақ мәтіні + соңғы 6 хабарлама тарихы               |

Жауапта `is_partial_hint` (кеңес режимінде толық шешім жоқ екенін білдіреді),
`is_mock` (AI_API_KEY орнатылмаса, демо-жауап екенін білдіреді) және
`remaining_requests` (сағаттық лимиттен қалған сұраныс саны) өрістері
чат бабл-дарында бейдж түрінде көрсетіледі. Лимиттен асып кетсе (HTTP 429),
қате банн­ерінде себебі көрсетіледі.

## Ескертпе

Барлық негізгі деректер (курстар, тапсырмалар, AI жауаптары, т.б.) нақты
Backend-тен (`VITE_API_BASE_URL`) келеді. `src/data/mockData.ts` тек бастапқы
демо-мәтіндер (чаттың "Сәлем!" хабарламасы және т.б.) үшін қалған.
