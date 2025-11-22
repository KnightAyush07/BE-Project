// In dev: Vite proxies /api to backend on 8001, so use relative URL
// In prod: Backend serves frontend, so use relative URL
const API_BASE_URL = import.meta.env.VITE_API_URL || '';

export interface ParsedResume {
  name: string; // Display name (matched or extracted)
  extracted_name?: string; // Original extracted name from resume (ML model)
  email: string;
  phone?: string;
  skills: string[];
  experience: string;
  education: string[];
  raw_text?: string;
  collegeName?: string;
  selectedRole?: string;
  ats_score?: number;
  matched_keywords?: string[];
  ats_explanation?: string;
  job_title?: string;
  userEnteredName?: string; // User-entered name (for registration only)
  name_match?: boolean; // Whether user-entered name matches extracted name
  name_warning?: string; // Warning message if names don't match
}

export interface ATSResult {
  ats_score: number;
  matched_keywords: string[];
  explanation: string;
  job_title?: string;
}

export interface Question {
  question: string;
  options: string[];
  correct_answer: string;
  explanation: string;
}

export interface QuestionGenerationResponse {
  questions: Question[];
  role: string;
}

export const api = {
  async parseAndScoreResume(file: File, role: string, userName?: string): Promise<ParsedResume> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('role', role);
    if (userName) {
      formData.append('user_name', userName);
    }

    try {
      const response = await fetch(`${API_BASE_URL}/api/resume/parse-and-score`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        let errorMessage = 'Failed to process resume';
        try {
          const error = await response.json();
          errorMessage = error.detail || error.message || errorMessage;
        } catch (e) {
          errorMessage = `Server error: ${response.status} ${response.statusText}`;
        }
        throw new Error(errorMessage);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      if (error instanceof TypeError && error.message.includes('fetch')) {
        throw new Error(`Cannot connect to backend server at ${API_BASE_URL}. Please ensure the backend is running.`);
      }
      throw error;
    }
  },

  // Removed calculateATSScore - ATS scoring is now done together with resume parsing

  async getJobDescription(role: string): Promise<any> {
    const response = await fetch(`${API_BASE_URL}/api/job-descriptions/${role}`);
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to get job description');
    }

    return response.json();
  },

  async generateQuestions(
    role: string,
    skills: string[],
    experience: string,
    numQuestions: number = 5
  ): Promise<QuestionGenerationResponse> {
    const response = await fetch(`${API_BASE_URL}/api/questions/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        role,
        skills,
        experience,
        num_questions: numQuestions,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to generate questions');
    }

    return response.json();
  },

  async healthCheck(): Promise<{ status: string }> {
    const response = await fetch(`${API_BASE_URL}/api/health`);
    return response.json();
  },
};

