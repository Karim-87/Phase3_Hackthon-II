import { useEffect } from 'react';
import { useRouter } from 'next/router';
import { useAuth } from '@/lib/auth';
import LoginScreen from '@/components/LoginScreen';

export default function LoginPage() {
  const { authenticated, login, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && authenticated) {
      router.push('/');
    }
  }, [loading, authenticated, router]);

  const handleLogin = async (email: string, password: string) => {
    // In production, this would call Better Auth API
    // For now, simulate login with a mock token
    const mockToken = btoa(JSON.stringify({ sub: email, exp: Date.now() + 86400000 }));
    login(mockToken, email);
    router.push('/');
  };

  const handleSignUp = async (name: string, email: string, password: string) => {
    // In production, this would call Better Auth sign-up API
    // For now, simulate sign-up then auto-login
    const mockToken = btoa(JSON.stringify({ sub: email, name, exp: Date.now() + 86400000 }));
    login(mockToken, email);
    router.push('/');
  };

  if (loading || authenticated) {
    return null;
  }

  return <LoginScreen onLogin={handleLogin} onSignUp={handleSignUp} />;
}
