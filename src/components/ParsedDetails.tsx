import { User, Mail, Code, Briefcase, FileCheck, Phone, CheckCircle2, AlertTriangle } from "lucide-react";

import { ParsedResume } from "@/lib/api";

interface ParsedDetailsProps {
  data: ParsedResume | null;
}

const ParsedDetails = ({ data }: ParsedDetailsProps) => {
  // Show name with verification status
  const nameDisplay = data?.name || "—";
  const nameMatch = data?.name_match;
  const nameWarning = data?.name_warning;
  
  console.log("[ParsedDetails] Rendering with:", {
    name: nameDisplay,
    name_match: nameMatch,
    name_warning: nameWarning
  });
  
  const details = [
    {
      icon: User,
      label: "Name",
      value: nameDisplay,
      verified: nameMatch === true, // Explicitly check for true
      warning: nameWarning || undefined, // Only show if warning exists
    },
    {
      icon: Mail,
      label: "Email",
      value: data?.email || "—",
    },
    {
      icon: Phone,
      label: "Phone",
      value: data?.phone || "—",
    },
    {
      icon: Code,
      label: "Skills",
      value: data?.skills && data.skills.length > 0 ? data.skills.join(", ") : "—",
    },
    {
      icon: Briefcase,
      label: "Experience",
      value: data?.experience || "—",
    },
  ];

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2 mb-6">
        <FileCheck className="w-5 h-5 text-primary" />
        <h3 className="text-lg font-semibold text-foreground">Parsed Resume Details</h3>
      </div>

      {!data ? (
        <div className="text-center py-12 px-4 bg-muted/50 rounded-lg border border-border">
          <p className="text-muted-foreground">
            Upload a resume to see parsed details here
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {details.map((detail) => (
            <div key={detail.label}>
              <div
                className="flex items-start gap-3 p-4 bg-card rounded-lg border border-border hover:border-primary/30 transition-colors"
              >
                <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-primary/10 flex-shrink-0">
                  <detail.icon className="w-5 h-5 text-primary" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <p className="text-sm font-medium text-muted-foreground">
                      {detail.label}
                    </p>
                    {detail.verified === true && (
                      <CheckCircle2 className="h-4 w-4 text-green-500 flex-shrink-0" title="Name verified" />
                    )}
                  </div>
                  <p className="text-sm text-foreground break-words">
                    {detail.value}
                  </p>
                </div>
              </div>
              {detail.warning && detail.warning.trim() && (
                <div className="mt-2 p-4 bg-red-50 dark:bg-red-900/20 border-2 border-red-500/50 rounded-lg">
                  <div className="flex items-start gap-3">
                    <AlertTriangle className="h-5 w-5 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
                    <div className="flex-1">
                      <p className="text-sm font-semibold text-red-800 dark:text-red-300 mb-1">
                        ⚠️ Name Mismatch Warning
                      </p>
                      <p className="text-sm text-red-700 dark:text-red-400 break-words">
                        {detail.warning}
                      </p>
                      <p className="text-xs text-red-600 dark:text-red-500 mt-2 font-medium">
                        Please verify that you have uploaded the correct resume.
                      </p>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default ParsedDetails;
