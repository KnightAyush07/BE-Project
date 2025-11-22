import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import ResumeUpload from "@/components/ResumeUpload";
import ParsedDetails from "@/components/ParsedDetails";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { ArrowRight, User, GraduationCap, Briefcase, CheckCircle2, AlertTriangle } from "lucide-react";
import { api, ParsedResume } from "@/lib/api";
import { toast } from "sonner";

const ROLES = [
  { value: "full-stack-developer", label: "Full Stack Developer" },
  { value: "ml-developer", label: "ML Developer" },
  { value: "java-developer", label: "Java Developer" },
];

const Index = () => {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [collegeName, setCollegeName] = useState("");
  const [selectedRole, setSelectedRole] = useState<string>("");
  const [parsedData, setParsedData] = useState<ParsedResume | null>(null);
  const [isParsing, setIsParsing] = useState(false);

  // Restore data from localStorage when component mounts
  // Only restore if it's a navigation (not a page refresh)
  useEffect(() => {
    // Check if this is a page refresh or navigation
    const navigationEntry = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming;
    const isPageRefresh = navigationEntry?.type === 'reload';
    
    // If it's a page refresh, clear the data
    if (isPageRefresh) {
      // Clear localStorage on refresh
      localStorage.removeItem('parsedResume');
      setName("");
      setCollegeName("");
      setSelectedRole("");
      setParsedData(null);
      return;
    }
    
    // If it's a navigation (back button, etc.), restore data
    const stored = localStorage.getItem('parsedResume');
    if (stored) {
      try {
        const parsed = JSON.parse(stored);
        // Restore all fields
        if (parsed.name) setName(parsed.name);
        if (parsed.collegeName) setCollegeName(parsed.collegeName);
        if (parsed.selectedRole) setSelectedRole(parsed.selectedRole);
        if (parsed) setParsedData(parsed);
      } catch (e) {
        console.error("Failed to restore data from localStorage:", e);
      }
    }
  }, []);

  const handleFileUpload = async (file: File) => {
    if (!name.trim()) {
      toast.error("Please enter your name");
      return;
    }
    if (!collegeName.trim()) {
      toast.error("Please enter your college name");
      return;
    }
    if (!selectedRole) {
      toast.error("Please select a role");
      return;
    }

    setIsParsing(true);
    try {
      // ML processing: Parse resume + Calculate ATS score in one call
      // Pass user-entered name for verification
      const data = await api.parseAndScoreResume(file, selectedRole, name.trim());
      
      console.log("[Frontend] Received data from backend:", data);
      
      // Backend has already verified name match and set display name
      // Show warning if names don't match
      console.log("[Frontend] Name verification results:", {
        name_match: data.name_match,
        name_warning: data.name_warning,
        display_name: data.name,
        extracted_name: data.extracted_name,
        user_entered: name.trim()
      });
      
      // Show warning prominently if names don't match
      if (data.name_warning) {
        // Force show warning - names don't match
        toast.error(data.name_warning, {
          duration: 20000, // Show warning for 20 seconds
          style: {
            backgroundColor: '#fee2e2',
            border: '2px solid #ef4444',
            color: '#991b1b',
            fontSize: '14px',
            fontWeight: '600',
          },
        });
        console.error("[Frontend] ⚠️ NAME MISMATCH WARNING TRIGGERED:", data.name_warning);
      } else if (data.name_match) {
        toast.success(`✅ Name verified: "${name.trim()}" matches the resume`, {
          duration: 4000,
        });
      }
      
      // Ensure name_warning is properly set if names don't match
      const hasWarning = data.name_warning && data.name_warning.trim();
      const isMatch = data.name_match === true;
      const extractedName = data.extracted_name || data.name || "";
      
      const updatedData = {
        ...data,
        name: data.name || "", // Display name (matched or extracted)
        extracted_name: extractedName, // Original extracted name
        email: data.email || "",
        phone: data.phone || "",
        skills: data.skills || [],
        experience: data.experience || "",
        education: data.education || [],
        collegeName: collegeName.trim(),
        selectedRole: selectedRole,
        ats_score: data.ats_score,
        matched_keywords: data.matched_keywords || [],
        ats_explanation: data.ats_explanation || "",
        job_title: data.job_title || "",
        name_match: isMatch, // Explicitly set boolean
        name_warning: hasWarning || null, // Ensure it's a string or null
        // Store user-entered name separately for reference
        userEnteredName: name.trim(),
      };
      
      // Double-check: if names are different and no match, force warning
      if (name.trim() && extractedName && 
          name.trim().toLowerCase() !== extractedName.toLowerCase() && 
          !isMatch && !hasWarning) {
        // Calculate if there's any similarity
        const userWords = new Set(name.trim().toLowerCase().split(/\s+/));
        const extractedWords = new Set(extractedName.toLowerCase().split(/\s+/));
        const commonWords = [...userWords].filter(w => extractedWords.has(w));
        const totalWords = new Set([...userWords, ...extractedWords]);
        const similarity = totalWords.size > 0 ? (commonWords.length / totalWords.size) * 100 : 0;
        
        if (similarity < 50) {
          updatedData.name_warning = `⚠️ WARNING: The name you entered ('${name.trim()}') does NOT match the name found in the resume ('${extractedName}'). This may not be your resume. Please upload the correct resume.`;
          updatedData.name_match = false;
          // Also show the toast again
          toast.error(updatedData.name_warning, {
            duration: 20000,
            style: {
              backgroundColor: '#fee2e2',
              border: '2px solid #ef4444',
              color: '#991b1b',
              fontSize: '14px',
              fontWeight: '600',
            },
          });
          console.warn("[Frontend] ⚠️ Forced warning due to name mismatch:", {
            entered: name.trim(),
            extracted: extractedName,
            similarity: `${similarity.toFixed(1)}%`
          });
        }
      }
      
      console.log("[Frontend] Updated data to display:", updatedData);
      console.log("[Frontend] Name match status:", data.name_match);
      console.log("[Frontend] Display name:", data.name);
      console.log("[Frontend] Extracted name:", data.extracted_name);
      
      setParsedData(updatedData);
      
      // Save to localStorage for navigation persistence
      localStorage.setItem('parsedResume', JSON.stringify(updatedData));
      
      toast.success("Resume processed and scored successfully!");
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Failed to process resume");
      console.error("Error processing resume:", error);
    } finally {
      setIsParsing(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-background">
      <Header />
      
      <main className="flex-1 container mx-auto px-6 py-8">
        <div className="max-w-7xl mx-auto space-y-8">
          {/* Page Title */}
          <div className="text-center">
            <h1 className="text-3xl font-bold text-foreground mb-2">
              Candidate Registration
            </h1>
            <p className="text-muted-foreground">
              Enter your details, select a role, and upload your resume to get started
            </p>
          </div>

          <div className="grid lg:grid-cols-2 gap-8">
            {/* Left Column: Form & Resume Upload */}
            <div className="space-y-6">
              {/* Personal Information Card */}
              <Card className="border-border">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <User className="h-5 w-5 text-primary" />
                    Personal Information
                  </CardTitle>
                  <CardDescription>
                    Please provide your basic information
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="name">Full Name *</Label>
                    <Input
                      id="name"
                      placeholder="Enter your full name"
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      disabled={isParsing}
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="college" className="flex items-center gap-2">
                      <GraduationCap className="h-4 w-4" />
                      College/University Name *
                    </Label>
                    <Input
                      id="college"
                      placeholder="Enter your college or university name"
                      value={collegeName}
                      onChange={(e) => setCollegeName(e.target.value)}
                      disabled={isParsing}
                    />
                  </div>
                </CardContent>
              </Card>

              {/* Role Selection Card */}
              <Card className="border-border">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Briefcase className="h-5 w-5 text-primary" />
                    Select Role *
                  </CardTitle>
                  <CardDescription>
                    Choose the position you are applying for
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <RadioGroup
                    value={selectedRole}
                    onValueChange={setSelectedRole}
                    disabled={isParsing}
                    className="space-y-3"
                  >
                    {ROLES.map((role) => (
                      <div key={role.value} className="flex items-center space-x-2">
                        <RadioGroupItem value={role.value} id={role.value} />
                        <Label
                          htmlFor={role.value}
                          className="font-normal cursor-pointer flex-1"
                        >
                          {role.label}
                        </Label>
                      </div>
                    ))}
                  </RadioGroup>
                </CardContent>
              </Card>

              {/* Resume Upload Card */}
              <Card className="border-border">
                <CardHeader>
                  <CardTitle>Resume Upload *</CardTitle>
                  <CardDescription>
                    Upload your resume in PDF format
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <ResumeUpload onFileUpload={handleFileUpload} isProcessing={isParsing} />
                </CardContent>
              </Card>
            </div>

            {/* Right Column: Parsed Details */}
            <div>
              <Card className="border-border sticky top-8">
                <CardHeader>
                  <CardTitle>Extracted Resume Information</CardTitle>
                  <CardDescription>
                    Skills and details extracted from your resume
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <ParsedDetails data={parsedData} />
                  
                  {parsedData && (
                    <div className="mt-6 pt-6 border-t border-border space-y-4">
                      {/* Show prominent warning if names don't match */}
                      {parsedData.name_warning && (
                        <div className="mb-4 p-4 bg-red-50 dark:bg-red-900/20 border-2 border-red-500/50 rounded-lg">
                          <div className="flex items-start gap-3">
                            <AlertTriangle className="h-5 w-5 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
                            <div className="flex-1">
                              <p className="text-sm font-semibold text-red-800 dark:text-red-300 mb-1">
                                ⚠️ Name Mismatch Detected
                              </p>
                              <p className="text-sm text-red-700 dark:text-red-400 break-words mb-2">
                                {parsedData.name_warning}
                              </p>
                              <p className="text-xs text-red-600 dark:text-red-500 font-medium">
                                ⚠️ Please upload the correct resume that belongs to you.
                              </p>
                            </div>
                          </div>
                        </div>
                      )}
                      
                      {/* Display user-entered information */}
                      <div className="space-y-2">
                        <div className="flex items-center gap-2 text-sm">
                          <GraduationCap className="h-4 w-4 text-primary" />
                          <span className="text-muted-foreground">College:</span>
                          <span className="font-medium text-foreground">{collegeName}</span>
                        </div>
                        <div className="flex items-center gap-2 text-sm">
                          <Briefcase className="h-4 w-4 text-primary" />
                          <span className="text-muted-foreground">Selected Role:</span>
                          <span className="font-medium text-foreground">
                            {ROLES.find(r => r.value === selectedRole)?.label || "Not selected"}
                          </span>
                        </div>
                      </div>

                      <Button 
                        onClick={() => {
                          const dataToStore = {
                            ...parsedData,
                            name: name.trim() || parsedData.name,
                            collegeName: collegeName.trim(),
                            selectedRole: selectedRole,
                          };
                          localStorage.setItem('parsedResume', JSON.stringify(dataToStore));
                          navigate('/ats-results', { state: { parsedData: dataToStore } });
                        }}
                        className="w-full"
                        size="lg"
                      >
                        View Detailed ATS Results
                        <ArrowRight className="ml-2 h-4 w-4" />
                      </Button>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default Index;
