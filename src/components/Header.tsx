import { Brain } from "lucide-react";

const Header = () => {
  return (
    <header className="w-full bg-card border-b border-border shadow-sm">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center gap-3">
          <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-gradient-to-br from-primary to-primary-dark">
            <Brain className="w-6 h-6 text-primary-foreground" />
          </div>
          <h1 className="text-2xl font-bold bg-gradient-to-r from-primary to-primary-dark bg-clip-text text-transparent">
            Multi-Agent AI Hiring System
          </h1>
        </div>
      </div>
    </header>
  );
};

export default Header;
