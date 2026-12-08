# Код орындау sandbox — Docker және Judge0 интеграциясы

Бұл файл `CODE_EXECUTION_BACKEND` баптауының үш нұсқасын (`subprocess`,
`docker`, `judge0`) қалай орнату және қолдану керектігін түсіндіреді.
Логика `app/utils/executors/` пакетінде орналасқан (`__init__.py` —
dispatcher, әр backend өз файлында).

## 1. `subprocess` (әдепкі)

Ештеңе орнатудың қажеті жоқ — Python/Node серверде орнатылған болса,
осы backend хост процесінде, тек `timeout` (және Linux/macOS-та
`resource` арқылы RAM/CPU лимиті) қорғанысымен жұмыс істейді. Бұл
нұсқа **нағыз sandbox емес** (студент коды серверде тікелей орындалады),
сондықтан ТЕК жергілікті демо/оқу ортасында қолданылуы керек.

```
CODE_EXECUTION_BACKEND=subprocess
```

## 2. `docker` — нағыз оқшауланған sandbox

### Қалай жұмыс істейді

```
FastAPI backend ──(docker-py SDK)──▶ Docker daemon ──▶ уақытша контейнер
                                                         (желісіз, RAM/CPU/PID
                                                          лимитті, read-only ФЖ)
```

Әр submission үшін `docker_executor.py` жаңа контейнер жасайды
(`codelab-python-runner` немесе `codelab-node-runner` образынан),
студенттің кодын сол контейнерде орындайды, `stdout`/`stderr`-ды оқиды,
содан соң контейнерді дереу жояды.

### Орнату қадамдары

1. **Docker Desktop-ты орнатыңыз** (Windows/Mac) немесе Docker Engine-ді
   (Linux серверде) іске қосыңыз.

2. **Sandbox образдарын құрастырыңыз** (backend папкасында):
   ```
   docker build -t codelab-python-runner:latest -f docker/python-runner/Dockerfile .
   docker build -t codelab-node-runner:latest -f docker/node-runner/Dockerfile .
   ```
   (немесе `docker-compose build sandbox-python sandbox-node`, егер
   `docker-compose`-пен жұмыс істесеңіз)

3. **Python тәуелділігін орнатыңыз:**
   ```
   pip install docker
   ```
   (requirements.txt-те бар, `pip install -r requirements.txt` жеткілікті)

4. **`.env` файлында ауыстырыңыз:**
   ```
   CODE_EXECUTION_BACKEND=docker
   ```

5. **Backend-ті іске қосыңыз.** Егер backend-тің өзі де Docker
   контейнерінде жұмыс істесе (`docker-compose up`), оған хост Docker
   daemon-ге қолжетімділік керек — `docker-compose.yml`-дегі
   `/var/run/docker.sock` volume-ын ағытыңыз (uncomment). Бұл "Docker-out-of-Docker"
   паттерні деп аталады — api контейнері өзінің "сиблинг" (тумалас)
   контейнерлерін сол бір Docker daemon арқылы жасайды.

   Егер backend тікелей сіздің компьютерде (venv ішінде, Docker-сіз)
   жұмыс істесе — ештеңені қосымша баптаудың қажеті жоқ, docker-py
   автоматты түрде жергілікті Docker Desktop-пен байланысады.

### Қолданылған қауіпсіздік шаралары

| Шара | Параметр |
|---|---|
| Желіге қолжетімсіз | `network_disabled=True` |
| Жады лимиті | `mem_limit` (`.env`-дегі `CODE_EXECUTION_MEMORY_MB`) |
| CPU квотасы | `nano_cpus` (`CODE_EXECUTION_CPU_LIMIT`) |
| Fork-bomb қорғанысы | `pids_limit` (`CODE_EXECUTION_PIDS_LIMIT`) |
| Уақыт лимиті | `container.wait(timeout=...)` + мәжбүрлі `kill()` |
| Root емес пайдаланушы | `user="1000:1000"` (образ ішінде де root емес) |
| Оқуға ғана арналған ФЖ | `read_only=True` (+ жазуға `/tmp` tmpfs) |
| Артық Linux құқықтарынсыз | `cap_drop=["ALL"]`, `no-new-privileges` |

## 3. `judge0` — дайын Code Execution as a Service

[Judge0](https://github.com/judge0/judge0) — ашық кодты, production-грейд
"кодты орындау қызметі". Ол isolate (Linux sandbox), Redis кезек және
worker процестерінен тұрады — өз Docker sandbox логикасын жазудың
қажеті жоқ, тек HTTP арқылы сұраныс жібересіз.

### Орнату қадамдары

1. Judge0-дің өз репозиторийін алыңыз:
   ```
   git clone https://github.com/judge0/judge0.git
   cd judge0
   docker-compose up -d db redis server workers
   ```
   Әдепкі бойынша Judge0 REST API `http://localhost:2358` мекенжайында
   қолжетімді болады.

2. Қай тілдердің `language_id`-і бар екенін растаңыз:
   ```
   curl http://localhost:2358/languages
   ```
   (`app/utils/executors/judge0_executor.py`-дегі `_LANGUAGE_IDS`
   сөздігіндегі мәндер классикалық Judge0 CE нұсқасына сәйкес — нақты
   инстансыңызда өзгеше болуы мүмкін, сол жағдайда сол файлдағы
   сөздікті түзетіңіз)

3. Біздің backend-тің `.env` файлында:
   ```
   CODE_EXECUTION_BACKEND=judge0
   JUDGE0_URL=http://localhost:2358
   JUDGE0_API_KEY=            # егер Judge0 авторизация талап етсе
   ```

4. Backend-ті қайта іске қосыңыз — дайын.

Judge0-дің артықшылығы: ол кодты **өзі** студенттің жауабымен
(`expected_output`) салыстырып, `Accepted`/`Wrong Answer`/`Time Limit
Exceeded`/`Compilation Error` статустарын тікелей қайтарады —
`judge0_executor.py` тек сол статустарды біздің `SubmissionStatus`
enum-ына сәйкестендіреді.

## Қай backend-ті қашан қолдану керек?

| Жағдай | Ұсынылатын backend |
|---|---|
| Студент компьютерінде жылдам демо (Docker орнатылмаған) | `subprocess` |
| Курстық жұмысты қорғау кезінде "нағыз sandbox" көрсету керек | `docker` |
| Production, көп пайдаланушы, масштабталу керек | `judge0` |
