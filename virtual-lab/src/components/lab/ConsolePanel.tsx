import { useState } from 'react';
import { Terminal, ListChecks, AlertTriangle, CheckCircle2, XCircle, Clock, Trophy, PencilLine, Play, Loader2 } from 'lucide-react';
import type { ConsoleLine, TaskTest } from '../../types';
import type { SubmissionStatus } from '../../lib/adapters';
import { SUBMISSION_STATUS_LABELS } from '../../lib/adapters';

interface ConsolePanelProps {
  lines: ConsoleLine[];
  tests: TaskTest[];
  hasRun: boolean;
  errorMessage: string | null;
  status?: SubmissionStatus | null;
  executionTimeMs?: number | null;
  score?: number | null;
  stdin: string;
  onStdinChange: (value: string) => void;
  onRunWithInput: () => void;
  runningWithInput: boolean;
}

type Tab = 'console' | 'tests' | 'error' | 'input';

const statusTone: Record<SubmissionStatus, string> = {
  pending: 'bg-slate-700 text-slate-200',
  accepted: 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30',
  wrong_answer: 'bg-rose-500/15 text-rose-400 border border-rose-500/30',
  runtime_error: 'bg-orange-500/15 text-orange-400 border border-orange-500/30',
  time_limit_exceeded: 'bg-amber-500/15 text-amber-400 border border-amber-500/30',
  compilation_error: 'bg-fuchsia-500/15 text-fuchsia-400 border border-fuchsia-500/30',
};

export default function ConsolePanel({
  lines,
  tests,
  hasRun,
  errorMessage,
  status,
  executionTimeMs,
  score,
  stdin,
  onStdinChange,
  onRunWithInput,
  runningWithInput,
}: ConsolePanelProps) {
  const [tab, setTab] = useState<Tab>('console');
  const passedCount = tests.filter((t) => t.passed).length;

  return (
    <div className="h-full flex flex-col bg-[#11111b] text-slate-200">
      <div className="flex items-center justify-between border-b border-slate-800 shrink-0">
        <div className="flex items-center overflow-x-auto">
          <TabButton active={tab === 'console'} onClick={() => setTab('console')} icon={Terminal} label="Консоль" />
          <TabButton
            active={tab === 'tests'}
            onClick={() => setTab('tests')}
            icon={ListChecks}
            label={`Тест нәтижелері ${hasRun ? `(${passedCount}/${tests.length})` : ''}`}
          />
          <TabButton active={tab === 'input'} onClick={() => setTab('input')} icon={PencilLine} label="Input" />
          {errorMessage && (
            <TabButton active={tab === 'error'} onClick={() => setTab('error')} icon={AlertTriangle} label="Қате" danger />
          )}
        </div>

        {hasRun && status && (
          <div className="hidden sm:flex items-center gap-2 pr-3 text-[11px] font-semibold shrink-0">
            <span className={`rounded-full px-2.5 py-1 ${statusTone[status]}`}>{SUBMISSION_STATUS_LABELS[status]}</span>
            {executionTimeMs != null && (
              <span className="flex items-center gap-1 text-slate-400">
                <Clock size={12} /> {executionTimeMs} мс
              </span>
            )}
            {!!score && (
              <span className="flex items-center gap-1 text-amber-400">
                <Trophy size={12} /> +{score}
              </span>
            )}
          </div>
        )}
      </div>

      <div className="flex-1 overflow-y-auto p-4 font-mono text-[13px] leading-relaxed">
        {tab === 'console' && (
          <>
            {!hasRun && <p className="text-slate-500">{'>'} Кодты орындау үшін жоғарыдағы батырманы басыңыз...</p>}
            {lines.map((l) => (
              <p
                key={l.id}
                className={
                  l.type === 'error'
                    ? 'text-rose-400'
                    : l.type === 'success'
                    ? 'text-emerald-400'
                    : l.type === 'info'
                    ? 'text-slate-500'
                    : 'text-slate-200'
                }
              >
                {l.type === 'input' ? '>>> ' : ''}
                {l.text}
              </p>
            ))}
          </>
        )}

        {tab === 'tests' && (
          <div className="space-y-2.5 font-sans">
            {!hasRun && <p className="text-slate-500 font-mono text-[13px]">Алдымен кодты орындаңыз</p>}
            {hasRun &&
              tests.map((t, i) => (
                <div
                  key={t.id}
                  className={`rounded-lg border p-3 ${
                    t.passed ? 'border-emerald-900/50 bg-emerald-500/5' : 'border-rose-900/50 bg-rose-500/5'
                  }`}
                >
                  <div className="flex items-center gap-2">
                    {t.passed ? (
                      <CheckCircle2 size={15} className="text-emerald-400 shrink-0" />
                    ) : (
                      <XCircle size={15} className="text-rose-400 shrink-0" />
                    )}
                    <span className="text-sm font-semibold">Тест #{i + 1}</span>
                  </div>
                  <div className="mt-1.5 pl-5 text-xs text-slate-400 space-y-0.5 font-mono">
                    <p>Кіру: {t.input}</p>
                    <p>Күтілген: {t.expectedOutput}</p>
                    <p>Нәтиже: {t.actualOutput}</p>
                  </div>
                </div>
              ))}
          </div>
        )}

        {tab === 'input' && (
          <div className="font-sans space-y-3">
            <p className="text-xs text-slate-400">
              Мұнда кодыңызды тест жағдайларына қарамай, өзіңіз енгізген мәнмен (`input()` / `stdin`) тез тексеріп көре
              аласыз. Нәтиже сақталмайды, тек консольге шығады.
            </p>
            <textarea
              value={stdin}
              onChange={(e) => onStdinChange(e.target.value)}
              placeholder="Программаға беретін input мәндерін осында жазыңыз (әр жол — жеке input() шақыруы)"
              rows={4}
              className="w-full rounded-lg bg-slate-900 border border-slate-700 p-3 text-xs font-mono text-slate-200 outline-none focus:ring-2 focus:ring-brand-500/40"
            />
            <button
              onClick={onRunWithInput}
              disabled={runningWithInput}
              className="flex items-center gap-2 rounded-lg bg-brand-600 hover:bg-brand-700 disabled:opacity-60 px-4 py-2 text-xs font-semibold text-white transition-colors"
            >
              {runningWithInput ? <Loader2 size={14} className="animate-spin" /> : <Play size={14} />}
              Input-пен орындау
            </button>
          </div>
        )}

        {tab === 'error' && errorMessage && (
          <div className="rounded-lg border border-rose-900/50 bg-rose-500/5 p-4 font-sans">
            <div className="flex items-center gap-2 text-rose-400 font-semibold text-sm mb-2">
              <AlertTriangle size={16} /> Орындау қатесі
            </div>
            <pre className="whitespace-pre-wrap text-xs text-rose-300/90 font-mono">{errorMessage}</pre>
          </div>
        )}
      </div>
    </div>
  );
}

function TabButton({
  active,
  onClick,
  icon: Icon,
  label,
  danger,
}: {
  active: boolean;
  onClick: () => void;
  icon: typeof Terminal;
  label: string;
  danger?: boolean;
}) {
  return (
    <button
      onClick={onClick}
      className={`flex items-center gap-1.5 px-4 py-2.5 text-xs font-semibold border-b-2 transition-colors whitespace-nowrap ${
        active
          ? danger
            ? 'border-rose-500 text-rose-400'
            : 'border-brand-500 text-white'
          : 'border-transparent text-slate-500 hover:text-slate-300'
      }`}
    >
      <Icon size={14} /> {label}
    </button>
  );
}
