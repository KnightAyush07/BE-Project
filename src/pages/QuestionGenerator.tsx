import { useState, useEffect } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { ArrowLeft, ArrowRight, CheckCircle2, XCircle, Clock, FileText, Loader2 } from "lucide-react";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Label } from "@/components/ui/label";
import { api, ParsedResume, Question } from "@/lib/api";
import { toast } from "sonner";

const ROLES = [
  { value: "full-stack-developer", label: "Full Stack Developer" },
  { value: "ml-developer", label: "ML Developer" },
  { value: "java-developer", label: "Java Developer" },
];

interface Answer {
  questionIndex: number;
  selectedAnswer: string;
  isCorrect: boolean;
}

const QuestionGenerator = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [resumeData, setResumeData] = useState<ParsedResume | null>(null);
  const [isReady, setIsReady] = useState(true);
  const [isGenerating, setIsGenerating] = useState(false);
  const [questions, setQuestions] = useState<Question[]>([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState<Answer[]>([]);
  const [selectedAnswer, setSelectedAnswer] = useState<string>("");
  const [testStarted, setTestStarted] = useState(false);
  const [testCompleted, setTestCompleted] = useState(false);
  const [score, setScore] = useState(0);
  const [timeRemaining, setTimeRemaining] = useState(600); // 10 minutes in seconds

  // Load resume data on mount
  useEffect(() => {
    const candidateData = (location.state as { parsedData?: ParsedResume })?.parsedData;
    let data: ParsedResume | null = null;

    if (candidateData) {
      data = candidateData;
    } else {
      const stored = localStorage.getItem('parsedResume');
      if (stored) {
        data = JSON.parse(stored);
      }
    }

    if (!data) {
      toast.error("No resume data found. Please upload a resume first.");
      navigate('/');
      return;
    }

    setResumeData(data);
  }, [location, navigate]);

  // Timer countdown
  useEffect(() => {
    if (testStarted && !testCompleted && timeRemaining > 0) {
      const timer = setInterval(() => {
        setTimeRemaining((prev) => {
          if (prev <= 1) {
            handleSubmitTest();
            return 0;
          }
          return prev - 1;
        });
      }, 1000);

      return () => clearInterval(timer);
    }
  }, [testStarted, testCompleted, timeRemaining]);

  const generateQuestions = async () => {
    if (!resumeData) {
      toast.error("No resume data found");
      return;
    }

    setIsGenerating(true);
    setIsReady(false);

    try {
      // Use selected role from resume data
      const roleToUse = resumeData.selectedRole
        ? ROLES.find(r => r.value === resumeData.selectedRole)?.label || "Software Engineer"
        : "Software Engineer";

      const response = await api.generateQuestions(
        roleToUse,
        resumeData.skills,
        resumeData.experience,
        10 // Generate 10 questions for the test
      );

      setQuestions(response.questions);
      setIsGenerating(false);
      setTestStarted(true);
      toast.success("Test started! Good luck!");
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Failed to generate questions");
      console.error("Error generating questions:", error);
      setIsGenerating(false);
      setIsReady(true);
    }
  };

  const handleAnswerSelect = (answer: string) => {
    setSelectedAnswer(answer);
  };

  const handleNextQuestion = () => {
    if (!selectedAnswer) {
      toast.error("Please select an answer");
      return;
    }

    const currentQuestion = questions[currentQuestionIndex];
    const isCorrect = selectedAnswer === currentQuestion.correct_answer;

    // Save answer
    setAnswers([
      ...answers,
      {
        questionIndex: currentQuestionIndex,
        selectedAnswer,
        isCorrect,
      },
    ]);

    // Move to next question or complete test
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
      setSelectedAnswer("");
    } else {
      handleSubmitTest();
    }
  };

  const handleSubmitTest = () => {
    // Calculate final answer for current question if not saved
    if (selectedAnswer && currentQuestionIndex < questions.length) {
      const currentQuestion = questions[currentQuestionIndex];
      const isCorrect = selectedAnswer === currentQuestion.correct_answer;
      setAnswers([
        ...answers,
        {
          questionIndex: currentQuestionIndex,
          selectedAnswer,
          isCorrect,
        },
      ]);
    }

    // Calculate score
    const correctAnswers = answers.filter((a) => a.isCorrect).length;
    const finalScore = Math.round((correctAnswers / questions.length) * 100);
    setScore(finalScore);
    setTestCompleted(true);
    setTestStarted(false);
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const currentQuestion = questions[currentQuestionIndex];
  const roleLabel = resumeData?.selectedRole
    ? ROLES.find(r => r.value === resumeData.selectedRole)?.label || "Test"
    : "Test";

  // Ready for Test Screen
  if (isReady && !testStarted) {
    return (
      <div className="min-h-screen flex flex-col bg-background">
        <Header />
        <main className="flex-1 container mx-auto px-6 py-8">
          <Link to="/ats-results">
            <Button variant="ghost" className="mb-6">
              <ArrowLeft className="mr-2 h-4 w-4" />
              Back to ATS Results
            </Button>
          </Link>

          <div className="max-w-4xl mx-auto">
            <Card className="bg-card border-border">
              <CardHeader className="text-center">
                <div className="mx-auto mb-4 w-20 h-20 rounded-full bg-primary/10 flex items-center justify-center">
                  <FileText className="w-10 h-10 text-primary" />
                </div>
                <CardTitle className="text-3xl font-bold">Ready for Test</CardTitle>
                <CardDescription className="text-lg mt-2">
                  Online Assessment - {roleLabel}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="bg-muted/30 rounded-lg p-6 space-y-4">
                  <div>
                    <h3 className="font-semibold text-foreground mb-2">Test Information</h3>
                    <ul className="space-y-2 text-sm text-muted-foreground">
                      <li className="flex items-center gap-2">
                        <CheckCircle2 className="w-4 h-4 text-green-600" />
                        <span><strong>Role:</strong> {roleLabel}</span>
                      </li>
                      <li className="flex items-center gap-2">
                        <CheckCircle2 className="w-4 h-4 text-green-600" />
                        <span><strong>Number of Questions:</strong> 10 MCQs</span>
                      </li>
                      <li className="flex items-center gap-2">
                        <CheckCircle2 className="w-4 h-4 text-green-600" />
                        <span><strong>Time Limit:</strong> 10 minutes</span>
                      </li>
                      <li className="flex items-center gap-2">
                        <CheckCircle2 className="w-4 h-4 text-green-600" />
                        <span><strong>Questions based on:</strong> Your resume skills and experience</span>
                      </li>
                    </ul>
                  </div>

                  <div className="pt-4 border-t border-border">
                    <h3 className="font-semibold text-foreground mb-2">Instructions</h3>
                    <ul className="space-y-1 text-sm text-muted-foreground list-disc list-inside">
                      <li>Read each question carefully before selecting your answer</li>
                      <li>You can navigate between questions using Next button</li>
                      <li>The test will auto-submit when time runs out</li>
                      <li>Your answers are saved automatically</li>
                    </ul>
                  </div>
                </div>

                <Button
                  onClick={generateQuestions}
                  disabled={isGenerating}
                  className="w-full"
                  size="lg"
                >
                  {isGenerating ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Generating Questions...
                    </>
                  ) : (
                    <>
                      Start Test
                      <ArrowRight className="ml-2 h-4 w-4" />
                    </>
                  )}
                </Button>
              </CardContent>
            </Card>
          </div>
        </main>
        <Footer />
      </div>
    );
  }

  // Test in Progress
  if (testStarted && !testCompleted && currentQuestion) {
    return (
      <div className="min-h-screen flex flex-col bg-background">
        <Header />
        <main className="flex-1 container mx-auto px-6 py-8">
          <div className="max-w-4xl mx-auto">
            {/* Test Header */}
            <Card className="mb-6 bg-card border-border">
              <CardContent className="p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="text-xl font-semibold text-foreground">{roleLabel} Assessment</h2>
                    <p className="text-sm text-muted-foreground">
                      Question {currentQuestionIndex + 1} of {questions.length}
                    </p>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="flex items-center gap-2">
                      <Clock className="w-4 h-4 text-primary" />
                      <span className="font-mono font-semibold text-foreground">
                        {formatTime(timeRemaining)}
                      </span>
                    </div>
                    <div className="text-sm text-muted-foreground">
                      Progress: {Math.round(((currentQuestionIndex + 1) / questions.length) * 100)}%
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Question Card */}
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle className="text-xl">
                  Question {currentQuestionIndex + 1}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <div>
                  <p className="text-lg text-foreground mb-6">{currentQuestion.question}</p>

                  <RadioGroup
                    value={selectedAnswer}
                    onValueChange={handleAnswerSelect}
                    className="space-y-3"
                  >
                    {currentQuestion.options.map((option, index) => (
                      <div
                        key={index}
                        className="flex items-center space-x-2 p-4 rounded-lg border border-border hover:bg-muted/50 transition-colors cursor-pointer"
                      >
                        <RadioGroupItem value={option} id={`option-${index}`} />
                        <Label
                          htmlFor={`option-${index}`}
                          className="flex-1 cursor-pointer text-foreground"
                        >
                          {option}
                        </Label>
                      </div>
                    ))}
                  </RadioGroup>
                </div>

                <div className="flex justify-between pt-4 border-t border-border">
                  <Button
                    variant="outline"
                    onClick={() => {
                      if (currentQuestionIndex > 0) {
                        setCurrentQuestionIndex(currentQuestionIndex - 1);
                        const prevAnswer = answers.find(
                          (a) => a.questionIndex === currentQuestionIndex - 1
                        );
                        setSelectedAnswer(prevAnswer?.selectedAnswer || "");
                      }
                    }}
                    disabled={currentQuestionIndex === 0}
                  >
                    <ArrowLeft className="mr-2 h-4 w-4" />
                    Previous
                  </Button>

                  {currentQuestionIndex < questions.length - 1 ? (
                    <Button onClick={handleNextQuestion} disabled={!selectedAnswer}>
                      Next
                      <ArrowRight className="ml-2 h-4 w-4" />
                    </Button>
                  ) : (
                    <Button onClick={handleSubmitTest} disabled={!selectedAnswer}>
                      Submit Test
                      <CheckCircle2 className="ml-2 h-4 w-4" />
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>
        </main>
        <Footer />
      </div>
    );
  }

  // Test Completed - Results
  if (testCompleted) {
    const correctCount = answers.filter((a) => a.isCorrect).length;
    const totalQuestions = questions.length;

    return (
      <div className="min-h-screen flex flex-col bg-background">
        <Header />
        <main className="flex-1 container mx-auto px-6 py-8">
          <div className="max-w-4xl mx-auto">
            <Card className="bg-card border-border">
              <CardHeader className="text-center">
                <div
                  className={`mx-auto mb-4 w-20 h-20 rounded-full flex items-center justify-center ${
                    score >= 70
                      ? "bg-green-500/10"
                      : score >= 50
                      ? "bg-yellow-500/10"
                      : "bg-red-500/10"
                  }`}
                >
                  {score >= 70 ? (
                    <CheckCircle2 className="w-10 h-10 text-green-600" />
                  ) : (
                    <XCircle className="w-10 h-10 text-red-600" />
                  )}
                </div>
                <CardTitle className="text-3xl font-bold">Test Completed!</CardTitle>
                <CardDescription className="text-lg mt-2">
                  Your {roleLabel} Assessment Results
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* Score Display */}
                <div className="text-center py-6 bg-muted/30 rounded-lg">
                  <div className="text-5xl font-bold text-foreground mb-2">{score}%</div>
                  <div className="text-muted-foreground">
                    {correctCount} out of {totalQuestions} questions correct
                  </div>
                </div>

                {/* Performance Message */}
                <div className="text-center">
                  {score >= 80 && (
                    <p className="text-green-600 font-semibold">
                      Excellent! You have a strong understanding of {roleLabel} concepts.
                    </p>
                  )}
                  {score >= 60 && score < 80 && (
                    <p className="text-yellow-600 font-semibold">
                      Good performance! You have a solid foundation in {roleLabel}.
                    </p>
                  )}
                  {score < 60 && (
                    <p className="text-red-600 font-semibold">
                      Keep practicing! Review the concepts and try again.
                    </p>
                  )}
                </div>

                {/* Question Review */}
                <div className="space-y-4">
                  <h3 className="font-semibold text-foreground">Question Review</h3>
                  {questions.map((question, index) => {
                    const answer = answers.find((a) => a.questionIndex === index);
                    return (
                      <Card
                        key={index}
                        className={`border-2 ${
                          answer?.isCorrect
                            ? "border-green-500/50 bg-green-500/5"
                            : "border-red-500/50 bg-red-500/5"
                        }`}
                      >
                        <CardContent className="p-4 space-y-3">
                          <div className="flex items-start justify-between">
                            <p className="font-medium text-foreground">
                              Q{index + 1}: {question.question}
                            </p>
                            {answer?.isCorrect ? (
                              <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0" />
                            ) : (
                              <XCircle className="w-5 h-5 text-red-600 flex-shrink-0" />
                            )}
                          </div>
                          <div className="space-y-2">
                            <div>
                              <span className="text-sm font-medium text-muted-foreground">
                                Your Answer:{" "}
                              </span>
                              <span
                                className={`text-sm ${
                                  answer?.isCorrect ? "text-green-600" : "text-red-600"
                                }`}
                              >
                                {answer?.selectedAnswer || "Not answered"}
                              </span>
                            </div>
                            {!answer?.isCorrect && (
                              <div>
                                <span className="text-sm font-medium text-muted-foreground">
                                  Correct Answer:{" "}
                                </span>
                                <span className="text-sm text-green-600">
                                  {question.correct_answer}
                                </span>
                              </div>
                            )}
                            {question.explanation && (
                              <div className="mt-2 p-3 bg-muted/50 rounded-lg">
                                <span className="text-sm font-medium text-muted-foreground">
                                  Explanation:{" "}
                                </span>
                                <span className="text-sm text-foreground">
                                  {question.explanation}
                                </span>
                              </div>
                            )}
                          </div>
                        </CardContent>
                      </Card>
                    );
                  })}
                </div>

                {/* Actions */}
                <div className="flex gap-4 pt-4">
                  <Button
                    variant="outline"
                    onClick={() => {
                      setTestCompleted(false);
                      setTestStarted(false);
                      setIsReady(true);
                      setCurrentQuestionIndex(0);
                      setAnswers([]);
                      setSelectedAnswer("");
                      setScore(0);
                      setTimeRemaining(600);
                    }}
                    className="flex-1"
                  >
                    Retake Test
                  </Button>
                  <Button
                    onClick={() => navigate('/ats-results')}
                    className="flex-1"
                  >
                    Back to Results
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        </main>
        <Footer />
      </div>
    );
  }

  // Loading state
  return (
    <div className="min-h-screen flex items-center justify-center">
      <Loader2 className="h-8 w-8 animate-spin" />
    </div>
  );
};

export default QuestionGenerator;
