import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import type { User, UserRole } from '../types';
import { api, ApiError, clearTokens, getAccessToken, setTokens } from '../lib/api';
import { mapUser, type BackendUser } from '../lib/adapters';

interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

interface AuthResponsePayload {
  tokens: AuthTokens;
  user: BackendUser;
}

interface RegisterPayload {
  firstName: string;
  lastName: string;
  email: string;
  password: string;
  role: UserRole;
}

interface AuthContextValue {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<User>;
  register: (payload: RegisterPayload) => Promise<User>;
  logout: () => void;
  setUser: (user: User) => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Беттің алғашқы жүктелуінде токен бар болса, сессияны қалпына келтіреміз
  useEffect(() => {
    const token = getAccessToken();
    if (!token) {
      setIsLoading(false);
      return;
    }
    api
      .get<BackendUser>('/users/me')
      .then((backendUser) => setUser(mapUser(backendUser)))
      .catch(() => clearTokens())
      .finally(() => setIsLoading(false));
  }, []);

  const login = async (email: string, password: string): Promise<User> => {
    const result = await api.post<AuthResponsePayload>('/auth/login', { email, password });
    setTokens(result.tokens.access_token, result.tokens.refresh_token);
    const mapped = mapUser(result.user);
    setUser(mapped);
    return mapped;
  };

  const register = async (payload: RegisterPayload): Promise<User> => {
    const result = await api.post<AuthResponsePayload>('/auth/register', {
      first_name: payload.firstName,
      last_name: payload.lastName,
      email: payload.email,
      password: payload.password,
      role: payload.role,
    });
    setTokens(result.tokens.access_token, result.tokens.refresh_token);
    const mapped = mapUser(result.user);
    setUser(mapped);
    return mapped;
  };

  const logout = () => {
    clearTokens();
    setUser(null);
    // Серверге logout сұранысын жіберу (stateless JWT, бірақ аудит үшін пайдалы)
    api.post('/auth/logout').catch(() => undefined);
  };

  return (
    <AuthContext.Provider value={{ user, isAuthenticated: !!user, isLoading, login, register, logout, setUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth AuthProvider ішінде қолданылуы керек');
  return ctx;
}

export { ApiError };
