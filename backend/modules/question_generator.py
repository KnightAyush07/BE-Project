from typing import List, Dict
import os

class QuestionGenerator:
    """
    GenAI Question Generation Module using Gemini or LLaMA.
    Generates role-specific MCQ questions for online assessment.
    """
    
    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.use_gemini = self.gemini_api_key is not None
        
        # Try to initialize Gemini
        if self.use_gemini:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.gemini_api_key)
                self.model = genai.GenerativeModel('gemini-pro')
                print("Gemini model initialized successfully")
            except Exception as e:
                print(f"Warning: Could not initialize Gemini: {e}")
                self.use_gemini = False
                self.model = None
        else:
            self.model = None
            print("Gemini API key not found. Using template-based generation.")
    
    def generate_with_gemini(
        self, 
        role: str, 
        skills: List[str], 
        experience: str, 
        num_questions: int
    ) -> List[Dict]:
        """Generate questions using Google Gemini."""
        try:
            prompt = f"""Generate {num_questions} multiple-choice questions (MCQ) for a technical interview for the role: {role}.

Candidate Skills: {', '.join(skills)}
Experience: {experience}

For each question, provide:
1. Question text
2. 4 options (A, B, C, D)
3. Correct answer (A, B, C, or D)
4. Brief explanation

Format as JSON array with fields: question, options (array), correct_answer, explanation.

Focus on technical depth relevant to the role and skills mentioned."""

            response = self.model.generate_content(prompt)
            
            # Parse response (Gemini returns text, need to extract JSON)
            text = response.text
            
            # Try to extract JSON from response
            import json
            import re
            
            # Look for JSON array in the response
            json_match = re.search(r'\[.*\]', text, re.DOTALL)
            if json_match:
                questions = json.loads(json_match.group())
                return questions[:num_questions]
            else:
                # Fallback: parse manually
                return self._parse_gemini_response(text, num_questions)
                
        except Exception as e:
            print(f"Error generating with Gemini: {e}")
            return self.generate_template_based(role, skills, experience, num_questions)
    
    def _parse_gemini_response(self, text: str, num_questions: int) -> List[Dict]:
        """Parse Gemini text response into structured questions."""
        questions = []
        lines = text.split('\n')
        current_question = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect question
            if line.startswith(('Q', 'Question', '1.', '2.', '3.')) and '?' in line:
                if current_question:
                    questions.append(current_question)
                current_question = {
                    'question': line,
                    'options': [],
                    'correct_answer': 'A',
                    'explanation': ''
                }
            elif line.startswith(('A)', 'B)', 'C)', 'D)', 'A.', 'B.', 'C.', 'D.')):
                if current_question:
                    current_question['options'].append(line)
            elif 'correct' in line.lower() or 'answer' in line.lower():
                # Extract correct answer
                for char in ['A', 'B', 'C', 'D']:
                    if char in line:
                        if current_question:
                            current_question['correct_answer'] = char
                        break
        
        if current_question and len(current_question['options']) >= 2:
            questions.append(current_question)
        
        return questions[:num_questions] if questions else self.generate_template_based('', [], '', num_questions)
    
    def generate_template_based(
        self, 
        role: str, 
        skills: List[str], 
        experience: str, 
        num_questions: int
    ) -> List[Dict]:
        """Generate questions using templates (fallback when Gemini is not available)."""
        # Template questions based on common technical skills
        templates = {
            'python': [
                {
                    'question': 'What is the time complexity of list.append() in Python?',
                    'options': ['A) O(1)', 'B) O(n)', 'C) O(log n)', 'D) O(n²)'],
                    'correct_answer': 'A',
                    'explanation': 'List.append() has O(1) amortized time complexity.'
                },
                {
                    'question': 'What is the difference between list and tuple in Python?',
                    'options': [
                        'A) Lists are mutable, tuples are immutable',
                        'B) Tuples are mutable, lists are immutable',
                        'C) Both are mutable',
                        'D) Both are immutable'
                    ],
                    'correct_answer': 'A',
                    'explanation': 'Lists are mutable (can be modified), while tuples are immutable.'
                }
            ],
            'javascript': [
                {
                    'question': 'What is the output of: console.log(typeof null)?',
                    'options': ['A) null', 'B) undefined', 'C) object', 'D) boolean'],
                    'correct_answer': 'C',
                    'explanation': 'In JavaScript, typeof null returns "object" (this is a known bug).'
                },
                {
                    'question': 'What is a closure in JavaScript?',
                    'options': [
                        'A) A function that has access to variables in its outer scope',
                        'B) A way to close a function',
                        'C) A method to hide variables',
                        'D) A type of loop'
                    ],
                    'correct_answer': 'A',
                    'explanation': 'A closure is a function that has access to variables in its outer (enclosing) lexical scope.'
                }
            ],
            'machine learning': [
                {
                    'question': 'What is overfitting in machine learning?',
                    'options': [
                        'A) Model performs well on training but poorly on test data',
                        'B) Model performs poorly on both training and test data',
                        'C) Model performs well on both training and test data',
                        'D) Model is too simple'
                    ],
                    'correct_answer': 'A',
                    'explanation': 'Overfitting occurs when a model learns training data too well but fails to generalize.'
                },
                {
                    'question': 'What is the purpose of cross-validation?',
                    'options': [
                        'A) To test model on unseen data',
                        'B) To reduce overfitting',
                        'C) To increase model complexity',
                        'D) Both A and B'
                    ],
                    'correct_answer': 'D',
                    'explanation': 'Cross-validation helps test on unseen data and reduces overfitting.'
                }
            ],
            'react': [
                {
                    'question': 'What is the purpose of React hooks?',
                    'options': [
                        'A) To manage state and side effects in functional components',
                        'B) To replace class components',
                        'C) To improve performance',
                        'D) To handle routing'
                    ],
                    'correct_answer': 'A',
                    'explanation': 'React hooks allow functional components to use state and lifecycle features.'
                }
            ]
        }
        
        questions = []
        skills_lower = [s.lower() for s in skills]
        
        # Select questions based on skills
        for skill in skills_lower:
            if skill in templates and len(questions) < num_questions:
                questions.extend(templates[skill])
        
        # Fill remaining with general questions
        general_questions = [
            {
                'question': 'What is the difference between REST and GraphQL?',
                'options': [
                    'A) REST uses multiple endpoints, GraphQL uses a single endpoint',
                    'B) GraphQL uses multiple endpoints, REST uses a single endpoint',
                    'C) They are the same',
                    'D) REST is for databases, GraphQL is for APIs'
                ],
                'correct_answer': 'A',
                'explanation': 'REST typically uses multiple endpoints, while GraphQL uses a single endpoint with queries.'
            },
            {
                'question': 'What is the purpose of database indexing?',
                'options': [
                    'A) To speed up query performance',
                    'B) To store more data',
                    'C) To reduce database size',
                    'D) To encrypt data'
                ],
                'correct_answer': 'A',
                'explanation': 'Indexing improves query performance by creating a data structure for faster lookups.'
            }
        ]
        
        while len(questions) < num_questions:
            questions.extend(general_questions)
        
        return questions[:num_questions]
    
    def generate(
        self, 
        role: str, 
        skills: List[str], 
        experience: str, 
        num_questions: int = 5
    ) -> List[Dict]:
        """
        Main generation function.
        Uses Gemini if available, otherwise falls back to templates.
        """
        if self.use_gemini and self.model:
            try:
                return self.generate_with_gemini(role, skills, experience, num_questions)
            except Exception as e:
                print(f"Gemini generation failed, using templates: {e}")
                return self.generate_template_based(role, skills, experience, num_questions)
        else:
            return self.generate_template_based(role, skills, experience, num_questions)

