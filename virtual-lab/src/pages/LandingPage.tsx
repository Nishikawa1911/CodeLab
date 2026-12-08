import { Link } from 'react-router-dom';
import {
  Code2,
  FlaskConical,
  Bot,
  BarChart3,
  Shield,
  Sparkles,
  Play,
  ArrowRight,
  CheckCircle2,
  Moon,
  Sun,
} from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import Button from '../components/ui/Button';

const features = [
  {
    icon: FlaskConical,
    title: 'Виртуалды зертхана',
    desc: 'Браузерде тікелей код жазып, оны бірден іске қосып, нәтижесін көруге болады.',
    color: 'from-blue-500 to-indigo-600',
  },
  {
    icon: Bot,
    title: 'AI Көмекші',
    desc: 'Жасанды интеллект кодыңыздағы қателерді талдап, түсінікті түрде түсіндіреді.',
    color: 'from-emerald-500 to-teal-600',
  },
  {
    icon: BarChart3,
    title: 'Прогресс аналитикасы',
    desc: 'Оқу барысын графиктер мен статистика арқылы бақылап, дамуыңызды көріңіз.',
    color: 'from-amber-500 to-orange-600',
  },
  {
    icon: Shield,
    title: 'Автоматты тестілеу',
    desc: 'Тапсырмалар жасырын тесттермен тексеріліп, бірден нәтиже беріледі.',
    color: 'from-purple-500 to-fuchsia-600',
  },
];

const languages = ['Python', 'JavaScript', 'C++', 'Java', 'C#'];

