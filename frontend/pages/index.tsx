import { useEffect } from 'react';
import { useRouter } from 'next/router';
import { useAuth } from '@/lib/auth';
import Chat from '@/components/Chat';
import Header from '@/components/Header';

export default function Home() {
  const { authenticated, userId, logout, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !authenticated) {
      router.push('/login');
    }
  }, [loading, authenticated, router]);

  if (loading || !authenticated) {
    return null;
  }

  return (
    <div className="h-full flex flex-col">
      <Header userId={userId} onLogout={logout} />
      <main className="flex-1 overflow-hidden">
        <Chat userId={userId} />
      </main>
    </div>
  );
}
