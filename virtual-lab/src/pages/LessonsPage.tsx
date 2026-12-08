import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import {
  CheckCircle2,
  Circle,
  Lock,
  ChevronDown,
  Clock,
  FlaskConical,
  ArrowLeft,
  Loader2,
  BookOpen,
} from 'lucide-react';
import { api } from '../lib/api';
import { mapCourse, mapLesson, mapTaskListItem, type BackendCourse, type BackendLesson, type BackendTaskListItem } from '../lib/adapters';
import type { Course, Lesson } from '../types';
import Badge from '../components/ui/Badge';
import ProgressBar from '../components/ui/ProgressBar';
import Markdown from '../components/ui/Markdown';

const difficultyTone = { Жеңіл: 'success', Орташа: 'warning', Қиын: 'danger' } as const;

type TaskListItemView = ReturnType<typeof mapTaskListItem>;

export default function LessonsPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [course, setCourse] = useState<Course | null>(null);
  const [lessons, setLessons] = useState<Lesson[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [expanded, setExpanded] = useState<string | null>(null);
  const [tasksByLesson, setTasksByLesson] = useState<Record<string, TaskListItemView[]>>({});
  const [loadingTasksFor, setLoadingTasksFor] = useState<string | null>(null);

  useEffect(() => {
    if (!id) {
      setLoading(false);
      return;
    }
    setLoading(true);
    Promise.all([
      api.get<BackendCourse>(`/courses/${id}`),
      api.get<BackendLesson[]>(`/lessons?course_id=${id}`),
    ])
      .then(([courseData, lessonsData]) => {
        setCourse(mapCourse(courseData));
        const mappedLessons = lessonsData.map(mapLesson);
        setLessons(mappedLessons);
        const firstToOpen = mappedLessons.find((l) => l.status === 'in_progress')?.id ?? mappedLessons[0]?.id ?? null;
        setExpanded(firstToOpen);
      })
      .catch(() => setError('Курс мәліметтерін жүктеу мүмкін болмады'))
      .finally(() => setLoading(false));
  }, [id]);

  const toggleLesson = async (lessonId: string) => {
    const next = expanded === lessonId ? null : lessonId;
    setExpanded(next);
    if (next && !tasksByLesson[next]) {
      setLoadingTasksFor(next);
      try {
        const data = await api.get<BackendTaskListItem[]>(`/tasks?lesson_id=${next}`);
        setTasksByLesson((prev) => ({ ...prev, [next]: data.map(mapTaskListItem) }));
      } catch {
        setError('Тапсырмаларды жүктеу мүмкін болмады');
      } finally {
        setLoadingTasksFor(null);
      }
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <Loader2 className="animate-spin text-brand-500" size={28} />
      </div>
    );
  }

  if (!id) {
    return (
      <div className="text-center py-20">
        <p className="text-slate-500 dark:text-slate-400">Сабақтарды көру үшін алдымен курсты таңдаңыз</p>
        <button
          onClick={() => navigate('/app/courses')}
          className="mt-4 text-brand-600 dark:text-brand-400 font-semibold hover:underline"
        >
          Курстар тізіміне өту
        </button>
      </div>
    );
  }

  if (error || !course) {
    return <div className="text-center py-16 text-rose-500">{error ?? 'Курс табылмады'}</div>;
  }

  const progress = course.totalLessons > 0 ? (course.completedLessons / course.totalLessons) * 100 : 0;

  return (
    <div className="space-y-6">
      <button
        onClick={() => navigate('/app/courses')}
        className="flex items-center gap-1.5 text-sm font-medium text-slate-500 dark:text-slate-400 hover:text-brand-600 dark:hover:text-brand-400"
      >
        <ArrowLeft size={15} /> Курстарға қайту
      </button>

      <div className={`rounded-2xl bg-gradient-to-br ${course.coverColor} p-6 lg:p-8 text-white relative overflow-hidden`}>
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_85%_15%,rgba(255,255,255,0.15),transparent_50%)]" />
        <div className="relative flex flex-col lg:flex-row lg:items-center justify-between gap-5">
          <div>
            <span className="text-4xl">{course.icon}</span>
            <h1 className="mt-3 text-2xl font-bold">{course.title}</h1>
            <p className="mt-1.5 text-white/80 max-w-xl">{course.description}</p>
            <p className="mt-3 text-sm text-white/70">Оқытушы: {course.teacher}</p>
          </div>
          <div className="w-full lg:w-56">
            <div className="flex items-center justify-between text-sm mb-1.5">
              <span>Прогресс</span>
              <span className="font-bold">{Math.round(progress)}%</span>
            </div>
            <div className="h-2.5 rounded-full bg-white/20 overflow-hidden">
              <div className="h-2.5 rounded-full bg-white transition-all duration-700" style={{ width: `${progress}%` }} />
            </div>
            <p className="mt-1.5 text-xs text-white/70">
              {course.completedLessons}/{course.totalLessons} сабақ аяқталды
            </p>
          </div>
        </div>
      </div>

      <div className="space-y-3">
        {lessons.map((lesson) => {
          const lessonTasks = tasksByLesson[lesson.id];
          const isOpen = expanded === lesson.id;
          const isLocked = lesson.status === 'locked';

          return (
            <div key={lesson.id} className="card-surface rounded-2xl overflow-hidden">
              <button
                onClick={() => !isLocked && toggleLesson(lesson.id)}
                disabled={isLocked}
                className={`w-full flex items-center gap-4 p-5 text-left transition-colors ${
                  isLocked ? 'opacity-50 cursor-not-allowed' : 'hover:bg-slate-50 dark:hover:bg-slate-800/60'
                }`}
              >
                <div
                  className={`h-10 w-10 shrink-0 rounded-xl flex items-center justify-center ${
                    lesson.status === 'completed'
                      ? 'bg-emerald-100 dark:bg-emerald-500/15 text-emerald-600 dark:text-emerald-400'
                      : lesson.status === 'in_progress'
                      ? 'bg-brand-100 dark:bg-brand-500/15 text-brand-600 dark:text-brand-400'
                      : 'bg-slate-100 dark:bg-slate-800 text-slate-400'
                  }`}
                >
                  {lesson.status === 'completed' ? (
                    <CheckCircle2 size={20} />
                  ) : lesson.status === 'locked' ? (
                    <Lock size={18} />
                  ) : (
                    <Circle size={20} />
                  )}
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <p className="font-semibold text-slate-800 dark:text-slate-100">
                      {lesson.order}-сабақ: {lesson.title}
                    </p>
                    {lesson.status === 'in_progress' && <Badge tone="brand">Жүруде</Badge>}
                    {lesson.status === 'completed' && <Badge tone="success">Аяқталды</Badge>}
                  </div>
                  <p className="text-sm text-slate-500 dark:text-slate-400 mt-0.5">{lesson.description}</p>
                  <div className="flex items-center gap-4 mt-2 text-xs text-slate-400">
                    <span className="flex items-center gap-1">
                      <Clock size={12} /> {lesson.durationMinutes} мин
                    </span>
                    <span>{lesson.completedTasks}/{lesson.tasksCount} тапсырма</span>
                  </div>
                  {lesson.tasksCount > 0 && (
                    <div className="mt-2 max-w-xs">
                      <ProgressBar value={(lesson.completedTasks / lesson.tasksCount) * 100} heightClass="h-1.5" />
                    </div>
                  )}
                </div>

                {!isLocked && (
                  <ChevronDown size={18} className={`text-slate-400 transition-transform shrink-0 ${isOpen ? 'rotate-180' : ''}`} />
                )}
              </button>

              {isOpen && !isLocked && (
                <div className="border-t border-slate-100 dark:border-slate-800 divide-y divide-slate-100 dark:divide-slate-800">
                  {lesson.theory?.trim() && (
                    <details className="group" data-testid="lesson-theory">
                      <summary className="flex cursor-pointer list-none items-center gap-2 p-4 pl-6 text-sm font-semibold text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800/60">
                        <BookOpen size={17} className="text-brand-500 shrink-0" />
                        Теория
                        <ChevronDown size={16} className="ml-auto text-slate-400 transition-transform group-open:rotate-180" />
                      </summary>
                      <Markdown className="px-6 pb-5">{lesson.theory ?? ""}</Markdown>
                    </details>
                  )}
                  {loadingTasksFor === lesson.id && (
                    <div className="flex justify-center py-6">
                      <Loader2 className="animate-spin text-brand-500" size={20} />
                    </div>
                  )}
                  {lessonTasks?.map((task) => (
                    <div
                      key={task.id}
                      onClick={() => navigate(`/app/lab/${task.id}`)}
                      className="flex items-center gap-4 p-4 pl-6 cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-800/60 transition-colors"
                    >
                      <FlaskConical size={17} className="text-brand-500 shrink-0" />
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-slate-700 dark:text-slate-200">{task.title}</p>
                        <div className="flex items-center gap-2 mt-1">
                          <Badge tone={difficultyTone[task.difficulty]}>{task.difficulty}</Badge>
                          <span className="text-xs text-slate-400">{task.points} ұпай</span>
                        </div>
                      </div>
                      {task.status === 'completed' && <CheckCircle2 size={18} className="text-emerald-500 shrink-0" />}
                      {task.status === 'in_progress' && <Badge tone="brand">Жүруде</Badge>}
                    </div>
                  ))}
                  {lessonTasks?.length === 0 && (
                    <p className="p-4 pl-6 text-sm text-slate-400">Бұл сабақта тапсырмалар әлі қосылмаған</p>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
