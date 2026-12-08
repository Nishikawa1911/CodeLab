import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Flame,
  CheckCircle2,
  Clock,
  Trophy,
  ArrowRight,
  PlayCircle,
  Loader2,
} from 'lucide-react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import StatCard from '../components/ui/StatCard';
import ProgressBar from '../components/ui/ProgressBar';
import Button from '../components/ui/Button';
import { useAuth } from '../context/AuthContext';
import { api } from '../lib/api';
import { mapActivityPoint, mapCourse, type BackendCourse, type BackendProgressOverview } from '../lib/adapters';
import type { Course } from '../types';

export default function DashboardPage() {
  const { user } = useAuth();
  const [progress, setProgress] = useState<BackendProgressOverview | null>(null);
  const [myCourses, setMyCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      api.get<BackendProgressOverview>('/progress'),
      api.get<BackendCourse[]>('/courses/my'),
    ])
      .then(([progressData, coursesData]) => {
        setProgress(progressData);
        setMyCourses(coursesData.map(mapCourse));
      })
      .catch(() => setError('Дашборд деректерін жүктеу мүмкін болмады'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <Loader2 className="animate-spin text-brand-500" size={32} />
      </div>
    );
  }

  if (error || !progress) {
    return <div className="flex h-[60vh] items-center justify-center text-rose-500">{error ?? 'Белгісіз қате'}</div>;
  }

  const activeCourse = myCourses.find((c) => c.completedLessons < c.totalLessons) ?? myCourses[0];
  const weeklyActivity = progress.weekly_activity.map(mapActivityPoint);

  const pieData = [
    { name: 'Аяқталды', value: progress.completed_tasks, color: '#15c3a0' },
    { name: 'Қалғаны', value: Math.max(progress.total_tasks - progress.completed_tasks, 0), color: '#e2e8f0' },
  ];

  const totalHoursLabel = (() => {
    const totalMinutes = weeklyActivity.reduce((sum, p) => sum + p.minutes, 0);
    const hours = Math.floor(totalMinutes / 60);
    const minutes = totalMinutes % 60;
    return `${hours}с ${minutes}мин`;
  })();

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            Қайырлы күн, {user?.firstName}! 👋
          </h1>
          <p className="mt-1 text-slate-500 dark:text-slate-400">
            Бүгін оқуды жалғастыруға дайынсыз ба? Соңғы сабағыңызда тоқтаған жерден бастаңыз.
          </p>
        </div>
        <div className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-orange-50 to-amber-50 dark:from-slate-800 dark:to-slate-800 border border-orange-100 dark:border-slate-700 px-4 py-2.5">
          <Flame className="text-orange-500" size={20} />
          <div>
            <p className="text-sm font-bold text-slate-800 dark:text-slate-100">{progress.streak_days} күн</p>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">үздіксіз оқу сериясы</p>
          </div>
        </div>
      </div>

      {/* Stats */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard
          icon={CheckCircle2}
          label="Орындалған тапсырмалар"
          value={`${progress.completed_tasks} / ${progress.total_tasks}`}
          colorClass="from-emerald-500 to-teal-600"
        />
        <StatCard icon={Clock} label="Апта ішінде оқыған уақыт" value={totalHoursLabel} colorClass="from-blue-500 to-indigo-600" />
        <StatCard icon={Trophy} label="Жинаған ұпайлар" value={progress.total_points} colorClass="from-amber-500 to-orange-600" />
        <StatCard icon={Flame} label="Белсенділік сериясы" value={`${progress.streak_days} күн`} colorClass="from-rose-500 to-pink-600" />
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Continue learning */}
        <div className="lg:col-span-2 space-y-6">
          {activeCourse && (
            <div className="rounded-2xl bg-gradient-to-br from-brand-600 to-accent-600 p-6 text-white relative overflow-hidden">
              <div className="absolute inset-0 bg-[radial-gradient(circle_at_80%_20%,rgba(255,255,255,0.15),transparent_50%)]" />
              <div className="relative flex flex-col sm:flex-row sm:items-center justify-between gap-5">
                <div>
                  <span className="inline-flex rounded-full bg-white/15 px-2.5 py-1 text-xs font-semibold">Жалғастыру</span>
                  <h3 className="mt-3 text-xl font-bold">{activeCourse.title}</h3>
                  <div className="mt-4 max-w-xs">
                    <div className="h-2 rounded-full bg-white/20 overflow-hidden">
                      <div
                        className="h-2 rounded-full bg-white"
                        style={{ width: `${activeCourse.totalLessons ? (activeCourse.completedLessons / activeCourse.totalLessons) * 100 : 0}%` }}
                      />
                    </div>
                    <p className="mt-1.5 text-xs text-brand-100">
                      {activeCourse.completedLessons}/{activeCourse.totalLessons} сабақ аяқталды
                    </p>
                  </div>
                </div>
                <Link to={`/app/courses/${activeCourse.id}`}>
                  <Button variant="secondary" icon={<PlayCircle size={18} />} className="!bg-white !text-brand-700 whitespace-nowrap">
                    Курсқа өту
                  </Button>
                </Link>
              </div>
            </div>
          )}

          {!activeCourse && (
            <div className="card-surface rounded-2xl p-6 text-center">
              <p className="text-slate-500 dark:text-slate-400">Сіз әлі ешбір курсқа тіркелмегенсіз.</p>
              <Link to="/app/courses" className="mt-2 inline-block text-brand-600 dark:text-brand-400 font-semibold hover:underline">
                Курстарды қарау
              </Link>
            </div>
          )}

          {/* Activity chart */}
          <div className="card-surface rounded-2xl p-6">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="font-bold text-slate-900 dark:text-white">Апталық белсенділік</h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">Соңғы 7 күндегі белсенділік (минут)</p>
              </div>
            </div>
            <ResponsiveContainer width="100%" height={220}>
              <AreaChart data={weeklyActivity} margin={{ left: -20, top: 10 }}>
                <defs>
                  <linearGradient id="activityGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#4e6ef5" stopOpacity={0.35} />
                    <stop offset="100%" stopColor="#4e6ef5" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-slate-100 dark:text-slate-800" />
                <XAxis dataKey="day" tick={{ fontSize: 12, fill: '#94a3b8' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 12, fill: '#94a3b8' }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{ borderRadius: 12, border: '1px solid #e2e8f0', fontSize: 13 }}
                  labelStyle={{ fontWeight: 600 }}
                />
                <Area type="monotone" dataKey="minutes" stroke="#4e6ef5" strokeWidth={2.5} fill="url(#activityGradient)" name="Минут" />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          {/* Courses in progress */}
          <div className="card-surface rounded-2xl p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold text-slate-900 dark:text-white">Ағымдағы курстар</h3>
              <Link to="/app/courses" className="text-sm font-semibold text-brand-600 dark:text-brand-400 flex items-center gap-1 hover:gap-1.5 transition-all">
                Барлығы <ArrowRight size={14} />
              </Link>
            </div>
            <div className="space-y-4">
              {myCourses.slice(0, 3).map((c) => (
                <Link
                  key={c.id}
                  to={`/app/courses/${c.id}`}
                  className="flex items-center gap-4 p-3 rounded-xl hover:bg-slate-50 dark:hover:bg-slate-800/60 transition-colors"
                >
                  <div className={`h-12 w-12 shrink-0 rounded-xl bg-gradient-to-br ${c.coverColor} flex items-center justify-center text-xl`}>
                    {c.icon}
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="font-semibold text-sm text-slate-800 dark:text-slate-100 truncate">{c.title}</p>
                    <div className="mt-1.5 flex items-center gap-3">
                      <div className="flex-1">
                        <ProgressBar value={c.totalLessons ? (c.completedLessons / c.totalLessons) * 100 : 0} heightClass="h-1.5" />
                      </div>
                      <span className="text-xs text-slate-400 shrink-0">
                        {c.completedLessons}/{c.totalLessons}
                      </span>
                    </div>
                  </div>
                </Link>
              ))}
              {myCourses.length === 0 && <p className="text-sm text-slate-400">Әзірге тіркелген курс жоқ</p>}
            </div>
          </div>
        </div>

        {/* Right column */}
        <div className="space-y-6">
          <div className="card-surface rounded-2xl p-6">
            <h3 className="font-bold text-slate-900 dark:text-white mb-4">Тапсырмалар статусы</h3>
            <ResponsiveContainer width="100%" height={180}>
              <PieChart>
                <Pie data={pieData} dataKey="value" innerRadius={50} outerRadius={75} paddingAngle={3}>
                  {pieData.map((entry, i) => (
                    <Cell key={i} fill={entry.color} stroke="none" />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ borderRadius: 12, fontSize: 13 }} />
              </PieChart>
            </ResponsiveContainer>
            <div className="space-y-2 mt-2">
              {pieData.map((p) => (
                <div key={p.name} className="flex items-center justify-between text-sm">
                  <div className="flex items-center gap-2">
                    <span className="h-2.5 w-2.5 rounded-full" style={{ background: p.color }} />
                    <span className="text-slate-600 dark:text-slate-300">{p.name}</span>
                  </div>
                  <span className="font-semibold text-slate-800 dark:text-slate-100">{p.value}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="card-surface rounded-2xl p-6">
            <h3 className="font-bold text-slate-900 dark:text-white mb-4">Курстар бойынша прогресс</h3>
            <div className="space-y-3">
              {progress.courses.map((c) => (
                <div key={c.course_id}>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="font-medium text-slate-700 dark:text-slate-300 truncate">{c.course_title}</span>
                    <span className="text-slate-400 shrink-0 ml-2">{c.progress_percent}%</span>
                  </div>
                  <ProgressBar value={c.progress_percent} heightClass="h-1.5" />
                </div>
              ))}
              {progress.courses.length === 0 && <p className="text-sm text-slate-400">Прогресс деректері жоқ</p>}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
