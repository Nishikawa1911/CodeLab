import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Search, Star, Users, Clock, SlidersHorizontal, Loader2, CheckCircle2 } from 'lucide-react';
import Badge from '../components/ui/Badge';
import ProgressBar from '../components/ui/ProgressBar';
import Button from '../components/ui/Button';
import { api } from '../lib/api';
import { mapCourse, type BackendCourse } from '../lib/adapters';
import type { Course } from '../types';
import { useAuth } from '../context/AuthContext';

const ALL = 'Барлығы';
// Курстар бөліміндегі сүзгілер: алдымен негізгі пәндер, содан кейін
// дерекқордағы басқа санаттар (оқытушы жаңа санат қосса, ол автоматты түрде шығады).
const PREFERRED_CATEGORIES = ['Backend', 'Frontend', 'C++', 'C#', 'Java', 'Алгоритмдер', 'ООП'];
const levelTone = { Бастаушы: 'success', Орташа: 'warning', Жоғары: 'danger' } as const;

type CourseWithEnrollment = Course & { isEnrolled: boolean };

export default function CoursesPage() {
  const { user } = useAuth();
  const [category, setCategory] = useState(ALL);
  const [query, setQuery] = useState('');
  const [courses, setCourses] = useState<CourseWithEnrollment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [enrollingId, setEnrollingId] = useState<string | null>(null);

  const loadCourses = () => {
    setLoading(true);
    api
      .get<BackendCourse[]>('/courses')
      .then((data) => setCourses(data.map(mapCourse)))
      .catch(() => setError('Курстарды жүктеу мүмкін болмады'))
      .finally(() => setLoading(false));
  };

  useEffect(loadCourses, []);

  const handleEnroll = async (courseId: string) => {
    setEnrollingId(courseId);
    try {
      await api.post(`/courses/${courseId}/enroll`);
      loadCourses();
    } catch {
      setError('Курсқа тіркелу сәтсіз аяқталды');
    } finally {
      setEnrollingId(null);
    }
  };

  const present = new Set(courses.map((c) => c.category));
  const categories = [
    ALL,
    ...PREFERRED_CATEGORIES.filter((c) => present.has(c)),
    ...[...present].filter((c) => !PREFERRED_CATEGORIES.includes(c)).sort((a, b) => a.localeCompare(b)),
  ];

  const filtered = courses.filter((c) => {
    const matchesCategory = category === ALL || c.category === category;
    const matchesQuery = c.title.toLowerCase().includes(query.toLowerCase());
    return matchesCategory && matchesQuery;
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Курстар</h1>
        <p className="mt-1 text-slate-500 dark:text-slate-400">Өзіңізге қажетті бағдарламалау курсын таңдаңыз</p>
      </div>

      <div className="flex flex-col sm:flex-row gap-3">
        <div className="flex items-center gap-2 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 px-3.5 py-2.5 flex-1">
          <Search size={17} className="text-slate-400" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Курс іздеу..."
            className="w-full bg-transparent text-sm outline-none placeholder:text-slate-400 text-slate-700 dark:text-slate-200"
          />
        </div>
        <button className="flex items-center gap-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-4 py-2.5 text-sm font-medium text-slate-600 dark:text-slate-300">
          <SlidersHorizontal size={16} /> Сүзгі
        </button>
      </div>

      <div className="flex flex-wrap gap-2">
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setCategory(cat)}
            className={`rounded-full px-4 py-2 text-sm font-semibold transition-colors ${
              category === cat
                ? 'bg-brand-600 text-white shadow-md shadow-brand-500/25'
                : 'bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {error && <div className="rounded-xl bg-rose-50 dark:bg-rose-500/10 text-rose-600 dark:text-rose-400 text-sm px-4 py-3">{error}</div>}

      {loading ? (
        <div className="flex justify-center py-20">
          <Loader2 className="animate-spin text-brand-500" size={28} />
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {filtered.map((c) => {
            const progress = c.totalLessons > 0 ? (c.completedLessons / c.totalLessons) * 100 : 0;
            const isStudent = user?.role === 'student';
            return (
              <div
                key={c.id}
                className="group card-surface rounded-2xl overflow-hidden hover:-translate-y-1 hover:shadow-xl hover:shadow-slate-200/60 dark:hover:shadow-none transition-all duration-300"
              >
                <Link to={`/app/courses/${c.id}`}>
                  <div className={`h-28 bg-gradient-to-br ${c.coverColor} flex items-center justify-center text-5xl relative`}>
                    {c.icon}
                    <div className="absolute top-3 right-3">
                      <Badge tone={levelTone[c.level]}>{c.level}</Badge>
                    </div>
                  </div>
                </Link>
                <div className="p-5">
                  <p className="text-xs font-semibold text-brand-600 dark:text-brand-400">{c.category}</p>
                  <Link to={`/app/courses/${c.id}`}>
                    <h3 className="mt-1 font-bold text-slate-900 dark:text-white group-hover:text-brand-600 dark:group-hover:text-brand-400 transition-colors">
                      {c.title}
                    </h3>
                  </Link>
                  <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400 line-clamp-2">{c.description}</p>

                  <div className="mt-4 flex items-center gap-4 text-xs text-slate-500 dark:text-slate-400">
                    <span className="flex items-center gap-1">
                      <Clock size={13} /> {c.durationWeeks} апта
                    </span>
                    <span className="flex items-center gap-1">
                      <Users size={13} /> {c.studentsCount}
                    </span>
                    <span className="flex items-center gap-1">
                      <Star size={13} className="text-amber-400 fill-amber-400" /> {c.rating}
                    </span>
                  </div>

                  {c.isEnrolled && progress > 0 && (
                    <div className="mt-4">
                      <ProgressBar value={progress} heightClass="h-1.5" />
                      <p className="mt-1.5 text-xs text-slate-400">
                        {c.completedLessons}/{c.totalLessons} сабақ аяқталды
                      </p>
                    </div>
                  )}

                  {isStudent && (
                    <div className="mt-4">
                      {c.isEnrolled ? (
                        <Badge tone="success">
                          <CheckCircle2 size={12} /> Тіркелгенсіз
                        </Badge>
                      ) : (
                        <Button
                          size="sm"
                          fullWidth
                          disabled={enrollingId === c.id}
                          icon={enrollingId === c.id ? <Loader2 size={14} className="animate-spin" /> : undefined}
                          onClick={() => handleEnroll(c.id)}
                        >
                          Курсқа тіркелу
                        </Button>
                      )}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {!loading && filtered.length === 0 && (
        <div className="text-center py-16 text-slate-400">Сіздің сұранысыңыз бойынша курс табылмады</div>
      )}
    </div>
  );
}
