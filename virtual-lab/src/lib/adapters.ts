// Backend-тен келетін snake_case/enum деректерді Frontend-тің камелCase
// типтеріне (src/types/index.ts) түрлендіретін адаптерлер. Бұл "view model"
// қабаты компоненттерді backend-тің нақты пішінінен тәуелсіз етеді.
import type { Course, Lesson, ProgrammingLanguage, Task, TaskTest, User } from '../types';

// --- Backend-тен келетін шикі типтер (API жауаптарының пішіні) ---

export interface BackendUser {
  id: string;
  first_name: string;
  last_name: string;
  email: string;
  role: 'student' | 'teacher' | 'admin';
  avatar_url: string | null;
  bio: string | null;
  student_group: string | null;
  course_number: number | null;
  is_active: boolean;
  created_at: string;
}

export interface BackendCourse {
  id: string;
  title: string;
  description: string;
  category: string;
  icon: string;
  cover_color: string;
  level: 'beginner' | 'intermediate' | 'advanced';
  language: ProgrammingLanguage;
  duration_weeks: number;
  rating: number;
  teacher: BackendUser;
  total_lessons: number;
  students_count: number;
  created_at: string;
  completed_lessons: number;
  is_enrolled: boolean;
}

export interface BackendLesson {
  id: string;
  course_id: string;
  title: string;
  description: string;
  theory_content: string;
  order: number;
  duration_minutes: number;
  tasks_count: number;
  created_at: string;
  status: 'locked' | 'in_progress' | 'completed';
  completed_tasks: number;
}

export interface BackendTaskListItem {
  id: string;
  lesson_id: string;
  title: string;
  difficulty: 'easy' | 'medium' | 'hard';
  points: number;
  status: string;
}

export interface BackendTaskTest {
  id: string;
  input: string;
  expected_output: string | null;
  is_hidden: boolean;
}

export interface BackendTaskDetail {
  id: string;
  lesson_id: string;
  title: string;
  description: string;
  hint: string | null;
  difficulty: 'easy' | 'medium' | 'hard';
  points: number;
  starter_code: Partial<Record<ProgrammingLanguage, string>>;
  tests: BackendTaskTest[];
  status: string;
  created_at: string;
}

export interface BackendTestResult {
  test_id: string;
  passed: boolean;
  input: string;
  expected_output: string;
  actual_output: string;
}

export type SubmissionStatus =
  | 'pending'
  | 'accepted'
  | 'wrong_answer'
  | 'runtime_error'
  | 'time_limit_exceeded'
  | 'compilation_error';

export interface BackendSubmission {
  id: string;
  task_id: string;
  student_id: string;
  language: ProgrammingLanguage;
  code: string;
  status: SubmissionStatus;
  console_output: string | null;
  error_message: string | null;
  test_results: BackendTestResult[];
  score: number;
  is_final: boolean;
  execution_time_ms: number | null;
  submitted_at: string;
}

export interface BackendExecuteResponse {
  stdout: string;
  stderr: string;
  execution_time_ms: number;
  timed_out: boolean;
  compile_error: boolean;
  success: boolean;
}

export const SUBMISSION_STATUS_LABELS: Record<SubmissionStatus, string> = {
  pending: 'Күтілуде',
  accepted: 'Қабылданды',
  wrong_answer: 'Қате жауап',
  runtime_error: 'Орындау қатесі',
  time_limit_exceeded: 'Уақыт шегінен асты',
  compilation_error: 'Компиляция қатесі',
};

export interface BackendCourseProgress {
  course_id: string;
  course_title: string;
  total_lessons: number;
  completed_lessons: number;
  total_tasks: number;
  completed_tasks: number;
  progress_percent: number;
}

export interface BackendActivityPoint {
  date: string;
  minutes: number;
  tasks_solved: number;
}

export interface BackendStudentRosterItem {
  student_id: string;
  first_name: string;
  last_name: string;
  email: string;
  enrolled_at: string;
  total_tasks: number;
  completed_tasks: number;
  total_score: number;
  progress_percent: number;
  last_submission_at: string | null;
}

export interface StudentRosterRow {
  studentId: string;
  name: string;
  email: string;
  courseId: string;
  courseTitle: string;
  totalTasks: number;
  completedTasks: number;
  totalScore: number;
  progressPercent: number;
  lastSubmissionAt: string | null;
  status: 'excellent' | 'active' | 'at_risk';
}

export function mapRosterItem(r: BackendStudentRosterItem, courseId: string, courseTitle: string): StudentRosterRow {
  const status: StudentRosterRow['status'] =
    r.progress_percent >= 75 ? 'excellent' : r.progress_percent >= 25 ? 'active' : 'at_risk';
  return {
    studentId: r.student_id,
    name: `${r.first_name} ${r.last_name}`,
    email: r.email,
    courseId,
    courseTitle,
    totalTasks: r.total_tasks,
    completedTasks: r.completed_tasks,
    totalScore: r.total_score,
    progressPercent: r.progress_percent,
    lastSubmissionAt: r.last_submission_at,
    status,
  };
}

