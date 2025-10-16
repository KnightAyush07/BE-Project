import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowLeft, Terminal, ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";

const QuestionGenerator = () => {
  const navigate = useNavigate();
  const [isGenerating, setIsGenerating] = useState(true);
  const [showQuestions, setShowQuestions] = useState(false);
  const [currentQuestion, setCurrentQuestion] = useState(0);

  const questions = [
    "Explain the difference between TCP and UDP.",
    "What is a binary search algorithm?",
    "Define normalization in databases."
  ];

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsGenerating(false);
      setShowQuestions(true);
    }, 2000);

    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    if (showQuestions && currentQuestion < questions.length) {
      const timer = setTimeout(() => {
        setCurrentQuestion(prev => prev + 1);
      }, 500);
      return () => clearTimeout(timer);
    }
  }, [showQuestions, currentQuestion, questions.length]);

  return (
    <div className="min-h-screen bg-background p-6">
      <div className="max-w-4xl mx-auto">
        <Link to="/ats-results">
          <Button variant="ghost" className="mb-6">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to ATS Results
          </Button>
        </Link>

        <div className="bg-black rounded-lg shadow-2xl overflow-hidden border-2 border-green-500/30">
          {/* Terminal Header */}
          <div className="bg-gray-900 px-4 py-2 flex items-center gap-2 border-b border-green-500/30">
            <div className="flex gap-2">
              <div className="w-3 h-3 rounded-full bg-red-500"></div>
              <div className="w-3 h-3 rounded-full bg-yellow-500"></div>
              <div className="w-3 h-3 rounded-full bg-green-500"></div>
            </div>
            <div className="flex items-center gap-2 ml-4">
              <Terminal className="w-4 h-4 text-green-400" />
              <span className="text-green-400 text-sm font-mono">question_generator.py</span>
            </div>
          </div>

          {/* Terminal Content */}
          <div className="p-6 font-mono text-sm min-h-[400px]">
            <div className="mb-4">
              <span className="text-green-400">$</span>
              <span className="text-white ml-2">python question_generator.py</span>
            </div>

            <div className="mb-6">
              <span className="text-gray-400">{'>'}</span>
              <span className="text-white ml-2">Initializing AI Question Generator...</span>
            </div>

            <div className="mb-6">
              <span className="text-gray-400">{'>'}</span>
              <span className="text-cyan-400 ml-2">Model: LLaMA 3 / Gemini Prototype</span>
            </div>

            <div className="mb-8">
              <span className="text-gray-400">{'>'}</span>
              <span className="text-white ml-2">Status: </span>
              {isGenerating ? (
                <span className="text-yellow-400 animate-pulse">Generating...</span>
              ) : (
                <span className="text-green-400">Done! ✓</span>
              )}
            </div>

            {showQuestions && (
              <div className="space-y-6">
                <div className="text-cyan-400 mb-4">
                  === Generated Questions ===
                </div>
                
                {questions.slice(0, currentQuestion).map((question, index) => (
                  <div key={index} className="animate-fade-in">
                    <span className="text-green-400">[Q{index + 1}]</span>
                    <span className="text-white ml-3">{question}</span>
                  </div>
                ))}

                {currentQuestion >= questions.length && (
                  <div className="mt-8 pt-6 border-t border-green-500/30">
                    <span className="text-gray-400">{'>'}</span>
                    <span className="text-green-400 ml-2">Process completed successfully.</span>
                    <span className="text-white ml-2 animate-pulse">_</span>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Info Card */}
        <div className="mt-6 p-4 bg-card rounded-lg border border-border">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-semibold text-foreground mb-1">AI Question Generator Prototype</p>
              <p className="text-sm text-muted-foreground">
                This demo showcases how LLM models can generate technical interview questions 
                based on candidate profiles and job requirements.
              </p>
            </div>
            <Button onClick={() => navigate('/hr-dashboard')} className="ml-4">
              View Dashboard
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default QuestionGenerator;
