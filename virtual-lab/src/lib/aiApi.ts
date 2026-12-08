// AI Programming Assistant модулінің Backend-пен байланысатын клиенті.
// Негізгі `api` (src/lib/api.ts) клиентін қолданады — JWT, қате өңдеу, т.б.
// логика сонда орталықтандырылған, бұл файл тек типтелген функциялар ұсынады.

import { api, ApiError } from './api';
import type { BackendAIResponse, BackendAIUsage } from './adapters';

export interface AIRequestContext {
  code?: string;
  language?: string;
  taskId?: string;
  executionOutput?: string;
  errorMessage?: string;
}

function toPayload(ctx: AIRequestContext, extra: Record<string, unknown> = {}) {
  return {
    code: ctx.code || undefined,
    language: ctx.language || undefined,
    task_id: ctx.taskId || undefined,
    execution_output: ctx.executionOutput || undefined,
    error_message: ctx.errorMessage || undefined,
    ...extra,
  };
}

export const aiApi = {
  /** 1) Explain Code — кодты жол-жолымен түсіндіру */
  explainCode: (ctx: AIRequestContext) => api.post<BackendAIResponse>('/ai/explain', toPayload(ctx)),

  /** 2) Debug Assistant — қатені талдау */
  debug: (ctx: AIRequestContext) => api.post<BackendAIResponse>('/ai/debug', toPayload(ctx)),

  /** 3) Hint Generator — бағыттаушы кеңес (толық шешім берілмейді) */
  hint: (ctx: AIRequestContext, hintLevel: 1 | 2 | 3 = 1) =>
    api.post<BackendAIResponse>('/ai/hint', toPayload(ctx, { hint_level: hintLevel })),

  /** 4) Code Review — кодтың сапасын/құрылымын талдау */
  codeReview: (ctx: AIRequestContext) => api.post<BackendAIResponse>('/ai/review', toPayload(ctx)),

  /** 5) Algorithm Explanation — алгоритмді түсіндіру */
  algorithmExplanation: (ctx: AIRequestContext, algorithmName?: string) =>
    api.post<BackendAIResponse>('/ai/algorithm', toPayload(ctx, { algorithm_name: algorithmName || undefined })),

  /** 6) Complexity Analysis — уақыттық/жадылық күрделілікті талдау */
  complexityAnalysis: (ctx: AIRequestContext) => api.post<BackendAIResponse>('/ai/complexity', toPayload(ctx)),

  /** 7) AI Chat — еркін сұрақ-жауап (әңгіме тарихымен) */
  chat: (message: string, ctx: AIRequestContext, history: { role: string; text: string }[] = []) =>
    api.post<BackendAIResponse>('/ai/chat', toPayload(ctx, { message, history })),

  /** Ағымдағы сағаттық лимит күйі */
  usage: () => api.get<BackendAIUsage>('/ai/usage'),
};

export { ApiError };
