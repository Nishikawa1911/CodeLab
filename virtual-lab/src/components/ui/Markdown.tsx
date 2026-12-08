import ReactMarkdown, { type Components } from 'react-markdown';
import remarkGfm from 'remark-gfm';
import clsx from 'clsx';

// Сабақ теориясы мен тапсырма сипаттамасы Markdown форматында сақталады.
// Қауіпсіздік: react-markdown шикі HTML-ді рендерлемейді (rehype-raw қосылмаған).
const components: Components = {
  h1: ({ children }) => <h3 className="mt-5 first:mt-0 mb-2 text-lg font-bold text-slate-900 dark:text-white">{children}</h3>,
  h2: ({ children }) => <h4 className="mt-4 mb-2 text-base font-bold text-slate-800 dark:text-slate-100">{children}</h4>,
  h3: ({ children }) => <h5 className="mt-3 mb-1.5 text-sm font-bold text-slate-800 dark:text-slate-100">{children}</h5>,
  p: ({ children }) => <p className="my-2 leading-relaxed">{children}</p>,
  ul: ({ children }) => <ul className="my-2 ml-5 list-disc space-y-1">{children}</ul>,
  ol: ({ children }) => <ol className="my-2 ml-5 list-decimal space-y-1">{children}</ol>,
  a: ({ children, href }) => (
    <a href={href} target="_blank" rel="noreferrer" className="text-brand-600 dark:text-brand-400 underline">
      {children}
    </a>
  ),
  blockquote: ({ children }) => (
    <blockquote className="my-3 rounded-r-xl border-l-4 border-amber-400 bg-amber-50 dark:bg-amber-500/10 px-4 py-1 text-amber-800 dark:text-amber-200">
      {children}
    </blockquote>
  ),
  pre: ({ children }) => (
    <pre className="my-3 overflow-x-auto rounded-xl bg-slate-900 dark:bg-slate-950 p-4 text-[13px] leading-relaxed text-slate-100">
      {children}
    </pre>
  ),
  code: ({ className, children }) =>
    className ? (
      <code className={clsx(className, 'font-mono')}>{children}</code>
    ) : (
      <code className="rounded-md bg-slate-100 dark:bg-slate-800 px-1.5 py-0.5 font-mono text-[0.85em] text-brand-700 dark:text-brand-300">
        {children}
      </code>
    ),
  table: ({ children }) => (
    <div className="my-3 overflow-x-auto">
      <table className="w-full border-collapse text-sm">{children}</table>
    </div>
  ),
  th: ({ children }) => (
    <th className="border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-1.5 text-left font-semibold">
      {children}
    </th>
  ),
  td: ({ children }) => <td className="border border-slate-200 dark:border-slate-700 px-3 py-1.5 align-top">{children}</td>,
};

export default function Markdown({ children, className }: { children: string; className?: string }) {
  return (
    <div className={clsx('text-sm text-slate-600 dark:text-slate-300', className)}>
      <ReactMarkdown remarkPlugins={[remarkGfm]} components={components}>
        {children}
      </ReactMarkdown>
    </div>
  );
}
