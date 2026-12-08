import { useEffect, useState } from 'react';
import { Mail, MapPin, Calendar, Edit3, Trophy, Flame, CheckCircle2, Sun, Moon, Loader2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { api, ApiError } from '../lib/api';
import { mapCourse, mapUser, type BackendCourse, type BackendProgressOverview, type BackendUser } from '../lib/adapters';
import type { Course } from '../types';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';

const tabs = ['Жалпы ақпарат', 'Курстар', 'Жетістіктер', 'Баптаулар'] as const;

export default function ProfilePage() {
  const { user, setUser } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [tab, setTab] = useState<(typeof tabs)[number]>('Жалпы ақпарат');
  const [editMode, setEditMode] = useState(false);
  const [bio, setBio] = useState(user?.bio ?? '');
  const [saving, setSaving] = useState(false);

  const [progress, setProgress] = useState<BackendProgressOverview | null>(null);
  const [myCourses, setMyCourses] = useState<Course[]>([]);

  useEffect(() => {
    if (user?.role !== 'student') return;
    api.get<BackendProgressOverview>('/progress').then(setProgress).catch(() => undefined);
    api
      .get<BackendCourse[]>('/courses/my')
      .then((data) => setMyCourses(data.map(mapCourse)))
      .catch(() => undefined);
  }, [user?.role]);

  if (!user) return null;

  const handleSaveBio = async () => {
    setSaving(true);
    try {
      const updated = await api.patch<BackendUser>('/users/me', { bio });
      setUser(mapUser(updated));
      setEditMode(false);
    } catch (err) {
      alert(err instanceof ApiError ? err.message : 'Сақтау мүмкін болмады');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="card-surface rounded-2xl p-6 sm:p-8 relative overflow-hidden">
        <div className="absolute inset-0 h-28 bg-gradient-to-br from-brand-500 to-accent-500" />
        <div className="relative flex flex-col sm:flex-row items-start sm:items-end gap-5 pt-8">
          <div className="h-24 w-24 rounded-2xl bg-white dark:bg-slate-900 p-1.5 shadow-lg">
            <div className="h-full w-full rounded-xl bg-gradient-to-br from-brand-500 to-accent-500 flex items-center justify-center text-2xl font-bold text-white">
              {user.firstName[0]}
              {user.lastName[0]}
            </div>
          </div>
          <div className="flex-1 pt-10 sm:pt-0">
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="text-xl font-bold text-slate-900 dark:text-white">
                {user.firstName} {user.lastName}
              </h1>
              <Badge tone="brand">{user.role === 'teacher' ? 'Оқытушы' : `${user.course}-курс студенті`}</Badge>
            </div>
            <div className="mt-2 flex flex-wrap items-center gap-4 text-sm text-slate-500 dark:text-slate-400">
              <span className="flex items-center gap-1.5">
                <Mail size={14} /> {user.email}
              </span>
              {user.group && (
                <span className="flex items-center gap-1.5">
                  <MapPin size={14} /> {user.group} тобы
                </span>
              )}
              <span className="flex items-center gap-1.5">
                <Calendar size={14} /> {new Date(user.joinedAt).toLocaleDateString('kk-KZ', { year: 'numeric', month: 'long' })} тіркелген
              </span>
            </div>
          </div>
          <Button variant="secondary" icon={<Edit3 size={15} />} onClick={() => setEditMode((v) => !v)}>
            Профильді өңдеу
          </Button>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 rounded-xl bg-slate-100 dark:bg-slate-800 p-1 w-fit overflow-x-auto">
        {tabs.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`whitespace-nowrap rounded-lg px-4 py-2 text-sm font-semibold transition-colors ${
              tab === t ? 'bg-white dark:bg-slate-700 shadow text-brand-600 dark:text-brand-300' : 'text-slate-500 dark:text-slate-400'
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === 'Жалпы ақпарат' && (
        <div className="grid lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 card-surface rounded-2xl p-6">
            <h3 className="font-bold text-slate-900 dark:text-white mb-3">Өзім туралы</h3>
            {editMode ? (
              <div className="space-y-3">
                <textarea
                  value={bio}
                  onChange={(e) => setBio(e.target.value)}
                  rows={4}
                  className="w-full rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-3 text-sm outline-none focus:ring-2 focus:ring-brand-500/40 text-slate-700 dark:text-slate-200"
                />
                <Button size="sm" disabled={saving} onClick={handleSaveBio}>
                  {saving ? <Loader2 size={14} className="animate-spin" /> : 'Сақтау'}
                </Button>
              </div>
            ) : (
              <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">{bio || 'Әзірге сипаттама қосылмаған.'}</p>
            )}

            <div className="mt-6 grid sm:grid-cols-3 gap-4">
              {[
                { icon: CheckCircle2, label: 'Орындалған тапсырмалар', value: progress ? `${progress.completed_tasks}` : '—', color: 'text-emerald-500' },
                { icon: Trophy, label: 'Жалпы ұпай', value: progress ? `${progress.total_points}` : '—', color: 'text-amber-500' },
                { icon: Flame, label: 'Белсенділік сериясы', value: progress ? `${progress.streak_days} күн` : '—', color: 'text-rose-500' },
              ].map((s) => (
                <div key={s.label} className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-4 text-center">
                  <s.icon size={20} className={`mx-auto ${s.color}`} />
                  <p className="mt-2 font-bold text-lg text-slate-800 dark:text-slate-100">{s.value}</p>
                  <p className="text-xs text-slate-500 dark:text-slate-400">{s.label}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="card-surface rounded-2xl p-6">
            <h3 className="font-bold text-slate-900 dark:text-white mb-4">Бағдарламалау тілдері</h3>
            <div className="space-y-3">
              {[
                { lang: 'Python', pct: 85 },
                { lang: 'JavaScript', pct: 42 },
                { lang: 'C++', pct: 20 },
              ].map((l) => (
                <div key={l.lang}>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="font-medium text-slate-700 dark:text-slate-300">{l.lang}</span>
                    <span className="text-slate-400">{l.pct}%</span>
                  </div>
                  <div className="h-2 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                    <div className="h-2 rounded-full bg-gradient-to-r from-brand-500 to-accent-500" style={{ width: `${l.pct}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {tab === 'Курстар' && (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {myCourses.map((c) => (
            <div key={c.id} className="card-surface rounded-2xl p-5 flex items-center gap-4">
              <div className={`h-12 w-12 rounded-xl bg-gradient-to-br ${c.coverColor} flex items-center justify-center text-xl shrink-0`}>
                {c.icon}
              </div>
              <div className="min-w-0">
                <p className="font-semibold text-sm text-slate-800 dark:text-slate-100 truncate">{c.title}</p>
                <p className="text-xs text-slate-400 mt-0.5">
                  {c.completedLessons}/{c.totalLessons} сабақ
                </p>
              </div>
            </div>
          ))}
          {myCourses.length === 0 && (
            <p className="text-sm text-slate-400 col-span-full text-center py-8">Әзірге тіркелген курс жоқ</p>
          )}
        </div>
      )}

      {tab === 'Жетістіктер' && (
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {[
            ['🏆', 'Топ-10 студент', 'Python курсында топ-10-ға кірдіңіз'],
            ['🔥', '12 күндік серия', 'Үздіксіз 12 күн оқыдыңыз'],
            ['⚡', 'Жылдам шешуші', '5 тапсырманы 10 минуттан тез шештіңіз'],
            ['🎯', 'Дәлдік шебері', '10 тапсырманы бірінші талпыныста өттіңіз'],
            ['📚', 'Білімқұмар', '3 курсты бір уақытта оқып жатырсыз'],
            ['🌟', 'Үздік студент', 'Апта қорытындысында үздік нәтиже'],
          ].map(([icon, title, desc]) => (
            <div key={title} className="card-surface rounded-2xl p-5 text-center hover:-translate-y-1 transition-transform">
              <span className="text-4xl">{icon}</span>
              <p className="mt-3 font-bold text-sm text-slate-800 dark:text-slate-100">{title}</p>
              <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{desc}</p>
            </div>
          ))}
        </div>
      )}

      {tab === 'Баптаулар' && (
        <div className="card-surface rounded-2xl p-6 max-w-xl space-y-5">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-semibold text-sm text-slate-800 dark:text-slate-100">Қараңғы режим</p>
              <p className="text-xs text-slate-500 dark:text-slate-400">Интерфейс түсін ауыстыру</p>
            </div>
            <button
              onClick={toggleTheme}
              className="h-9 w-16 rounded-full bg-slate-200 dark:bg-brand-600 relative transition-colors"
            >
              <span
                className={`absolute top-1 h-7 w-7 rounded-full bg-white shadow flex items-center justify-center transition-all ${
                  theme === 'dark' ? 'left-8' : 'left-1'
                }`}
              >
                {theme === 'dark' ? <Moon size={14} className="text-brand-600" /> : <Sun size={14} className="text-amber-500" />}
              </span>
            </button>
          </div>
          <div className="flex items-center justify-between border-t border-slate-100 dark:border-slate-800 pt-5">
            <div>
              <p className="font-semibold text-sm text-slate-800 dark:text-slate-100">Email хабарландырулар</p>
              <p className="text-xs text-slate-500 dark:text-slate-400">Жаңа тапсырмалар туралы хабарлама алу</p>
            </div>
            <button className="h-9 w-16 rounded-full bg-brand-600 relative">
              <span className="absolute top-1 left-8 h-7 w-7 rounded-full bg-white shadow" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
