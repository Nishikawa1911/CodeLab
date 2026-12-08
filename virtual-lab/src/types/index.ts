// Жобаның негізгі TypeScript типтері
// Бұл файл болашақта backend (FastAPI) моделдеріне сәйкес келетіндей жасалған

export type UserRole = 'student' | 'teacher' | 'admin';

export interface User {
  id: string;
  firstName: string;
  lastName: string;
  email: string;
  role: UserRole;
  avatarUrl?: string;
  group?: string;
  course?: number;
  bio?: string;
  joinedAt: string;
}

export type ProgrammingLanguage = 'python' | 'javascript' | 'cpp' | 'java' | 'csharp';

export interface Course {
  id: string;
  title: string;
  description: string;
  coverColor: string;
  icon: string;
  category: string;
  totalLessons: number;
  completedLessons: number;
  teacher: string;
  teacherId: string;
  level: 'Бастаушы' | 'Орташа' | 'Жоғары';
  durationWeeks: number;
  studentsCount: number;
  rating: number;
  language: ProgrammingLanguage;
}

export interface Lesson {
  id: string;
  courseId: string;
  title: string;
  description: string;
  theory?: string;
  order: number;
  durationMinutes: number;
  status: 'completed' | 'in_progress' | 'locked';
  tasksCount: number;
  completedTasks: number;
}

export type TaskDifficulty = 'Жеңіл' | 'Орташа' | 'Қиын';

export interface TaskTest {
  id: string;
  input: string;
  expectedOutput: string;
  passed?: boolean;
  actualOutput?: string;
}

export interface Task {
  id: string;
  lessonId: string;
  title: string;
  description: string;
  difficulty: TaskDifficulty;
  points: number;
  starterCode: Record<ProgrammingLanguage, string>;
  tests: TaskTest[];
  status: 'not_started' | 'in_progress' | 'submitted' | 'completed';
  hint?: string;
}

export interface ConsoleLine {
  id: string;
  type: 'input' | 'output' | 'error' | 'info' | 'success';
  text: string;
  timestamp: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  text: string;
  timestamp: string;
  codeSnippet?: string;
  /** Қай AI функциясы арқылы алынғаны (чипте/бейджде көрсету үшін) */
  modeLabel?: string;
  /** Hint режимінде толық шешім емес, бағыттаушы кеңес екенін белгілейді */
  isPartialHint?: boolean;
  /** AI провайдері қолжетімсіз болып, демо-жауап қайтарылғанда белгіленеді */
  isMock?: boolean;
  /** Жауап сәтсіз аяқталғанда (қате) — чатта қызыл түспен көрсету үшін */
  isError?: boolean;
}

export interface ActivityPoint {
  day: string;
  minutes: number;
  tasksSolved: number;
}

export interface Notification {
  id: string;
  title: string;
  description: string;
  time: string;
  read: boolean;
  type: 'success' | 'info' | 'warning';
}

export interface StudentOverview {
  id: string;
  name: string;
  group: string;
  avgScore: number;
  completedTasks: number;
  totalTasks: number;
  lastActive: string;
  status: 'active' | 'at_risk' | 'excellent';
}
