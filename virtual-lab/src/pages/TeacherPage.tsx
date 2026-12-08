import { useEffect, useMemo, useState } from 'react';
import { Users, BookOpen, TrendingUp, AlertCircle, Search, Loader2 } from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from 'recharts';
import StatCard from '../components/ui/StatCard';
import Badge from '../components/ui/Badge';
import { api } from '../lib/api';
import { mapCourse, mapRosterItem, type BackendCourse, type BackendStudentRosterItem, type StudentRosterRow } from '../lib/adapters';
import { useAuth } from '../context/AuthContext';

const statusTone = { excellent: 'success', active: 'brand', at_risk: 'danger' } as const;
const statusLabel = { excellent: 'Үздік', active: 'Белсенді', at_risk: 'Назар аудару керек' } as const;

export default function TeacherPage() {
  const { user } = useAuth();
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [myCourses, setMyCourses] = useState<{ id: string; title: string }[]>([]);
  const [roster, setRoster] = useState<StudentRosterRow[]>([]);

  useEffect(() => {
    if (!user) return;
    let cancelled = false;
    setLoading(true);
    setError(null);

    (async () => {
      try {
        // 1) Барлық курстардан өзіме (оқытушыға) тиесілі курстарды іріктеймін
        const allCourses = await api.get<BackendCourse[]>('/courses');
        const mine = allCourses
          .map((c) => mapCourse(c))
          .filter((c) => c.teacherId === user.id);

        if (cancelled) return;
        setMyCourses(mine.map((c) => ({ id: c.id, title: c.title })));

        // 2) Әр курс үшін студенттер тізімін (roster) параллель жүктеймін
        const rosterLists = await Promise.all(
          mine.map((c) =>
            api
              .get<BackendStudentRosterItem[]>(`/courses/${c.id}/students`)
              .then((items) => items.map((it) => mapRosterItem(it, c.id, c.title)))
              .catch(() => [] as StudentRosterRow[])
          )
        );

        if (!cancelled) setRoster(rosterLists.flat());
      } catch {
        if (!cancelled) setError('Деректерді жүктеу мүмкін болмады. Серверді тексеріңіз.');
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [user]);

  const filtered = roster.filter(
    (s) => s.name.toLowerCase().includes(query.toLowerCase()) || s.email.toLowerCase().includes(query.toLowerCase())
  );

  const uniqueStudents = useMemo(() => new Set(roster.map((r) => r.studentId)).size, [roster]);
  const avgProgress = useMemo(
    () => (roster.length ? Math.round(roster.reduce((sum, r) => sum + r.progressPercent, 0) / roster.length) : 0),
    [roster]
  );
  const atRiskCount = useMemo(() => roster.filter((r) => r.status === 'at_risk').length, [roster]);

  const courseScores = useMemo(
    () =>
      myCourses.map((c) => {
        const rows = roster.filter((r) => r.courseId === c.id);
        const avg = rows.length ? Math.round(rows.reduce((s, r) => s + r.progressPercent, 0) / rows.length) : 0;
        return { name: c.title.length > 14 ? c.title.slice(0, 14) + '…' : c.title, avg };
      }),
    [myCourses, roster]
  );

  if (loading) {
    return (
      <div className="flex h-[50vh] items-center justify-center">
        <Loader2 className="animate-spin text-brand-500" size={32} />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Оқытушы кабинеті</h1>
        <p className="mt-1 text-slate-500 dark:text-slate-400">Студенттердің үлгерімі мен курс статистикасын бақылаңыз</p>
      </div>

      {error && (
        <div className="rounded-xl bg-rose-50 dark:bg-rose-500/10 border border-rose-200 dark:border-rose-500/30 px-4 py-3 text-sm text-rose-600 dark:text-rose-300">
          {error}
        </div>
      )}

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard icon={Users} label="Белсенді студенттер" value={uniqueStudents} colorClass="from-blue-500 to-indigo-600" />
        <StatCard icon={BookOpen} label="Жүргізіліп жатқан курстар" value={myCourses.length} colorClass="from-purple-500 to-fuchsia-600" />
        <StatCard icon={TrendingUp} label="Орташа үлгерім" value={`${avgProgress}%`} colorClass="from-emerald-500 to-teal-600" />
        <StatCard icon={AlertCircle} label="Назар аудару қажет" value={atRiskCount} colorClass="from-rose-500 to-pink-600" />
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 card-surface rounded-2xl p-6">
          <h3 className="font-bold text-slate-900 dark:text-white mb-4">Курстар бойынша орташа балл</h3>
          {courseScores.length === 0 ? (
            <p className="text-sm text-slate-400 py-10 text-center">Әзірге өз атыңыздан құрылған курс жоқ</p>
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={courseScores} margin={{ left: -20 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-slate-100 dark:text-slate-800" />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#94a3b8' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 12, fill: '#94a3b8' }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ borderRadius: 12, fontSize: 13 }} cursor={{ fill: 'rgba(148,163,184,0.08)' }} />
                <Bar dataKey="avg" fill="#4e6ef5" radius={[8, 8, 0, 0]} name="Орташа прогресс" />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="card-surface rounded-2xl p-6">
          <h3 className="font-bold text-slate-900 dark:text-white mb-4">Назар аударуды қажет ететін студенттер</h3>
          <div className="space-y-3">
            {roster.filter((s) => s.status === 'at_risk').length === 0 && (
              <p className="text-sm text-slate-400">Қазір назар аударуды қажет ететін студент жоқ 🎉</p>
            )}
            {roster
              .filter((s) => s.status === 'at_risk')
              .map((s) => (
                <div key={`${s.studentId}-${s.courseId}`} className="flex items-center gap-3 p-3 rounded-xl bg-rose-50/60 dark:bg-rose-500/5 border border-rose-100 dark:border-rose-500/10">
                  <div className="h-9 w-9 rounded-full bg-rose-200 dark:bg-rose-500/20 flex items-center justify-center text-xs font-bold text-rose-700 dark:text-rose-300">
                    {s.name.split(' ').map((n) => n[0]).join('')}
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-semibold text-slate-800 dark:text-slate-100 truncate">{s.name}</p>
                    <p className="text-xs text-slate-500 dark:text-slate-400">{s.courseTitle} — прогресс: {s.progressPercent}%</p>
                  </div>
                </div>
              ))}
          </div>
        </div>
      </div>

      <div className="card-surface rounded-2xl overflow-hidden">
        <div className="flex items-center justify-between p-5 border-b border-slate-100 dark:border-slate-800">
          <h3 className="font-bold text-slate-900 dark:text-white">Студенттер тізімі</h3>
          <div className="flex items-center gap-2 rounded-xl bg-slate-100 dark:bg-slate-800 px-3 py-2">
            <Search size={15} className="text-slate-400" />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Студент іздеу..."
              className="bg-transparent text-sm outline-none placeholder:text-slate-400 text-slate-700 dark:text-slate-200"
            />
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-slate-400 border-b border-slate-100 dark:border-slate-800">
                <th className="px-5 py-3 font-medium">Студент</th>
                <th className="px-5 py-3 font-medium">Курс</th>
                <th className="px-5 py-3 font-medium">Прогресс</th>
                <th className="px-5 py-3 font-medium">Тапсырмалар</th>
                <th className="px-5 py-3 font-medium">Ұпай</th>
                <th className="px-5 py-3 font-medium">Соңғы белсенділік</th>
                <th className="px-5 py-3 font-medium">Статус</th>
              </tr>
            </thead>
            <tbody>
              {filtered.length === 0 && (
                <tr>
                  <td colSpan={7} className="px-5 py-8 text-center text-slate-400">
                    {roster.length === 0 ? 'Әзірге курстарыңызға тіркелген студент жоқ' : 'Ештеңе табылмады'}
                  </td>
                </tr>
              )}
              {filtered.map((s) => (
                <tr key={`${s.studentId}-${s.courseId}`} className="border-b border-slate-50 dark:border-slate-800/60 last:border-0 hover:bg-slate-50 dark:hover:bg-slate-800/40 transition-colors">
                  <td className="px-5 py-3.5">
                    <div className="flex items-center gap-2.5">
                      <div className="h-8 w-8 rounded-full bg-gradient-to-br from-brand-400 to-accent-400 flex items-center justify-center text-xs font-bold text-white">
                        {s.name.split(' ').map((n) => n[0]).join('')}
                      </div>
                      <div>
                        <p className="font-medium text-slate-800 dark:text-slate-100">{s.name}</p>
                        <p className="text-[11px] text-slate-400">{s.email}</p>
                      </div>
                    </div>
                  </td>
                  <td className="px-5 py-3.5 text-slate-500 dark:text-slate-400">{s.courseTitle}</td>
                  <td className="px-5 py-3.5">
                    <div className="flex items-center gap-2">
                      <div className="w-20 h-1.5 rounded-full bg-slate-200 dark:bg-slate-700 overflow-hidden">
                        <div
                          className={`h-1.5 rounded-full ${s.progressPercent > 75 ? 'bg-emerald-500' : s.progressPercent > 25 ? 'bg-amber-500' : 'bg-rose-500'}`}
                          style={{ width: `${s.progressPercent}%` }}
                        />
                      </div>
                      <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">{s.progressPercent}%</span>
                    </div>
                  </td>
                  <td className="px-5 py-3.5 text-slate-500 dark:text-slate-400">
                    {s.completedTasks}/{s.totalTasks}
                  </td>
                  <td className="px-5 py-3.5 text-slate-500 dark:text-slate-400">{s.totalScore}</td>
                  <td className="px-5 py-3.5 text-slate-500 dark:text-slate-400">
                    {s.lastSubmissionAt ? new Date(s.lastSubmissionAt).toLocaleDateString('kk-KZ') : '—'}
                  </td>
                  <td className="px-5 py-3.5">
                    <Badge tone={statusTone[s.status]}>{statusLabel[s.status]}</Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
