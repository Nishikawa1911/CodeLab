import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  BookOpen,
  FlaskConical,
  Bot,
  GraduationCap,
  User,
  X,
  Code2,
  ListChecks,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

interface SidebarProps {
  open: boolean;
  onClose: () => void;
}

const studentLinks = [
  { to: '/app/dashboard', label: 'Дашборд', icon: LayoutDashboard },
  { to: '/app/courses', label: 'Курстар', icon: BookOpen },
  { to: '/app/lessons', label: 'Сабақтар мен тапсырмалар', icon: ListChecks },
  { to: '/app/lab', label: 'Виртуалды зертхана', icon: FlaskConical },
  { to: '/app/ai-assistant', label: 'AI Көмекші', icon: Bot },
  { to: '/app/profile', label: 'Профиль', icon: User },
];

const teacherLinks = [
  { to: '/app/teacher', label: 'Оқытушы кабинеті', icon: GraduationCap },
  { to: '/app/profile', label: 'Профиль', icon: User },
];

export default function Sidebar({ open, onClose }: SidebarProps) {
  const { user } = useAuth();
  const links = user?.role === 'teacher' ? [...studentLinks.slice(0, 1), ...teacherLinks] : studentLinks;

  return (
    <>
      {/* Mobile overlay */}
      {open && (
        <div
          className="fixed inset-0 z-30 bg-slate-900/50 backdrop-blur-sm lg:hidden"
          onClick={onClose}
        />
      )}

      <aside
        className={`fixed z-40 inset-y-0 left-0 w-72 shrink-0 transform bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800 transition-transform duration-300 ease-in-out lg:static lg:translate-x-0 lg:flex lg:flex-col ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex items-center justify-between px-6 h-16 border-b border-slate-200 dark:border-slate-800">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand-500 to-accent-500 text-white shadow-lg shadow-brand-500/30">
              <Code2 size={20} strokeWidth={2.5} />
            </div>
            <div>
              <p className="text-sm font-bold leading-tight text-slate-900 dark:text-white">CodeLab</p>
              <p className="text-[11px] leading-tight text-slate-400">Виртуалды зертхана</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 lg:hidden"
          >
            <X size={18} />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-4 py-5 space-y-1">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to + label}
              to={to}
              onClick={onClose}
              className={({ isActive }) =>
                `group flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-all duration-200 ${
                  isActive
                    ? 'bg-gradient-to-r from-brand-500 to-brand-600 text-white shadow-md shadow-brand-500/25'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/70 hover:translate-x-0.5'
                }`
              }
            >
              <Icon size={18} strokeWidth={2} />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="p-4 mx-4 mb-4 rounded-2xl bg-gradient-to-br from-brand-50 to-accent-50 dark:from-slate-800 dark:to-slate-800/60 border border-brand-100 dark:border-slate-700">
          <p className="text-xs font-semibold text-brand-700 dark:text-accent-400">🎓 Курстық жоба</p>
          <p className="mt-1 text-[11px] leading-snug text-slate-500 dark:text-slate-400">
            Интеллектуалды жүйелер мен ЖИ бағыты бойынша білім беру платформасы
          </p>
        </div>
      </aside>
    </>
  );
}
