import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import Editor from '@monaco-editor/react';
import {
  Play,
  Send,
  RotateCcw,
  PanelRightClose,
  PanelRightOpen,
  Loader2,
  ChevronDown,
  CheckCircle2,
} from 'lucide-react';
import { api, ApiError } from '../lib/api';
import {
  mapTaskDetail,
  mapTestResultsToTaskTests,
  type BackendSubmission,
  type BackendTaskDetail,
  type BackendExecuteResponse,
  type SubmissionStatus,
} from '../lib/adapters';
import type { ConsoleLine, ProgrammingLanguage, Task, TaskTest } from '../types';
import TaskDescriptionPanel from '../components/lab/TaskDescriptionPanel';
import ConsolePanel from '../components/lab/ConsolePanel';
import AIAssistantPanel from '../components/lab/AIAssistantPanel';
import Button from '../components/ui/Button';
import { useTheme } from '../context/ThemeContext';
import { useAIAssistant } from '../hooks/useAIAssistant';
import type { AIRequestContext } from '../lib/aiApi';

const languageOptions: { value: ProgrammingLanguage; label: string; monacoId: string }[] = [
  { value: 'python', label: 'Python', monacoId: 'python' },
  { value: 'javascript', label: 'JavaScript', monacoId: 'javascript' },
  { value: 'cpp', label: 'C++', monacoId: 'cpp' },
  { value: 'java', label: 'Java', monacoId: 'java' },
  { value: 'csharp', label: 'C#', monacoId: 'csharp' },
];

let lineId = 0;
const nextId = () => `line-${++lineId}-${Date.now()}`;

function buildConsoleLines(consoleOutput: string | null, timestamp: string): ConsoleLine[] {
  if (!consoleOutput) return [];
  return consoleOutput.split('\n').map((text) => ({
    id: nextId(),
    type: text.startsWith('>>>') ? 'input' : 'output',
    text,
    timestamp,
  }));
}

