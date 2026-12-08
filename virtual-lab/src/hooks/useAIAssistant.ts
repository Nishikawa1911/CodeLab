// AI Programming Assistant панелінің күй-жайын (state) басқаратын хук.
// LabPage мұны шақырып, ConsolePanel/Editor-дан алынған контекст (код, тіл,
// тапсырма id, орындау нәтижесі, қате хабарламасы) бойынша AI функцияларын іске қосады.
import { useCallback, useState } from 'react';
import { aiApi, ApiError, type AIRequestContext } from '../lib/aiApi';
import { AI_MODE_LABELS } from '../lib/adapters';
import type { ChatMessage } from '../types';

let msgId = 0;
const nextMsgId = () => `ai-msg-${++msgId}-${Date.now()}`;
const nowLabel = () => new Date().toLocaleTimeString('kk-KZ', { hour: '2-digit', minute: '2-digit' });

const WELCOME: ChatMessage = {
  id: 'welcome',
  role: 'assistant',
  text: 'Сәлем! 👋 Тапсырма бойынша сұрағың болса, кодыңда қате шықса немесе кеңес керек болса — төмендегі батырмалардың бірін бас немесе маған жаз.',
  timestamp: nowLabel(),
};

export function useAIAssistant(getContext: () => AIRequestContext) {
  const [messages, setMessages] = useState<ChatMessage[]>([WELCOME]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hintLevel, setHintLevel] = useState<1 | 2 | 3>(1);

  const pushUser = useCallback((text: string) => {
    setMessages((prev) => [...prev, { id: nextMsgId(), role: 'user', text, timestamp: nowLabel() }]);
  }, []);

  const run = useCallback(
    async (label: string, action: () => Promise<Awaited<ReturnType<typeof aiApi.chat>>>, userText?: string) => {
      if (userText) pushUser(userText);
      setLoading(true);
      setError(null);
      try {
        const res = await action();
        setMessages((prev) => [
          ...prev,
          {
            id: nextMsgId(),
            role: 'assistant',
            text: res.answer,
            timestamp: nowLabel(),
            codeSnippet: res.code_snippet ?? undefined,
            modeLabel: AI_MODE_LABELS[res.mode],
            isPartialHint: res.is_partial_hint,
            isMock: res.is_mock,
          },
        ]);
      } catch (err) {
        const message =
          err instanceof ApiError
            ? err.code === 'AI_RATE_LIMIT_EXCEEDED'
              ? err.message
              : err.message
            : 'AI көмекшісімен байланыс орнату мүмкін болмады. Интернет байланысын немесе серверді тексеріңіз.';
        setError(message);
        setMessages((prev) => [
          ...prev,
          {
            id: nextMsgId(),
            role: 'assistant',
            text: message,
            timestamp: nowLabel(),
            modeLabel: label,
            isError: true,
          },
        ]);
      } finally {
        setLoading(false);
      }
    },
    [pushUser]
  );

  const explainCode = useCallback(
    () => run('Кодты түсіндіру', () => aiApi.explainCode(getContext()), 'Кодымды түсіндіріп берші'),
    [run, getContext]
  );

  const debug = useCallback(
    () => run('Қатені талдау', () => aiApi.debug(getContext()), 'Неге қате шығып тұр?'),
    [run, getContext]
  );

  const hint = useCallback(() => {
    const level = hintLevel;
    setHintLevel((l) => (l < 3 ? ((l + 1) as 1 | 2 | 3) : 3));
    return run('Кеңес алу', () => aiApi.hint(getContext(), level), `Кеңес бер (${level}-деңгей)`);
  }, [run, getContext, hintLevel]);

  const codeReview = useCallback(
    () => run('Код шолу', () => aiApi.codeReview(getContext()), 'Кодымды шолып, бағала'),
    [run, getContext]
  );

  const algorithmExplanation = useCallback(
    () => run('Алгоритм түсіндірмесі', () => aiApi.algorithmExplanation(getContext()), 'Алгоритм қалай жұмыс істейді?'),
    [run, getContext]
  );

  const complexityAnalysis = useCallback(
    () => run('Күрделілік талдауы', () => aiApi.complexityAnalysis(getContext()), 'Күрделілікті талда'),
    [run, getContext]
  );

  const sendChat = useCallback(
    (text: string) => {
      const history = messages
        .filter((m) => m.id !== 'welcome')
        .slice(-6)
        .map((m) => ({ role: m.role, text: m.text }));
      return run('Сұхбат', () => aiApi.chat(text, getContext(), history), text);
    },
    [run, getContext, messages]
  );

  return {
    messages,
    loading,
    error,
    hintLevel,
    explainCode,
    debug,
    hint,
    codeReview,
    algorithmExplanation,
    complexityAnalysis,
    sendChat,
  };
}
