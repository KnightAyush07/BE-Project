import { User, Mail, Code, Briefcase, FileCheck } from "lucide-react";

interface ParsedDetailsProps {
  data: {
    name: string;
    email: string;
    skills: string[];
    experience: string;
  } | null;
}

const ParsedDetails = ({ data }: ParsedDetailsProps) => {
  const details = [
    {
      icon: User,
      label: "Name",
      value: data?.name || "—",
    },
    {
      icon: Mail,
      label: "Email",
      value: data?.email || "—",
    },
    {
      icon: Code,
      label: "Skills",
      value: data?.skills.join(", ") || "—",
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
            <div
              key={detail.label}
              className="flex items-start gap-3 p-4 bg-card rounded-lg border border-border hover:border-primary/30 transition-colors"
            >
              <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-primary/10 flex-shrink-0">
                <detail.icon className="w-5 h-5 text-primary" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-muted-foreground mb-1">
                  {detail.label}
                </p>
                <p className="text-sm text-foreground break-words">
                  {detail.value}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default ParsedDetails;
