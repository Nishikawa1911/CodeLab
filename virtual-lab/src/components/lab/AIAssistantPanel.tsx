// AI Programming Assistant панелі — виртуалды зертхананың ажырамас бөлігі.
// Чат терезесі + 6 арнайы функция батырмасы (Explain/Debug/Hint/Review/
// Algorithm/Complexity) + еркін сұрақ енгізу өрісі + Loading/Error күйлері.
import { useEffect, useRef, useState } from 'react';
import {
  Bot,
  Send,
  Sparkles,
  X,
  FileText,
  Bug,
  Lightbulb,
  ClipboardCheck,
  Workflow,
  Gauge,
  Loader2,
  AlertTriangle,
  FlaskConical,
} from 'lucide-react';
import type { ChatMessage } from '../../types';

interface AIAction {
  key: string;
  label: string;
  icon: typeof FileText;
  onClick: () => void;
  disabled?: boolean;
  title?: string;
}

interface AIAssistantPanelProps {
  onClose?: () => void;
  messages: ChatMessage[];
  loading: boolean;
  error: string | null;
  onSend: (text: string) => void;
  onExplainCode: () => void;
  onDebug: () => void;
  onHint: () => void;
  onCodeReview: () => void;
  onAlgorithmExplanation: () => void;
  onComplexityAnalysis: () => void;
  hasError: boolean;
  suggestions?: string[];
}