export default function LandingPage() {
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 overflow-x-hidden">
      {/* NAV */}
      <nav className="sticky top-0 z-30 border-b border-slate-200/70 dark:border-slate-800/70 bg-white/70 dark:bg-slate-950/70 backdrop-blur-xl">
        <div className="mx-auto max-w-7xl px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand-500 to-accent-500 text-white shadow-lg shadow-brand-500/30">
              <Code2 size={20} strokeWidth={2.5} />
            </div>
            <span className="text-lg font-bold">CodeLab</span>
          </div>

          <div className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-600 dark:text-slate-300">
            <a href="#features" className="hover:text-brand-600 dark:hover:text-brand-400 transition-colors">Мүмкіндіктер</a>
            <a href="#how" className="hover:text-brand-600 dark:hover:text-brand-400 transition-colors">Қалай жұмыс істейді</a>
            <a href="#languages" className="hover:text-brand-600 dark:hover:text-brand-400 transition-colors">Тілдер</a>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={toggleTheme}
              className="rounded-xl p-2.5 text-slate-500 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            >
              {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
            </button>
            <Link to="/login">
              <Button variant="ghost" size="sm">Кіру</Button>
            </Link>
            <Link to="/register">
              <Button size="sm">Тіркелу</Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* HERO */}
      <section className="relative mx-auto max-w-7xl px-6 pt-16 pb-24 lg:pt-24 lg:pb-32">
        <div className="absolute -top-20 right-0 h-96 w-96 rounded-full bg-brand-400/20 blur-3xl" />
        <div className="absolute top-40 -left-20 h-72 w-72 rounded-full bg-accent-400/20 blur-3xl" />

        <div className="relative grid lg:grid-cols-2 gap-16 items-center">
          <div className="animate-slide-up">
            <div className="inline-flex items-center gap-2 rounded-full bg-brand-50 dark:bg-brand-500/10 px-4 py-1.5 text-sm font-semibold text-brand-700 dark:text-brand-300">
              <Sparkles size={15} /> Жасанды интеллект негізіндегі оқыту
            </div>
            <h1 className="mt-6 text-4xl lg:text-5xl font-extrabold leading-tight tracking-tight">
              Программалауды <span className="bg-gradient-to-r from-brand-500 to-accent-500 bg-clip-text text-transparent">тәжірибе арқылы</span> үйреніңіз
            </h1>
            <p className="mt-5 text-lg text-slate-600 dark:text-slate-400 leading-relaxed">
              Браузерде тікелей код жазыңыз, оны іске қосыңыз, нәтижесін көріңіз және AI көмекшісінің
              көмегімен қателерді түсініп үйреніңіз — барлығы бір интеллектуалды платформада.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-4">
              <Link to="/register">
                <Button size="lg" icon={<ArrowRight size={18} />}>Оқуды бастау</Button>
              </Link>
              <Link to="/login">
                <Button variant="secondary" size="lg" icon={<Play size={16} />}>Демо көру</Button>
              </Link>
            </div>

            <div className="mt-10 flex items-center gap-6">
              {[
                ['6+', 'бағдарламалау тілі'],
                ['50+', 'практикалық сабақ'],
                ['1200+', 'белсенді студент'],
              ].map(([num, label]) => (
                <div key={label}>
                  <p className="text-2xl font-bold text-slate-900 dark:text-white">{num}</p>
                  <p className="text-xs text-slate-500 dark:text-slate-400">{label}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Mock code editor preview */}
          <div className="relative animate-fade-in">
            <div className="rounded-2xl overflow-hidden shadow-2xl shadow-slate-900/20 border border-slate-800 bg-[#1e1e2e]">
              <div className="flex items-center gap-2 px-4 py-3 bg-[#181825] border-b border-slate-800">
                <div className="flex gap-1.5">
                  <span className="h-3 w-3 rounded-full bg-rose-500" />
                  <span className="h-3 w-3 rounded-full bg-amber-500" />
                  <span className="h-3 w-3 rounded-full bg-emerald-500" />
                </div>
                <span className="ml-2 text-xs text-slate-400 font-mono">lesson_04_functions.py</span>
              </div>
              <pre className="p-5 text-[13px] leading-relaxed font-mono overflow-x-auto">
                <code>
                  <span className="text-purple-400">def</span> <span className="text-blue-400">solve</span>
                  <span className="text-slate-300">(a, b):{'\n'}</span>
                  <span className="text-slate-500">    # Екі санның қосындысын табу{'\n'}</span>
                  <span className="text-purple-400">    return</span>
                  <span className="text-slate-300"> a + b{'\n\n'}</span>
                  <span className="text-blue-400">print</span>
                  <span className="text-slate-300">(solve(</span>
                  <span className="text-amber-300">2</span>
                  <span className="text-slate-300">, </span>
                  <span className="text-amber-300">3</span>
                  <span className="text-slate-300">))</span>
                </code>
              </pre>
              <div className="border-t border-slate-800 bg-[#11111b] p-4">
                <div className="flex items-center gap-2 text-xs text-emerald-400 font-mono mb-1.5">
                  <CheckCircle2 size={14} /> Орындалды: 0.04s
                </div>
                <p className="text-sm font-mono text-slate-300">{'>>> 5'}</p>
              </div>
            </div>
            <div className="absolute -bottom-6 -left-6 rounded-2xl card-surface shadow-xl p-4 w-52 animate-slide-up">
              <div className="flex items-center gap-2">
                <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center text-white">
                  <CheckCircle2 size={16} />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-800 dark:text-slate-100">3/3 тест өтті</p>
                  <p className="text-[11px] text-slate-400">+10 ұпай алдыңыз</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* FEATURES */}
      <section id="features" className="mx-auto max-w-7xl px-6 py-20 border-t border-slate-200 dark:border-slate-800">
        <div className="text-center max-w-2xl mx-auto">
          <h2 className="text-3xl font-bold">Платформаның мүмкіндіктері</h2>
          <p className="mt-3 text-slate-500 dark:text-slate-400">
            Студенттерге қолайлы, оқытушыларға тиімді — толыққанды оқу экожүйесі
          </p>
        </div>

        <div className="mt-14 grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((f) => (
            <div
              key={f.title}
              className="card-surface rounded-2xl p-6 hover:-translate-y-1 hover:shadow-xl hover:shadow-slate-200/50 dark:hover:shadow-none transition-all duration-300"
            >
              <div className={`h-12 w-12 rounded-xl bg-gradient-to-br ${f.color} flex items-center justify-center text-white shadow-md`}>
                <f.icon size={22} />
              </div>
              <h3 className="mt-4 font-bold text-slate-900 dark:text-white">{f.title}</h3>
              <p className="mt-2 text-sm text-slate-500 dark:text-slate-400 leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* HOW IT WORKS */}
      <section id="how" className="mx-auto max-w-7xl px-6 py-20 border-t border-slate-200 dark:border-slate-800">
        <div className="text-center max-w-2xl mx-auto">
          <h2 className="text-3xl font-bold">Қалай жұмыс істейді</h2>
        </div>
        <div className="mt-14 grid md:grid-cols-3 gap-8">
          {[
            ['1', 'Курсты таңдаңыз', 'Өзіңізге қажетті бағдарламалау тілі мен деңгейді таңдап, курсқа тіркеліңіз.'],
            ['2', 'Тапсырманы орындаңыз', 'Виртуалды зертханада кодты жазып, бірден іске қосыңыз және тексеріңіз.'],
            ['3', 'AI көмегімен үйреніңіз', 'Қате болса, AI көмекшісі түсіндіреді және дұрыс жолды көрсетеді.'],
          ].map(([num, title, desc]) => (
            <div key={num} className="relative text-center">
              <div className="mx-auto h-14 w-14 rounded-2xl bg-gradient-to-br from-brand-500 to-accent-500 text-white flex items-center justify-center text-xl font-extrabold shadow-lg shadow-brand-500/30">
                {num}
              </div>
              <h3 className="mt-5 font-bold text-lg text-slate-900 dark:text-white">{title}</h3>
              <p className="mt-2 text-sm text-slate-500 dark:text-slate-400 max-w-xs mx-auto">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* LANGUAGES */}
      <section id="languages" className="mx-auto max-w-7xl px-6 py-20 border-t border-slate-200 dark:border-slate-800">
        <div className="rounded-3xl bg-gradient-to-br from-brand-600 to-accent-600 px-8 py-14 text-center text-white relative overflow-hidden">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_30%_20%,rgba(255,255,255,0.15),transparent_50%)]" />
          <h2 className="relative text-3xl font-bold">Қолдау көрсетілетін тілдер</h2>
          <p className="relative mt-3 text-brand-100">Таңдауыңызша бағдарламалау тілінде үйреніңіз</p>
          <div className="relative mt-8 flex flex-wrap justify-center gap-3">
            {languages.map((l) => (
              <span key={l} className="rounded-full bg-white/15 backdrop-blur px-5 py-2.5 text-sm font-semibold">
                {l}
              </span>
            ))}
          </div>
          <Link to="/register" className="relative mt-10 inline-block">
            <Button variant="secondary" size="lg" className="!bg-white !text-brand-700">
              Қазір бастау
            </Button>
          </Link>
        </div>
      </section>

      <footer className="border-t border-slate-200 dark:border-slate-800 py-8">
        <div className="mx-auto max-w-7xl px-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-slate-500 dark:text-slate-400">
          <p>© 2026 CodeLab — Виртуалды зертхана. Курстық жұмыс жобасы.</p>
          <p>Интеллектуалдық жүйелер мен жасанды интеллект бағыты</p>
        </div>
      </footer>
    </div>
  );
}
