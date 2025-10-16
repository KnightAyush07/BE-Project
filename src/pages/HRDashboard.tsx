import { Link } from "react-router-dom";
import { ArrowLeft, Users, UserCheck, Calendar, TrendingUp } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

const HRDashboard = () => {
  const metrics = [
    {
      title: "Total Candidates",
      value: "50",
      icon: Users,
      color: "text-blue-600",
      bgColor: "bg-blue-50",
    },
    {
      title: "Shortlisted",
      value: "20",
      icon: UserCheck,
      color: "text-green-600",
      bgColor: "bg-green-50",
    },
    {
      title: "Pending Interviews",
      value: "5",
      icon: Calendar,
      color: "text-orange-600",
      bgColor: "bg-orange-50",
    },
  ];

  const atsScoreData = [
    { name: "Candidate A", score: 92 },
    { name: "Candidate B", score: 88 },
    { name: "Candidate C", score: 85 },
    { name: "Candidate D", score: 82 },
    { name: "Candidate E", score: 78 },
  ];

  const explainableReports = [
    {
      candidate: "Candidate A",
      reason: "Shortlisted due to high technical depth in Machine Learning and 8+ years of relevant experience.",
    },
    {
      candidate: "Candidate B",
      reason: "Strong match with job requirements. Expertise in React, TypeScript, and cloud architecture.",
    },
    {
      candidate: "Candidate C",
      reason: "Excellent cultural fit. Leadership experience and strong communication skills demonstrated.",
    },
  ];

  return (
    <div className="min-h-screen bg-background">
      <div className="border-b border-border bg-card">
        <div className="container mx-auto px-6 py-4">
          <Link to="/question-generator">
            <Button variant="ghost" size="sm">
              <ArrowLeft className="mr-2 h-4 w-4" />
              Back
            </Button>
          </Link>
        </div>
      </div>

      <div className="container mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-foreground mb-2">
            HR Dashboard — Multi-Agent AI Framework
          </h1>
          <p className="text-muted-foreground">
            Real-time insights and analytics for technical hiring
          </p>
        </div>

        {/* Metrics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          {metrics.map((metric) => {
            const Icon = metric.icon;
            return (
              <Card key={metric.title} className="border-border">
                <CardContent className="p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-muted-foreground mb-1">
                        {metric.title}
                      </p>
                      <p className="text-4xl font-bold text-foreground">
                        {metric.value}
                      </p>
                    </div>
                    <div className={`${metric.bgColor} p-3 rounded-lg`}>
                      <Icon className={`h-8 w-8 ${metric.color}`} />
                    </div>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>

        <div className="grid lg:grid-cols-3 gap-6">
          {/* ATS Scores Chart */}
          <Card className="lg:col-span-2 border-border">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="h-5 w-5 text-primary" />
                Top Candidates ATS Scores
              </CardTitle>
              <CardDescription>
                Performance metrics based on resume-job matching algorithm
              </CardDescription>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={atsScoreData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                  <XAxis 
                    dataKey="name" 
                    stroke="hsl(var(--muted-foreground))"
                    fontSize={12}
                  />
                  <YAxis 
                    stroke="hsl(var(--muted-foreground))"
                    fontSize={12}
                    domain={[0, 100]}
                  />
                  <Tooltip 
                    contentStyle={{
                      backgroundColor: "hsl(var(--card))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: "8px",
                    }}
                    labelStyle={{ color: "hsl(var(--foreground))" }}
                  />
                  <Bar 
                    dataKey="score" 
                    fill="hsl(var(--primary))"
                    radius={[8, 8, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          {/* Explainable Reports */}
          <Card className="border-border">
            <CardHeader>
              <CardTitle>Explainable Reports</CardTitle>
              <CardDescription>
                AI-generated insights for hiring decisions
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {explainableReports.map((report, index) => (
                  <div 
                    key={index}
                    className="p-4 rounded-lg bg-muted/30 border border-border"
                  >
                    <p className="font-semibold text-foreground mb-2">
                      {report.candidate}
                    </p>
                    <p className="text-sm text-muted-foreground leading-relaxed">
                      {report.reason}
                    </p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Footer Note */}
        <div className="mt-8 p-4 bg-primary/5 border border-primary/20 rounded-lg">
          <p className="text-sm text-muted-foreground text-center">
            <span className="font-semibold text-foreground">Powered by Multi-Agent AI</span> - 
            Combining ATS scoring, resume parsing, and explainable AI for better hiring decisions
          </p>
        </div>
      </div>
    </div>
  );
};

export default HRDashboard;
