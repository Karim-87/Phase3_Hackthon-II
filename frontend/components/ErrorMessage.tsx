interface ErrorMessageProps {
  message: string;
  onRetry?: () => void;
  onDismiss: () => void;
}

export default function ErrorMessage({ message, onRetry, onDismiss }: ErrorMessageProps) {
  return (
    <div className="mx-4 p-3 bg-red-50 border border-red-200 rounded-lg text-sm animate-fade-in">
      <div className="flex items-center justify-between">
        <span className="text-red-700">{message}</span>
        <div className="flex items-center gap-2 ml-4">
          {onRetry && (
            <button
              onClick={onRetry}
              className="text-red-600 hover:text-red-800 font-medium text-xs"
            >
              Retry
            </button>
          )}
          <button
            onClick={onDismiss}
            className="text-red-400 hover:text-red-600 text-xs"
          >
            Dismiss
          </button>
        </div>
      </div>
    </div>
  );
}
