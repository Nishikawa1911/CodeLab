interface ProgressBarProps {
  value: number; // 0-100
  colorClass?: string;
  heightClass?: string;
  showLabel?: boolean;
}

export default function ProgressBar({
  value,
  colorClass = 'bg-gradient-to-r from-brand-500 to-accent-500',
  heightClass = 'h-2',
  showLabel = false,
}: ProgressBarProps) {
  const clamped = Math.min(100, Math.max(0, value));
  return (
    <div className="w-full">
      <div className={`w-full ${heightClass} rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden`}>
        <div
          className={`${heightClass} rounded-full ${colorClass} transition-all duration-700 ease-out`}
          style={{ width: `${clamped}%` }}
        />
      </div>
      {showLabel && (
        <p className="mt-1 text-xs font-medium text-slate-500 dark:text-slate-400">{clamped}% орындалды</p>
      )}
    </div>
  );
}
