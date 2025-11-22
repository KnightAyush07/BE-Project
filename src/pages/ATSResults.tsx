import { Link, useNavigate, useLocation } from "react-router-dom";
import { useState, useEffect } from "react";
import { ArrowLeft, User, Code, Briefcase, CheckCircle2, ArrowRight, Loader2 } from "lucide-react";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { api, ParsedResume, ATSResult } from "@/lib/api";
import { toast } from "sonner";

const ATSResults = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [candidateData, setCandidateData] = useState<ParsedResume | null>(null);
  const [atsResult, setAtsResult] = useState<ATSResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // Get candidate data from location state or localStorage
  useEffect(() => {
    const data = (location.state as { parsedData?: ParsedResume })?.parsedData;
    if (data) {
      setCandidateData(data);
      // ATS score is already calculated during resume parsing (ML processing)
      if (data.ats_score !== undefined) {
        setAtsResult({
          ats_score: data.ats_score,
          matched_keywords: data.matched_keywords || [],
          explanation: data.ats_explanation || "",
          job_title: data.job_title || "",
        });
        setIsLoading(false);
      } else {
        setIsLoading(false);
        toast.warning("ATS score not found in resume data");
      }
    } else {
      // Try to get from localStorage
      const stored = localStorage.getItem('parsedResume');
      if (stored) {
        try {
          const parsed = JSON.parse(stored);
          setCandidateData(parsed);
          // ATS score is already calculated during resume parsing (ML processing)
          if (parsed.ats_score !== undefined) {
            setAtsResult({
              ats_score: parsed.ats_score,
              matched_keywords: parsed.matched_keywords || [],
              explanation: parsed.ats_explanation || "",
              job_title: parsed.job_title || "",
            });
            setIsLoading(false);
          } else {
            setIsLoading(false);
            toast.warning("ATS score not found in stored data. Please re-upload your resume.");
          }
        } catch (e) {
          toast.error("Failed to parse stored resume data");
          navigate('/');
        }
      } else {
        toast.error("No resume data found. Please upload a resume first.");
        navigate('/');
      }
    }
  }, [location, navigate]);

  if (!candidateData) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  const atsScore = atsResult?.ats_score || 0;
  const matchedKeywords = atsResult?.matched_keywords || [];

  const circumference = 2 * Math.PI * 70;
  const progress = (atsScore / 100) * circumference;

  return (
    <div className="min-h-screen flex flex-col bg-background">
      <Header />
      
      <main className="flex-1 container mx-auto px-6 py-8">
        <Link to="/">
          <Button variant="ghost" className="mb-6">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Upload
          </Button>
        </Link>

        <div className="max-w-7xl mx-auto space-y-8">
          <div className="grid lg:grid-cols-2 gap-8">
            {/* Candidate Information */}
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle className="text-xl font-semibold flex items-center gap-2">
                  <User className="h-5 w-5 text-primary" />
                  Candidate Information
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                {isLoading ? (
                  <div className="flex items-center justify-center py-8">
                    <Loader2 className="h-6 w-6 animate-spin" />
                    <span className="ml-2 text-muted-foreground">Calculating ATS score...</span>
                  </div>
                ) : (
                  <>
                    <div>
                      <p className="text-sm text-muted-foreground mb-1">Name</p>
                      <p className="text-lg font-medium text-foreground">{candidateData.name}</p>
                    </div>

                    <div>
                      <p className="text-sm text-muted-foreground mb-1">Email</p>
                      <p className="text-lg font-medium text-foreground">{candidateData.email}</p>
                    </div>

                    <div>
                      <div className="flex items-center gap-2 mb-2">
                        <Briefcase className="h-4 w-4 text-primary" />
                        <p className="text-sm text-muted-foreground">Experience</p>
                      </div>
                      <p className="text-foreground">{candidateData.experience}</p>
                    </div>

                    <div>
                      <div className="flex items-center gap-2 mb-2">
                        <Code className="h-4 w-4 text-primary" />
                        <p className="text-sm text-muted-foreground">Skills</p>
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {candidateData.skills.map((skill) => (
                          <Badge key={skill} variant="secondary" className="text-xs">
                            {skill}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  </>
                )}
              </CardContent>
            </Card>

            {/* ATS Score */}
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle className="text-xl font-semibold flex items-center gap-2">
                  <CheckCircle2 className="h-5 w-5 text-primary" />
                  ATS Matching Score
                </CardTitle>
                {atsResult?.job_title && (
                  <p className="text-sm text-muted-foreground mt-2">
                    Role: <span className="font-medium text-foreground">{atsResult.job_title}</span>
                  </p>
                )}
              </CardHeader>
              <CardContent className="flex items-center justify-center py-8">
                {isLoading ? (
                  <div className="flex flex-col items-center gap-4">
                    <Loader2 className="h-8 w-8 animate-spin text-primary" />
                    <span className="text-sm text-muted-foreground">Calculating ATS score...</span>
                  </div>
                ) : atsResult ? (
                  <div className="relative">
                    <svg width="200" height="200" className="transform -rotate-90">
                      {/* Background circle */}
                      <circle
                        cx="100"
                        cy="100"
                        r="70"
                        stroke="hsl(var(--muted))"
                        strokeWidth="12"
                        fill="none"
                      />
                      {/* Progress circle */}
                      <circle
                        cx="100"
                        cy="100"
                        r="70"
                        stroke={atsScore >= 70 ? "hsl(142 76% 36%)" : atsScore >= 50 ? "hsl(38 92% 50%)" : "hsl(0 84% 60%)"}
                        strokeWidth="12"
                        fill="none"
                        strokeDasharray={circumference}
                        strokeDashoffset={circumference - progress}
                        strokeLinecap="round"
                        className="transition-all duration-1000 ease-out"
                      />
                    </svg>
                    <div className="absolute inset-0 flex flex-col items-center justify-center">
                      <span className="text-5xl font-bold text-foreground">{atsScore.toFixed(1)}%</span>
                      <span className="text-sm text-muted-foreground mt-1">ATS Score</span>
                    </div>
                  </div>
                ) : (
                  <div className="text-center">
                    <p className="text-muted-foreground">ATS score not available</p>
                    <p className="text-sm text-muted-foreground mt-2">Please upload a resume to calculate ATS score</p>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Matched Keywords */}
          {atsResult && (
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle className="text-xl font-semibold">Top Matched Keywords</CardTitle>
                <p className="text-sm text-muted-foreground">
                  Keywords found in both resume and job description
                </p>
                {atsResult.explanation && (
                  <p className="text-sm text-muted-foreground mt-2 p-3 bg-muted/30 rounded-lg">
                    {atsResult.explanation}
                  </p>
                )}
              </CardHeader>
              <CardContent>
                {matchedKeywords.length > 0 ? (
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    {matchedKeywords.map((keyword, index) => (
                      <div
                        key={index}
                        className="flex items-center gap-2 p-3 rounded-lg bg-muted/30 border border-border"
                      >
                        <CheckCircle2 className="h-4 w-4 text-green-600 flex-shrink-0" />
                        <span className="text-sm font-medium text-foreground">{keyword}</span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted-foreground">No matched keywords found.</p>
                )}
              </CardContent>
            </Card>
          )}

          {/* Next Step CTA */}
          <Card className="bg-gradient-to-r from-primary/10 to-primary/5 border-primary/20">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-lg font-semibold text-foreground mb-1">
                    Generate Interview Questions
                  </h3>
                  <p className="text-sm text-muted-foreground">
                    Use AI to create personalized technical questions based on this candidate profile
                  </p>
                </div>
                <Button 
                  onClick={() => {
                    if (candidateData) {
                      navigate('/question-generator', { state: { parsedData: candidateData } });
                    } else {
                      navigate('/question-generator');
                    }
                  }}
                  className="ml-4"
                  disabled={isLoading}
                >
                  Generate Questions
                  <ArrowRight className="ml-2 h-4 w-4" />
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default ATSResults;
