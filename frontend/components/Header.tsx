interface HeaderProps {
  userId: string;
  onLogout: () => void;
}

export default function Header({ userId, onLogout }: HeaderProps) {
  return (
    <header className="bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between">
      <h1 className="text-lg font-semibold text-gray-900">
        Todo AI Chatbot
      </h1>
      <div className="flex items-center gap-4">
        <span className="text-sm text-gray-500">{userId}</span>
        <button
          onClick={onLogout}
          className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
        >
          Sign out
        </button>
      </div>
    </header>
  );
}
