import { Link, useNavigate } from "react-router-dom";
import { ArrowLeft, User, Code, Briefcase, CheckCircle2, ArrowRight } from "lucide-react";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

const ATSResults = () => {
  const navigate = useNavigate();
  const candidateData = {
    name: "John Doe",
    email: "john.doe@example.com",
    experience: "5 years in Full Stack Development",
    skills: ["React", "TypeScript", "Node.js", "Python", "Machine Learning"],
  };

  const atsScore = 82;
  
  const matchedKeywords = [
    "Python",
    "Data Analysis",
    "Machine Learning",
    "React",
    "TypeScript",
    "API Development",
    "Database Design",
    "Problem Solving"
  ];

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
              </CardContent>
            </Card>

            {/* ATS Score */}
            <Card className="bg-card border-border">
              <CardHeader>
                <CardTitle className="text-xl font-semibold flex items-center gap-2">
                  <CheckCircle2 className="h-5 w-5 text-primary" />
                  ATS Matching Score
                </CardTitle>
              </CardHeader>
              <CardContent className="flex items-center justify-center py-8">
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
                      stroke="hsl(142 76% 36%)"
                      strokeWidth="12"
                      fill="none"
                      strokeDasharray={circumference}
                      strokeDashoffset={circumference - progress}
                      strokeLinecap="round"
                      className="transition-all duration-1000 ease-out"
                    />
                  </svg>
                  <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span className="text-5xl font-bold text-foreground">{atsScore}%</span>
                    <span className="text-sm text-muted-foreground mt-1">ATS Score</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Matched Keywords */}
          <Card className="bg-card border-border">
            <CardHeader>
              <CardTitle className="text-xl font-semibold">Top Matched Keywords</CardTitle>
              <p className="text-sm text-muted-foreground">
                Keywords found in both resume and job description
              </p>
            </CardHeader>
            <CardContent>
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
            </CardContent>
          </Card>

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
                <Button onClick={() => navigate('/question-generator')} className="ml-4">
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
