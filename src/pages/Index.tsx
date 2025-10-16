import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import ResumeUpload from "@/components/ResumeUpload";
import ParsedDetails from "@/components/ParsedDetails";
import { Button } from "@/components/ui/button";
import { ArrowRight } from "lucide-react";

const Index = () => {
  const navigate = useNavigate();
  const [parsedData, setParsedData] = useState<{
    name: string;
    email: string;
    skills: string[];
    experience: string;
  } | null>(null);

  const handleFileUpload = (file: File) => {
    // Simulate parsing with mock data
    setTimeout(() => {
      setParsedData({
        name: "John Doe",
        email: "john.doe@example.com",
        skills: ["React", "TypeScript", "Node.js", "Python", "Machine Learning"],
        experience: "5 years in Full Stack Development",
      });
    }, 1000);
  };

  return (
    <div className="min-h-screen flex flex-col bg-background">
      <Header />
      
      <main className="flex-1 container mx-auto px-6 py-8">
        <div className="grid lg:grid-cols-2 gap-8 max-w-7xl mx-auto">
          {/* Resume Upload Section */}
          <div className="bg-card rounded-xl shadow-md border border-border p-8">
            <h2 className="text-xl font-semibold text-foreground mb-6">
              Resume Upload
            </h2>
            <ResumeUpload onFileUpload={handleFileUpload} />
          </div>

          {/* Parsed Details Section */}
          <div className="bg-card rounded-xl shadow-md border border-border p-8">
            <ParsedDetails data={parsedData} />
            {parsedData && (
              <div className="mt-6 pt-6 border-t border-border">
                <Button 
                  onClick={() => navigate('/ats-results')}
                  className="w-full"
                >
                  View ATS Matching Results
                  <ArrowRight className="ml-2 h-4 w-4" />
                </Button>
              </div>
            )}
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default Index;