export interface BackendProgressOverview {
  total_points: number;
  completed_tasks: number;
  total_tasks: number;
  streak_days: number;
  courses: BackendCourseProgress[];
  weekly_activity: BackendActivityPoint[];
}

export type AIMode =
  | 'explain_code'
  | 'debug'
  | 'hint'
  | 'code_review'
  | 'algorithm_explanation'
  | 'complexity_analysis'
  | 'chat';

export interface BackendAIResponse {
  mode: AIMode;
  answer: string;
  suggestions: string[];
  code_snippet: string | null;
  is_partial_hint: boolean;
  is_mock: boolean;
  created_at: string;
  remaining_requests: number;
}

export interface BackendAIUsage {
  limit_per_hour: number;
  used_this_hour: number;
  remaining_this_hour: number;
}

export const AI_MODE_LABELS: Record<AIMode, string> = {
  explain_code: 'Кодты түсіндіру',
  debug: 'Қатені талдау',
  hint: 'Кеңес алу',
  code_review: 'Код шолу',
  algorithm_explanation: 'Алгоритм түсіндірмесі',
  complexity_analysis: 'Күрделілік талдауы',
  chat: 'Сұхбат',
};

// --- Адаптер функциялары ---

export function mapUser(u: BackendUser): User {
  return {
    id: u.id,
    firstName: u.first_name,
    lastName: u.last_name,
    email: u.email,
    role: u.role,
    avatarUrl: u.avatar_url ?? undefined,
    group: u.student_group ?? undefined,
    course: u.course_number ?? undefined,
    bio: u.bio ?? undefined,
    joinedAt: u.created_at,
  };
}

const levelLabel: Record<BackendCourse['level'], Course['level']> = {
  beginner: 'Бастаушы',
  intermediate: 'Орташа',
  advanced: 'Жоғары',
};

export function mapCourse(c: BackendCourse): Course & { isEnrolled: boolean } {
  return {
    id: c.id,
    title: c.title,
    description: c.description,
    coverColor: c.cover_color,
    icon: c.icon,
    category: c.category,
    totalLessons: c.total_lessons,
    completedLessons: c.completed_lessons,
    teacher: `${c.teacher.first_name} ${c.teacher.last_name}`,
    teacherId: c.teacher.id,
    level: levelLabel[c.level],
    durationWeeks: c.duration_weeks,
    studentsCount: c.students_count,
    rating: c.rating,
    language: c.language,
    isEnrolled: c.is_enrolled,
  };
}

export function mapLesson(l: BackendLesson): Lesson {
  return {
    id: l.id,
    courseId: l.course_id,
    title: l.title,
    description: l.description,
    theory: l.theory_content ?? '',
    order: l.order,
    durationMinutes: l.duration_minutes,
    status: l.status,
    tasksCount: l.tasks_count,
    completedTasks: l.completed_tasks,
  };
}

const difficultyLabel: Record<'easy' | 'medium' | 'hard', Task['difficulty']> = {
  easy: 'Жеңіл',
  medium: 'Орташа',
  hard: 'Қиын',
};

export function mapTaskListItem(t: BackendTaskListItem) {
  return {
    id: t.id,
    lessonId: t.lesson_id,
    title: t.title,
    difficulty: difficultyLabel[t.difficulty],
    points: t.points,
    status: t.status as 'not_started' | 'in_progress' | 'completed',
  };
}

export function mapTaskTest(t: BackendTaskTest): TaskTest {
  return {
    id: t.id,
    input: t.input,
    expectedOutput: t.expected_output ?? '',
  };
}

const ALL_LANGUAGES: ProgrammingLanguage[] = ['python', 'javascript', 'cpp', 'java', 'csharp'];

export function mapTaskDetail(t: BackendTaskDetail): Task {
  const starterCode = {} as Record<ProgrammingLanguage, string>;
  for (const lang of ALL_LANGUAGES) {
    starterCode[lang] = t.starter_code[lang] ?? '';
  }
  return {
    id: t.id,
    lessonId: t.lesson_id,
    title: t.title,
    description: t.description,
    difficulty: difficultyLabel[t.difficulty],
    points: t.points,
    starterCode,
    tests: t.tests.map(mapTaskTest),
    status: t.status as Task['status'],
    hint: t.hint ?? undefined,
  };
}

export function mapTestResultsToTaskTests(results: BackendTestResult[]): TaskTest[] {
  return results.map((r) => ({
    id: r.test_id,
    input: r.input,
    expectedOutput: r.expected_output,
    passed: r.passed,
    actualOutput: r.actual_output,
  }));
}

const KAZAKH_WEEKDAYS_SHORT = ['Жс', 'Дс', 'Сс', 'Ср', 'Бс', 'Жм', 'Сб']; // getDay(): 0=Жексенбі

export function mapActivityPoint(p: BackendActivityPoint) {
  const weekday = KAZAKH_WEEKDAYS_SHORT[new Date(p.date).getDay()];
  return { day: weekday, minutes: p.minutes, tasksSolved: p.tasks_solved };
}
