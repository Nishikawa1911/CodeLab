import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Code2, Mail, Lock, Eye, EyeOff, AlertCircle, Loader2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { ApiError } from '../lib/api';
import Button from '../components/ui/Button';

export default function LoginPage() {
  const [showPassword, setShowPassword] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const user = await login(email, password);
      navigate(user.role === 'teacher' || user.role === 'admin' ? '/app/teacher' : '/app/dashboard');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Сервермен байланыс орнату мүмкін болмады');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-slate-950">
      {/* Left visual panel */}
      <div className="hidden lg:flex lg:w-1/2 relative bg-gradient-to-br from-brand-600 to-accent-600 items-center justify-center overflow-hidden">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_70%_30%,rgba(255,255,255,0.15),transparent_50%)]" />
        <div className="relative text-white px-16 max-w-lg animate-slide-up">
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-white/15 backdrop-blur mb-8">
            <Code2 size={28} />
          </div>
          <h2 className="text-3xl font-bold leading-snug">
            Қош келдіңіз! Программалауды тәжірибе арқылы меңгеріңіз
          </h2>
          <p className="mt-4 text-brand-100 leading-relaxed">
            Виртуалды зертханада код жазып, AI көмекшісінің қолдауымен дағдыларыңызды дамытыңыз.
          </p>
          <div className="mt-10 flex items-center gap-4">
            <div className="flex -space-x-3">
              {['А', 'Б', 'Д', 'Е'].map((l, i) => (
                <div key={i} className="h-10 w-10 rounded-full bg-white/20 backdrop-blur border-2 border-white/30 flex items-center justify-center text-sm font-bold">
                  {l}
                </div>
              ))}
            </div>
            <p className="text-sm text-brand-100">1200+ студент қосылды</p>
          </div>
        </div>
      </div>

      {/* Right form panel */}
      <div className="flex w-full lg:w-1/2 items-center justify-center p-6 sm:p-10">
        <div className="w-full max-w-sm animate-fade-in">
          <Link to="/" className="flex items-center gap-2.5 mb-10">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand-500 to-accent-500 text-white">
              <Code2 size={20} strokeWidth={2.5} />
            </div>
            <span className="text-lg font-bold text-slate-900 dark:text-white">CodeLab</span>
          </Link>

          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Жүйеге кіру</h1>
          <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400">
            Оқуды жалғастыру үшін аккаунтыңызға кіріңіз
          </p>

          {error && (
            <div className="mt-6 flex items-center gap-2 rounded-xl bg-rose-50 dark:bg-rose-500/10 border border-rose-100 dark:border-rose-500/20 px-3.5 py-2.5 text-sm text-rose-600 dark:text-rose-400">
              <AlertCircle size={16} className="shrink-0" /> {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <div>
              <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Email</label>
              <div className="mt-1.5 flex items-center gap-2.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-3.5 py-2.5 focus-within:ring-2 focus-within:ring-brand-500/40 focus-within:border-brand-500">
                <Mail size={17} className="text-slate-400" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="sizdin.email@edu.kz"
                  className="w-full bg-transparent text-sm outline-none placeholder:text-slate-400 text-slate-700 dark:text-slate-200"
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between">
                <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Құпия сөз</label>
                <a href="#" className="text-xs font-medium text-brand-600 dark:text-brand-400 hover:underline">
                  Ұмытып қалдыңыз ба?
                </a>
              </div>
              <div className="mt-1.5 flex items-center gap-2.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-3.5 py-2.5 focus-within:ring-2 focus-within:ring-brand-500/40 focus-within:border-brand-500">
                <Lock size={17} className="text-slate-400" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full bg-transparent text-sm outline-none placeholder:text-slate-400 text-slate-700 dark:text-slate-200"
                />
                <button type="button" onClick={() => setShowPassword((v) => !v)} className="text-slate-400">
                  {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            <Button type="submit" fullWidth size="lg" disabled={loading} icon={loading ? <Loader2 size={16} className="animate-spin" /> : undefined}>
              {loading ? 'Кіруде...' : 'Кіру'}
            </Button>
          </form>

          <p className="mt-6 text-center text-sm text-slate-500 dark:text-slate-400">
            Аккаунтыңыз жоқ па?{' '}
            <Link to="/register" className="font-semibold text-brand-600 dark:text-brand-400 hover:underline">
              Тіркелу
            </Link>
          </p>

          <p className="mt-4 text-center text-xs text-slate-400">
            Демо: teacher@edu.kz / student@edu.kz, құпия сөз — password123 (seed_data.py іске қосылған болса)
          </p>
        </div>
      </div>
    </div>
  );
}
