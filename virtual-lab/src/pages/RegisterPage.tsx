import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Code2, Mail, Lock, User, CheckCircle2, GraduationCap, Users, AlertCircle, Loader2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { ApiError } from '../lib/api';
import type { UserRole } from '../types';
import Button from '../components/ui/Button';

const steps = ['Жеке деректер', 'Құпиясөз орнату', 'Дайын!'];

export default function RegisterPage() {
  const [step, setStep] = useState(0);
  const [form, setForm] = useState({ firstName: '', lastName: '', email: '', password: '', confirm: '' });
  const [role, setRole] = useState<Exclude<UserRole, 'admin'>>('student');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleNext = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (step === 0) {
      setStep(1);
      return;
    }

    if (step === 1) {
      if (form.password !== form.confirm) {
        setError('Құпия сөздер сәйкес келмейді');
        return;
      }
      setLoading(true);
      try {
        await register({
          firstName: form.firstName,
          lastName: form.lastName,
          email: form.email,
          password: form.password,
          role,
        });
        setStep(2);
      } catch (err) {
        setError(err instanceof ApiError ? err.message : 'Сервермен байланыс орнату мүмкін болмады');
      } finally {
        setLoading(false);
      }
    }
  };

  const handleFinish = () => {
    navigate(role === 'teacher' ? '/app/teacher' : '/app/dashboard');
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950 p-6">
      <div className="w-full max-w-md animate-fade-in">
        <Link to="/" className="flex items-center justify-center gap-2.5 mb-8">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand-500 to-accent-500 text-white">
            <Code2 size={20} strokeWidth={2.5} />
          </div>
          <span className="text-lg font-bold text-slate-900 dark:text-white">CodeLab</span>
        </Link>

        <div className="card-surface rounded-3xl p-8 shadow-xl shadow-slate-200/50 dark:shadow-none">
          {/* Stepper */}
          <div className="flex items-center justify-between mb-8">
            {steps.map((label, i) => (
              <div key={label} className="flex-1 flex items-center">
                <div className="flex flex-col items-center gap-1.5 flex-1">
                  <div
                    className={`h-8 w-8 rounded-full flex items-center justify-center text-xs font-bold transition-colors ${
                      i < step
                        ? 'bg-emerald-500 text-white'
                        : i === step
                        ? 'bg-gradient-to-br from-brand-500 to-brand-600 text-white'
                        : 'bg-slate-100 dark:bg-slate-800 text-slate-400'
                    }`}
                  >
                    {i < step ? <CheckCircle2 size={16} /> : i + 1}
                  </div>
                  <span className="text-[10px] text-center text-slate-500 dark:text-slate-400 hidden sm:block">{label}</span>
                </div>
                {i < steps.length - 1 && (
                  <div className={`h-0.5 flex-1 -mt-5 ${i < step ? 'bg-emerald-500' : 'bg-slate-200 dark:bg-slate-700'}`} />
                )}
              </div>
            ))}
          </div>

          {error && (
            <div className="mb-4 flex items-center gap-2 rounded-xl bg-rose-50 dark:bg-rose-500/10 border border-rose-100 dark:border-rose-500/20 px-3.5 py-2.5 text-sm text-rose-600 dark:text-rose-400">
              <AlertCircle size={16} className="shrink-0" /> {error}
            </div>
          )}

          {step === 0 && (
            <form onSubmit={handleNext} className="space-y-4">
              <h2 className="text-xl font-bold text-slate-900 dark:text-white">Тіркелу</h2>

              <div className="grid grid-cols-2 gap-2 rounded-xl bg-slate-100 dark:bg-slate-800 p-1">
                <button
                  type="button"
                  onClick={() => setRole('student')}
                  className={`flex items-center justify-center gap-1.5 rounded-lg py-2 text-sm font-semibold transition-all ${
                    role === 'student' ? 'bg-white dark:bg-slate-700 shadow text-brand-600 dark:text-brand-300' : 'text-slate-500 dark:text-slate-400'
                  }`}
                >
                  <GraduationCap size={15} /> Студент
                </button>
                <button
                  type="button"
                  onClick={() => setRole('teacher')}
                  className={`flex items-center justify-center gap-1.5 rounded-lg py-2 text-sm font-semibold transition-all ${
                    role === 'teacher' ? 'bg-white dark:bg-slate-700 shadow text-brand-600 dark:text-brand-300' : 'text-slate-500 dark:text-slate-400'
                  }`}
                >
                  <Users size={15} /> Оқытушы
                </button>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Аты</label>
                  <div className="mt-1.5 flex items-center gap-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-2.5 focus-within:ring-2 focus-within:ring-brand-500/40">
                    <User size={16} className="text-slate-400" />
                    <input
                      required
                      value={form.firstName}
                      onChange={(e) => setForm({ ...form, firstName: e.target.value })}
                      placeholder="Аружан"
                      className="w-full bg-transparent text-sm outline-none text-slate-700 dark:text-slate-200"
                    />
                  </div>
                </div>
                <div>
                  <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Тегі</label>
                  <div className="mt-1.5 flex items-center gap-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-2.5 focus-within:ring-2 focus-within:ring-brand-500/40">
                    <input
                      required
                      value={form.lastName}
                      onChange={(e) => setForm({ ...form, lastName: e.target.value })}
                      placeholder="Серікова"
                      className="w-full bg-transparent text-sm outline-none text-slate-700 dark:text-slate-200"
                    />
                  </div>
                </div>
              </div>
              <div>
                <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Email</label>
                <div className="mt-1.5 flex items-center gap-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-2.5 focus-within:ring-2 focus-within:ring-brand-500/40">
                  <Mail size={16} className="text-slate-400" />
                  <input
                    type="email"
                    required
                    value={form.email}
                    onChange={(e) => setForm({ ...form, email: e.target.value })}
                    placeholder="sizdin.email@edu.kz"
                    className="w-full bg-transparent text-sm outline-none text-slate-700 dark:text-slate-200"
                  />
                </div>
              </div>
              <Button type="submit" fullWidth size="lg">
                Жалғастыру
              </Button>
            </form>
          )}

          {step === 1 && (
            <form onSubmit={handleNext} className="space-y-4">
              <h2 className="text-xl font-bold text-slate-900 dark:text-white">Құпия сөз орнату</h2>
              <div>
                <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Құпия сөз</label>
                <div className="mt-1.5 flex items-center gap-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-2.5 focus-within:ring-2 focus-within:ring-brand-500/40">
                  <Lock size={16} className="text-slate-400" />
                  <input
                    type="password"
                    required
                    minLength={6}
                    value={form.password}
                    onChange={(e) => setForm({ ...form, password: e.target.value })}
                    placeholder="••••••••"
                    className="w-full bg-transparent text-sm outline-none text-slate-700 dark:text-slate-200"
                  />
                </div>
              </div>
              <div>
                <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Құпия сөзді растау</label>
                <div className="mt-1.5 flex items-center gap-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-2.5 focus-within:ring-2 focus-within:ring-brand-500/40">
                  <Lock size={16} className="text-slate-400" />
                  <input
                    type="password"
                    required
                    value={form.confirm}
                    onChange={(e) => setForm({ ...form, confirm: e.target.value })}
                    placeholder="••••••••"
                    className="w-full bg-transparent text-sm outline-none text-slate-700 dark:text-slate-200"
                  />
                </div>
              </div>
              <div className="flex gap-3">
                <Button type="button" variant="secondary" onClick={() => setStep(0)} disabled={loading}>
                  Артқа
                </Button>
                <Button type="submit" fullWidth size="lg" disabled={loading} icon={loading ? <Loader2 size={16} className="animate-spin" /> : undefined}>
                  {loading ? 'Тіркелуде...' : 'Тіркелу'}
                </Button>
              </div>
            </form>
          )}

          {step === 2 && (
            <div className="text-center py-4">
              <div className="mx-auto h-16 w-16 rounded-full bg-gradient-to-br from-emerald-500 to-accent-500 flex items-center justify-center text-white shadow-lg shadow-emerald-500/30 animate-slide-up">
                <CheckCircle2 size={32} />
              </div>
              <h2 className="mt-5 text-xl font-bold text-slate-900 dark:text-white">Тіркелу сәтті аяқталды!</h2>
              <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
                Қош келдіңіз, {form.firstName || 'студент'}! Енді оқуды бастауға дайынсыз.
              </p>
              <Button fullWidth size="lg" className="mt-6" onClick={handleFinish}>
                Дашбордқа өту
              </Button>
            </div>
          )}

          {step < 2 && (
            <p className="mt-6 text-center text-sm text-slate-500 dark:text-slate-400">
              Аккаунтыңыз бар ма?{' '}
              <Link to="/login" className="font-semibold text-brand-600 dark:text-brand-400 hover:underline">
                Кіру
              </Link>
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
