import { Lightbulb, Target, ListChecks } from 'lucide-react';
import type { Task } from '../../types';
import Badge from '../ui/Badge';
import Markdown from '../ui/Markdown';

const difficultyTone = { Жеңіл: 'success', Орташа: 'warning', Қиын: 'danger' } as const;

export default function TaskDescriptionPanel({ task }: { task: Task }) {
  return (
    <div className="h-full overflow-y-auto p-5 space-y-5">
      <div>
        <div className="flex items-center gap-2 flex-wrap">
          <Badge tone={difficultyTone[task.difficulty]}>{task.difficulty}</Badge>
          <Badge tone="brand">{task.points} ұпай</Badge>
        </div>
        <h2 className="mt-3 text-lg font-bold text-slate-900 dark:text-white">{task.title}</h2>
      </div>

      <div>
        <div className="flex items-center gap-1.5 text-sm font-semibold text-slate-700 dark:text-slate-200 mb-2">
          <Target size={15} className="text-brand-500" /> Тапсырма сипаттамасы
        </div>
        <Markdown className="dark:text-slate-400">{task.description}</Markdown>
      </div>

      <div>
        <div className="flex items-center gap-1.5 text-sm font-semibold text-slate-700 dark:text-slate-200 mb-2">
          <ListChecks size={15} className="text-brand-500" /> Тест мысалдары
        </div>
        <div className="space-y-2">
          {task.tests.map((t, i) => (
            <div key={t.id} className="rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-100 dark:border-slate-800 p-3 font-mono text-xs">
              <p className="text-slate-400">Тест #{i + 1}</p>
              <p className="mt-1 text-slate-700 dark:text-slate-300">
                <span className="text-brand-500">Кіру:</span>{' '}
                <span className="whitespace-pre-wrap align-top inline-block">{t.input}</span>
              </p>
              <p className="text-slate-700 dark:text-slate-300">
                <span className="text-emerald-500">Шығу:</span>{' '}
                <span className="whitespace-pre-wrap align-top inline-block">{t.expectedOutput}</span>
              </p>
            </div>
          ))}
        </div>
      </div>

      {task.hint && (
        <div className="rounded-xl bg-amber-50 dark:bg-amber-500/10 border border-amber-100 dark:border-amber-500/20 p-3.5">
          <div className="flex items-center gap-1.5 text-sm font-semibold text-amber-700 dark:text-amber-400 mb-1">
            <Lightbulb size={15} /> Кеңес
          </div>
          <p className="text-xs text-amber-700/80 dark:text-amber-300/80 leading-relaxed">{task.hint}</p>
        </div>
      )}
    </div>
  );
}
