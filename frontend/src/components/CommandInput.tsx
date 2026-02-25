import { useState } from 'react';

interface CommandInputProps {
  onExecute: (command: string) => void;
  isLoading: boolean;
}

export function CommandInput({ onExecute, isLoading }: CommandInputProps) {
  const [command, setCommand] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (command.trim() && !isLoading) {
      onExecute(command);
      setCommand('');
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="command" className="block text-sm font-medium text-gray-700 mb-2">
          Command
        </label>
        <textarea
          id="command"
          value={command}
          onChange={(e) => setCommand(e.target.value)}
          placeholder="Enter a command in natural language...&#10;Example: Add a product called Desk Lamp for 129 PLN"
          rows={4}
          className="command-input"
          disabled={isLoading}
        />
      </div>
      <button
        type="submit"
        disabled={!command.trim() || isLoading}
        className="btn-primary"
      >
        {isLoading ? 'Executing...' : 'Execute'}
      </button>
    </form>
  );
}
