import { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './routes/ProtectedRoute';
import AppLayout from './components/layout/AppLayout';

import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import CoursesPage from './pages/CoursesPage';
import LessonsPage from './pages/LessonsPage';
import AIAssistantPage from './pages/AIAssistantPage';
import TeacherPage from './pages/TeacherPage';
import ProfilePage from './pages/ProfilePage';

// Monaco Editor салмақты болғандықтан Виртуалды зертхана бетін жекелей жүктейміз (code-splitting)
const LabPage = lazy(() => import('./pages/LabPage'));

function PageLoader() {
  return (
    <div className="flex h-[60vh] items-center justify-center">
      <div className="h-10 w-10 rounded-full border-2 border-brand-500 border-t-transparent animate-spin" />
    </div>
  );
}

function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            {/* Публикалық беттер */}
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />

            {/* Қорғалған беттер (жалпы Layout-пен) */}
            <Route
              path="/app"
              element={
                <ProtectedRoute>
                  <AppLayout />
                </ProtectedRoute>
              }
            >
              <Route path="dashboard" element={<DashboardPage />} />
              <Route path="courses" element={<CoursesPage />} />
              <Route path="courses/:id" element={<LessonsPage />} />
              <Route path="lessons" element={<LessonsPage />} />
              <Route
                path="lab"
                element={
                  <Suspense fallback={<PageLoader />}>
                    <LabPage />
                  </Suspense>
                }
              />
              <Route
                path="lab/:taskId"
                element={
                  <Suspense fallback={<PageLoader />}>
                    <LabPage />
                  </Suspense>
                }
              />
              <Route path="ai-assistant" element={<AIAssistantPage />} />
              <Route path="teacher" element={<TeacherPage />} />
              <Route path="profile" element={<ProfilePage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;