export default function AIAssistantPanel({
  onClose,
  messages,
  loading,
  error,
  onSend,
  onExplainCode,
  onDebug,
  onHint,
  onCodeReview,
  onAlgorithmExplanation,
  onComplexityAnalysis,
  hasError,
  suggestions = [],
}: AIAssistantPanelProps) {
  const [input, setInput] = useState('');
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' });
  }, [messages, loading]);

  const handleSend = () => {
    if (!input.trim() || loading) return;
    onSend(input.trim());
    setInput('');
  };

  const actions: AIAction[] = [
    { key: 'explain', label: 'Түсіндіру', icon: FileText, onClick: onExplainCode },
    { key: 'debug', label: 'Қатені талдау', icon: Bug, onClick: onDebug, disabled: !hasError, title: !hasError ? 'Алдымен кодты орындаңыз немесе қате шығарыңыз' : undefined },
    { key: 'hint', label: 'Кеңес алу', icon: Lightbulb, onClick: onHint },
    { key: 'review', label: 'Код шолу', icon: ClipboardCheck, onClick: onCodeReview },
    { key: 'algorithm', label: 'Алгоритм', icon: Workflow, onClick: onAlgorithmExplanation },
    { key: 'complexity', label: 'Күрделілік', icon: Gauge, onClick: onComplexityAnalysis },
  ];

  return (
    <div className="h-full flex flex-col bg-white dark:bg-slate-900">
      {/* Header */}
      <div className="flex items-center justify-between px-4 h-14 border-b border-slate-200 dark:border-slate-800 shrink-0">
        <div className="flex items-center gap-2">
          <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-emerald-500 to-accent-500 flex items-center justify-center text-white">
            <Bot size={16} />
          </div>
          <div>
            <p className="text-sm font-bold text-slate-800 dark:text-slate-100">AI Көмекші</p>
            <p className="text-[10px] text-emerald-500 flex items-center gap-1">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" /> онлайн
            </p>
          </div>
        </div>
        {onClose && (
          <button onClick={onClose} className="p-1.5 rounded-lg text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 lg:hidden">
            <X size={16} />
          </button>
        )}
      </div>

      {/* Action buttons — 6 функция */}
      <div className="grid grid-cols-3 gap-1.5 p-2.5 border-b border-slate-200 dark:border-slate-800 shrink-0">
        {actions.map(({ key, label, icon: Icon, onClick, disabled, title }) => (
          <button
            key={key}
            onClick={onClick}
            disabled={loading || disabled}
            title={title}
            className="flex flex-col items-center gap-1 rounded-lg px-1.5 py-2 text-[11px] font-medium text-slate-600 dark:text-slate-300 bg-slate-50 dark:bg-slate-800/60 hover:bg-brand-50 dark:hover:bg-brand-500/10 hover:text-brand-700 dark:hover:text-brand-300 disabled:opacity-35 disabled:cursor-not-allowed transition-colors"
          >
            <Icon size={15} />
            <span className="leading-none text-center">{label}</span>
          </button>
        ))}
      </div>

      {/* Messages */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((m) => (
          <div key={m.id} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div
              className={`max-w-[88%] rounded-2xl px-3.5 py-2.5 text-sm leading-relaxed ${
                m.role === 'user'
                  ? 'bg-brand-600 text-white rounded-br-md'
                  : m.isError
                  ? 'bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-500/30 rounded-bl-md'
                  : 'bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 rounded-bl-md'
              }`}
            >
              {m.role === 'assistant' && (m.modeLabel || m.isPartialHint || m.isMock) && (
                <div className="flex flex-wrap items-center gap-1 mb-1.5">
                  {m.modeLabel && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-brand-100 dark:bg-brand-500/15 text-brand-700 dark:text-brand-300 px-2 py-0.5 text-[10px] font-semibold">
                      <Sparkles size={9} /> {m.modeLabel}
                    </span>
                  )}
                  {m.isPartialHint && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-amber-100 dark:bg-amber-500/15 text-amber-700 dark:text-amber-300 px-2 py-0.5 text-[10px] font-semibold">
                      <Lightbulb size={9} /> толық шешім емес
                    </span>
                  )}
                  {m.isMock && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-slate-200 dark:bg-slate-700 text-slate-500 dark:text-slate-400 px-2 py-0.5 text-[10px] font-medium">
                      <FlaskConical size={9} /> демо режим
                    </span>
                  )}
                </div>
              )}
              <p className="whitespace-pre-line">{m.text}</p>
              {m.codeSnippet && (
                <pre className="mt-2 rounded-lg bg-slate-900 text-slate-100 p-2.5 text-xs overflow-x-auto font-mono">
                  {m.codeSnippet}
                </pre>
              )}
              <p className={`mt-1 text-[10px] ${m.role === 'user' ? 'text-brand-100' : 'text-slate-400'}`}>{m.timestamp}</p>
            </div>
          </div>
        ))}

        {/* Loading state */}
        {loading && (
          <div className="flex justify-start">
            <div className="rounded-2xl rounded-bl-md bg-slate-100 dark:bg-slate-800 px-3.5 py-2.5 flex items-center gap-2 text-sm text-slate-500 dark:text-slate-400">
              <Loader2 size={14} className="animate-spin" /> AI ойланып жатыр...
            </div>
          </div>
        )}
      </div>

      {/* Error banner */}
      {error && (
        <div className="mx-3 mb-2 flex items-start gap-2 rounded-lg bg-rose-50 dark:bg-rose-500/10 border border-rose-200 dark:border-rose-500/30 px-3 py-2 text-xs text-rose-600 dark:text-rose-300">
          <AlertTriangle size={14} className="shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      {suggestions.length > 0 && (
        <div className="px-4 pb-2 flex flex-wrap gap-1.5">
          {suggestions.map((s) => (
            <button
              key={s}
              onClick={() => onSend(s)}
              disabled={loading}
              className="flex items-center gap-1 rounded-full bg-brand-50 dark:bg-brand-500/10 text-brand-700 dark:text-brand-300 px-3 py-1.5 text-xs font-medium hover:bg-brand-100 dark:hover:bg-brand-500/20 transition-colors disabled:opacity-40"
            >
              <Sparkles size={11} /> {s}
            </button>
          ))}
        </div>
      )}

      <div className="p-3 border-t border-slate-200 dark:border-slate-800 shrink-0">
        <div className="flex items-center gap-2 rounded-xl bg-slate-100 dark:bg-slate-800 px-3 py-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Сұрағыңызды жазыңыз..."
            disabled={loading}
            className="w-full bg-transparent text-sm outline-none placeholder:text-slate-400 text-slate-700 dark:text-slate-200 disabled:opacity-60"
          />
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="shrink-0 h-7 w-7 flex items-center justify-center rounded-lg bg-brand-600 text-white hover:bg-brand-700 transition-colors disabled:opacity-40"
          >
            {loading ? <Loader2 size={13} className="animate-spin" /> : <Send size={13} />}
          </button>
        </div>
      </div>
    </div>
  );
}