export default function LabPage() {
  const { taskId } = useParams();
  const navigate = useNavigate();
  const { theme } = useTheme();

  const [task, setTask] = useState<Task | null>(null);
  const [loadingTask, setLoadingTask] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [language, setLanguage] = useState<ProgrammingLanguage>('python');
  const [code, setCode] = useState('');
  const [langMenuOpen, setLangMenuOpen] = useState(false);

  const [consoleLines, setConsoleLines] = useState<ConsoleLine[]>([]);
  const [tests, setTests] = useState<TaskTest[]>([]);
  const [hasRun, setHasRun] = useState(false);
  const [running, setRunning] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [submitted, setSubmitted] = useState(false);
  const [earnedPoints, setEarnedPoints] = useState(0);
  const [submissionStatus, setSubmissionStatus] = useState<SubmissionStatus | null>(null);
  const [executionTimeMs, setExecutionTimeMs] = useState<number | null>(null);

  const [stdin, setStdin] = useState('');
  const [runningWithInput, setRunningWithInput] = useState(false);

  const [aiOpen, setAiOpen] = useState(true);
  const [mobileTab, setMobileTab] = useState<'task' | 'editor' | 'ai'>('editor');

  // AI Assistant-қа жіберілетін контекст — әрқашан ЕҢ СОҢҒЫ код/тіл/нәтиже
  // алынуы үшін ref емес, замыкание арқылы ағымдағы state-терді оқимыз
  const getAIContext = (): AIRequestContext => ({
    code,
    language,
    taskId: task?.id,
    executionOutput: consoleLines
      .filter((l) => l.type === 'output')
      .map((l) => l.text)
      .join('\n'),
    errorMessage: errorMessage ?? undefined,
  });

  const ai = useAIAssistant(getAIContext);

  useEffect(() => {
    if (!taskId) {
      setLoadingTask(false);
      return;
    }
    setLoadingTask(true);
    api
      .get<BackendTaskDetail>(`/tasks/${taskId}`)
      .then((data) => {
        const mapped = mapTaskDetail(data);
        setTask(mapped);
        setTests(mapped.tests);
        const firstLang = (['python', 'javascript', 'cpp', 'java', 'csharp'] as ProgrammingLanguage[]).find(
          (l) => mapped.starterCode[l]
        ) ?? 'python';
        setLanguage(firstLang);
        setCode(mapped.starterCode[firstLang] ?? '');
      })
      .catch(() => setLoadError('Тапсырманы жүктеу мүмкін болмады'))
      .finally(() => setLoadingTask(false));
  }, [taskId]);

  const handleLanguageChange = (lang: ProgrammingLanguage) => {
    if (!task) return;
    setLanguage(lang);
    setCode(task.starterCode[lang] ?? '');
    setLangMenuOpen(false);
    setHasRun(false);
    setErrorMessage(null);
    setSubmissionStatus(null);
    setExecutionTimeMs(null);
  };

  const runCode = async (isFinal: boolean) => {
    if (!task) return;
    setRunning(true);
    setErrorMessage(null);

    try {
      const submission = await api.post<BackendSubmission>('/submissions', {
        task_id: task.id,
        language,
        code,
        is_final: isFinal,
      });

      const timestamp = new Date(submission.submitted_at).toLocaleTimeString('kk-KZ', {
        hour: '2-digit',
        minute: '2-digit',
      });

      const resultTests = mapTestResultsToTaskTests(submission.test_results);
      // Жасырын тесттер тексерілмеген болса (мысалы, "Орындау" кезінде), бастапқы тізімде қалдырамыз
      const mergedTests = task.tests.map((t) => resultTests.find((r) => r.id === t.id) ?? t);

      setTests(mergedTests);
      setConsoleLines(buildConsoleLines(submission.console_output, timestamp));
      setErrorMessage(submission.error_message);
      setSubmissionStatus(submission.status);
      setExecutionTimeMs(submission.execution_time_ms);
      setHasRun(true);

      if (isFinal && submission.status === 'accepted') {
        setEarnedPoints(submission.score);
        setSubmitted(true);
      }
    } catch (err) {
      setErrorMessage(err instanceof ApiError ? err.message : 'Сервермен байланыс орнату мүмкін болмады');
      setSubmissionStatus('runtime_error');
      setHasRun(true);
    } finally {
      setRunning(false);
      if (window.innerWidth < 1024) setMobileTab('editor');
    }
  };

  const handleRunWithInput = async () => {
    setRunningWithInput(true);
    const timestamp = new Date().toLocaleTimeString('kk-KZ', { hour: '2-digit', minute: '2-digit' });
    try {
      const result = await api.post<BackendExecuteResponse>('/submissions/execute', {
        language,
        code,
        stdin,
      });
      const outLines: ConsoleLine[] = [];
      if (result.stdout) {
        outLines.push(...result.stdout.split('\n').map((text) => ({ id: nextId(), type: 'output' as const, text, timestamp })));
      }
      if (result.stderr) {
        outLines.push(...result.stderr.split('\n').map((text) => ({ id: nextId(), type: 'error' as const, text, timestamp })));
      }
      setConsoleLines(outLines);
      setErrorMessage(result.stderr || null);
      setExecutionTimeMs(result.execution_time_ms);
      setSubmissionStatus(result.success ? 'accepted' : result.timed_out ? 'time_limit_exceeded' : 'runtime_error');
      setHasRun(true);
    } catch (err) {
      setErrorMessage(err instanceof ApiError ? err.message : 'Сервермен байланыс орнату мүмкін болмады');
      setHasRun(true);
    } finally {
      setRunningWithInput(false);
    }
  };


  if (!taskId) {
    return (
      <div className="flex h-[60vh] flex-col items-center justify-center gap-3 text-center">
        <p className="text-slate-500 dark:text-slate-400">Зертханада жұмыс істеу үшін алдымен тапсырманы таңдаңыз</p>
        <button
          onClick={() => navigate('/app/courses')}
          className="text-brand-600 dark:text-brand-400 font-semibold hover:underline"
        >
          Курстар тізіміне өту
        </button>
      </div>
    );
  }

  if (loadingTask) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <Loader2 className="animate-spin text-brand-500" size={32} />
      </div>
    );
  }

  if (loadError || !task) {
    return <div className="flex h-[60vh] items-center justify-center text-rose-500">{loadError ?? 'Тапсырма табылмады'}</div>;
  }

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)] -m-4 lg:-m-8">
      {/* Mobile tab switch */}
      <div className="flex lg:hidden border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shrink-0">
        {(['task', 'editor', 'ai'] as const).map((t) => (
          <button
            key={t}
            onClick={() => setMobileTab(t)}
            className={`flex-1 py-3 text-xs font-semibold ${
              mobileTab === t ? 'text-brand-600 border-b-2 border-brand-600' : 'text-slate-400'
            }`}
          >
            {t === 'task' ? 'Тапсырма' : t === 'editor' ? 'Редактор' : 'AI'}
          </button>
        ))}
      </div>

      <div className="flex flex-1 min-h-0">
        {/* Task description */}
        <div className={`w-full lg:w-80 shrink-0 border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 ${mobileTab === 'task' ? 'block' : 'hidden'} lg:block`}>
          <TaskDescriptionPanel task={task} />
        </div>

        {/* Editor + console */}
        <div className={`flex-1 min-w-0 flex-col ${mobileTab === 'editor' ? 'flex' : 'hidden'} lg:flex`}>
          {/* Toolbar */}
          <div className="flex items-center justify-between gap-3 px-4 h-14 border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shrink-0">
            <div className="flex items-center gap-2">
              <div className="relative">
                <button
                  onClick={() => setLangMenuOpen((v) => !v)}
                  className="flex items-center gap-1.5 rounded-lg border border-slate-200 dark:border-slate-700 px-3 py-1.5 text-sm font-medium text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800"
                >
                  {languageOptions.find((l) => l.value === language)?.label}
                  <ChevronDown size={14} />
                </button>
                {langMenuOpen && (
                  <div className="absolute left-0 mt-1.5 w-40 rounded-xl card-surface shadow-xl overflow-hidden z-10 animate-slide-up">
                    {languageOptions.map((l) => (
                      <button
                        key={l.value}
                        onClick={() => handleLanguageChange(l.value)}
                        className={`w-full text-left px-3.5 py-2.5 text-sm hover:bg-slate-50 dark:hover:bg-slate-800 ${
                          l.value === language ? 'text-brand-600 dark:text-brand-400 font-semibold' : 'text-slate-600 dark:text-slate-300'
                        } ${!task.starterCode[l.value] ? 'opacity-40' : ''}`}
                      >
                        {l.label}
                        {!task.starterCode[l.value] && <span className="ml-1 text-[10px]">(жоқ)</span>}
                      </button>
                    ))}
                  </div>
                )}
              </div>
              <button
                onClick={() => {
                  setCode(task.starterCode[language] ?? '');
                  setHasRun(false);
                  setErrorMessage(null);
                }}
                className="rounded-lg p-2 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
                title="Бастапқы кодқа қайтару"
              >
                <RotateCcw size={16} />
              </button>
            </div>

            <div className="flex items-center gap-2">
              <button
                onClick={() => setAiOpen((v) => !v)}
                className="hidden lg:flex rounded-lg p-2 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
                title="AI панелін ауыстыру"
              >
                {aiOpen ? <PanelRightClose size={16} /> : <PanelRightOpen size={16} />}
              </button>
              <Button
                variant="secondary"
                size="sm"
                icon={running ? <Loader2 size={15} className="animate-spin" /> : <Play size={15} />}
                onClick={() => runCode(false)}
                disabled={running}
              >
                Кодты орындау
              </Button>
              <Button size="sm" icon={<Send size={15} />} onClick={() => runCode(true)} disabled={running}>
                Тапсыру
              </Button>
            </div>
          </div>

          {/* Editor + console split */}
          <div className="flex-1 min-h-0 flex flex-col">
            <div className="flex-[3] min-h-0 relative">
              <Editor
                height="100%"
                language={languageOptions.find((l) => l.value === language)?.monacoId}
                value={code}
                onChange={(v) => setCode(v ?? '')}
                theme={theme === 'dark' ? 'vs-dark' : 'light'}
                options={{
                  fontSize: 14,
                  minimap: { enabled: false },
                  padding: { top: 16 },
                  fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
                  scrollBeyondLastLine: false,
                  smoothScrolling: true,
                }}
              />
            </div>
            <div className="flex-[2] min-h-0 border-t border-slate-800">
              <ConsolePanel
                lines={consoleLines}
                tests={tests}
                hasRun={hasRun}
                errorMessage={errorMessage}
                status={submissionStatus}
                executionTimeMs={executionTimeMs}
                score={submitted ? earnedPoints : null}
                stdin={stdin}
                onStdinChange={setStdin}
                onRunWithInput={handleRunWithInput}
                runningWithInput={runningWithInput}
              />
            </div>
          </div>
        </div>

        {/* AI assistant panel */}
        {aiOpen && (
          <div className={`w-full lg:w-96 shrink-0 border-l border-slate-200 dark:border-slate-800 ${mobileTab === 'ai' ? 'block' : 'hidden'} lg:block`}>
            <AIAssistantPanel
              messages={ai.messages}
              loading={ai.loading}
              error={ai.error}
              onSend={ai.sendChat}
              onExplainCode={ai.explainCode}
              onDebug={ai.debug}
              onHint={ai.hint}
              onCodeReview={ai.codeReview}
              onAlgorithmExplanation={ai.algorithmExplanation}
              onComplexityAnalysis={ai.complexityAnalysis}
              hasError={Boolean(errorMessage)}
            />
          </div>
        )}
      </div>

      {/* Success modal */}
      {submitted && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-sm p-4">
          <div className="w-full max-w-sm rounded-3xl bg-white dark:bg-slate-900 p-7 text-center shadow-2xl animate-slide-up">
            <div className="mx-auto h-16 w-16 rounded-full bg-gradient-to-br from-emerald-500 to-accent-500 flex items-center justify-center text-white shadow-lg shadow-emerald-500/30">
              <CheckCircle2 size={32} />
            </div>
            <h3 className="mt-5 text-xl font-bold text-slate-900 dark:text-white">Тамаша жұмыс!</h3>
            <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
              Тапсырма сәтті орындалды. Сіз <span className="font-bold text-brand-600 dark:text-brand-400">+{earnedPoints} ұпай</span> жинадыңыз.
            </p>
            <div className="mt-6 flex gap-3">
              <Button variant="secondary" fullWidth onClick={() => setSubmitted(false)}>
                Жабу
              </Button>
              <Button fullWidth onClick={() => navigate('/app/courses')}>
                Келесі тапсырма
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
