import { useState } from 'react';
import { Bot, Send, Sparkles, Code2, BookOpen, Bug, Trash2 } from 'lucide-react';
import { initialChatMessages } from '../data/mockData';
import type { ChatMessage } from '../types';
import { aiApi, ApiError } from '../lib/aiApi';

const quickPrompts = [
  { icon: Bug, text: 'Кодымдағы қатені тап' },
  { icon: BookOpen, text: 'Тақырыпты түсіндір' },
  { icon: Code2, text: 'Кодты оптимизациялау' },
  { icon: Sparkles, text: 'Мысал келтір' },
];

export default function AIAssistantPage() {
  const [messages, setMessages] = useState<ChatMessage[]>(initialChatMessages);
  const [input, setInput] = useState('');
  const [typing, setTyping] = useState(false);

  const handleSend = async (text?: string) => {
    const value = text ?? input;
    if (!value.trim()) return;

    const userMsg: ChatMessage = {
      id: `m-${Date.now()}`,
      role: 'user',
      text: value,
      timestamp: new Date().toLocaleTimeString('kk-KZ', { hour: '2-digit', minute: '2-digit' }),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setTyping(true);

    try {
      const history = messages.slice(-6).map((m) => ({ role: m.role, text: m.text }));
      const response = await aiApi.chat(value, {}, history);
      setMessages((prev) => [
        ...prev,
        {
          id: `m-${Date.now() + 1}`,
          role: 'assistant',
          text: response.answer,
          timestamp: new Date().toLocaleTimeString('kk-KZ', { hour: '2-digit', minute: '2-digit' }),
          codeSnippet: response.code_snippet ?? undefined,
          isMock: response.is_mock,
        },
      ]);
    } catch (err) {
      const message =
        err instanceof ApiError
          ? err.message
          : 'Кешіріңіз, AI көмекшісімен байланыс орнату мүмкін болмады. Сәл кейінірек қайталап көріңіз.';
      setMessages((prev) => [
        ...prev,
        {
          id: `m-${Date.now() + 1}`,
          role: 'assistant',
          text: message,
          timestamp: new Date().toLocaleTimeString('kk-KZ', { hour: '2-digit', minute: '2-digit' }),
          isError: true,
        },
      ]);
    } finally {
      setTyping(false);
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-7rem)] lg:h-[calc(100vh-8rem)]">
      <div className="flex items-center justify-between mb-5">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2.5">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-500 to-accent-500 text-white">
              <Bot size={18} />
            </span>
            AI Assistant
          </h1>
          <p className="mt-1 text-slate-500 dark:text-slate-400 text-sm">Кодтағы қателерді талдайды және тақырыпты түсіндіреді</p>
        </div>
        <button
          onClick={() => setMessages(initialChatMessages.slice(0, 1))}
          className="flex items-center gap-1.5 text-sm text-slate-400 hover:text-rose-500 transition-colors"
        >
          <Trash2 size={15} /> Тарихты тазарту
        </button>
      </div>

      <div className="flex-1 card-surface rounded-2xl flex flex-col min-h-0 overflow-hidden">
        <div className="flex-1 overflow-y-auto p-5 space-y-5">
          {messages.map((m) => (
            <div key={m.id} className={`flex gap-3 ${m.role === 'user' ? 'flex-row-reverse' : ''}`}>
              <div
                className={`h-8 w-8 shrink-0 rounded-lg flex items-center justify-center text-white text-xs font-bold ${
                  m.role === 'user' ? 'bg-slate-700' : 'bg-gradient-to-br from-emerald-500 to-accent-500'
                }`}
              >
                {m.role === 'user' ? 'Сіз' : <Bot size={15} />}
              </div>
              <div
                className={`max-w-xl rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                  m.role === 'user'
                    ? 'bg-brand-600 text-white rounded-tr-md'
                    : 'bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 rounded-tl-md'
                }`}
              >
                <p className="whitespace-pre-line">{m.text}</p>
                {m.codeSnippet && (
                  <pre className="mt-2.5 rounded-xl bg-slate-900 text-slate-100 p-3 text-xs overflow-x-auto font-mono">
                    {m.codeSnippet}
                  </pre>
                )}
                <p className={`mt-1.5 text-[11px] ${m.role === 'user' ? 'text-brand-100' : 'text-slate-400'}`}>{m.timestamp}</p>
              </div>
            </div>
          ))}

          {typing && (
            <div className="flex gap-3">
              <div className="h-8 w-8 shrink-0 rounded-lg flex items-center justify-center bg-gradient-to-br from-emerald-500 to-accent-500 text-white">
                <Bot size={15} />
              </div>
              <div className="rounded-2xl rounded-tl-md bg-slate-100 dark:bg-slate-800 px-4 py-3.5 flex gap-1.5">
                {[0, 1, 2].map((i) => (
                  <span
                    key={i}
                    className="h-1.5 w-1.5 rounded-full bg-slate-400 animate-pulse-soft"
                    style={{ animationDelay: `${i * 0.15}s` }}
                  />
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="p-4 border-t border-slate-100 dark:border-slate-800 space-y-3 shrink-0">
          <div className="flex flex-wrap gap-2">
            {quickPrompts.map((p) => (
              <button
                key={p.text}
                onClick={() => handleSend(p.text)}
                className="flex items-center gap-1.5 rounded-full border border-slate-200 dark:border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
              >
                <p.icon size={13} className="text-brand-500" /> {p.text}
              </button>
            ))}
          </div>
          <div className="flex items-center gap-2 rounded-2xl bg-slate-100 dark:bg-slate-800 px-4 py-3">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              placeholder="Сұрағыңызды немесе кодыңызды жазыңыз..."
              className="w-full bg-transparent text-sm outline-none placeholder:text-slate-400 text-slate-700 dark:text-slate-200"
            />
            <button
              onClick={() => handleSend()}
              className="shrink-0 h-9 w-9 flex items-center justify-center rounded-xl bg-brand-600 text-white hover:bg-brand-700 transition-colors"
            >
              <Send size={15} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
