import re
import PyPDF2
import io
from typing import Dict, List, Optional
import spacy
from transformers import pipeline

# Try to import better PDF libraries for font handling
try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False
    pdfplumber = None

try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False
    fitz = None

class ResumeParser:
    """
    Resume Parsing Module using spaCy and BERT.
    Extracts skills, experience, education, and personal information.
    """
    
    def __init__(self):
        # Try to load larger spaCy model for better accuracy, fallback to small
        try:
            self.nlp = spacy.load("en_core_web_md")  # Medium model for better accuracy
            print("✅ Loaded spaCy medium model (en_core_web_md)")
        except OSError:
            try:
                self.nlp = spacy.load("en_core_web_sm")  # Fallback to small
                print("✅ Loaded spaCy small model (en_core_web_sm)")
            except OSError:
                print("⚠️  Warning: spaCy model not found. Install with: python -m spacy download en_core_web_sm")
                self.nlp = None
        
        # Initialize BERT-based NER pipeline with better model
        try:
            # Using a more accurate BERT model for NER
            self.ner_pipeline = pipeline(
                "ner",
                model="dbmdz/bert-large-cased-finetuned-conll03-english",  # Better accuracy
                aggregation_strategy="simple",
                device=-1  # Use CPU (set to 0 for GPU if available)
            )
            print("✅ Loaded BERT NER model (dbmdz/bert-large-cased-finetuned-conll03-english)")
        except Exception as e:
            try:
                # Fallback to original model
                self.ner_pipeline = pipeline(
                    "ner",
                    model="dslim/bert-base-NER",
                    aggregation_strategy="simple"
                )
                print("✅ Loaded BERT NER model (dslim/bert-base-NER)")
            except Exception as e2:
                print(f"⚠️  Warning: BERT NER model not available: {e2}")
                self.ner_pipeline = None
        
        # Expanded skills keywords based on dataset analysis (400 resumes analyzed)
        # Most common: Python (52.8%), Java (48.2%), Django (26.8%), React (26%), JavaScript (25%)
        self.skills_keywords = [
            # Programming Languages (most common first)
            "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "kotlin", "swift",
            "php", "ruby", "scala", "r", "matlab", "perl", "shell", "bash",
            # Web Technologies
            "react", "angular", "vue", "vue.js", "node.js", "nodejs", "express", "express.js",
            "next.js", "nuxt.js", "svelte", "html", "html5", "css", "css3", "sass", "less",
            "bootstrap", "tailwind", "tailwindcss", "jquery", "webpack", "babel", "redux", "vuex",
            # Backend Frameworks (Django and Flask are very common)
            "django", "flask", "fastapi", "spring boot", "spring", "laravel", "rails", "asp.net",
            "nest.js", "koa", "hapi", "gin", "echo", "aiohttp", "asyncio",
            # Databases
            "sql", "mysql", "postgresql", "mongodb", "redis", "cassandra", "elasticsearch",
            "oracle", "sqlite", "dynamodb", "neo4j", "firebase", "supabase",
            # Cloud & DevOps (AWS is very common - 22.8%)
            "aws", "amazon web services", "azure", "gcp", "google cloud", "docker", "kubernetes",
            "jenkins", "gitlab ci", "github actions", "terraform", "ansible", "chef", "puppet", "vagrant",
            # ML/AI (TensorFlow and scikit-learn are common)
            "machine learning", "deep learning", "tensorflow", "pytorch", "keras", "scikit-learn",
            "sklearn", "pandas", "numpy", "opencv", "nltk", "spacy", "transformers", "hugging face",
            # Big Data
            "spark", "hadoop", "kafka", "rabbitmq", "apache spark", "apache kafka",
            # Tools & Others
            "git", "svn", "mercurial", "jira", "confluence", "agile", "scrum", "kanban",
            "rest api", "restful api", "graphql", "soap", "microservices", "api", "ci/cd", "tdd", "bdd",
            # Mobile
            "ios", "android", "react native", "flutter", "swift", "kotlin", "xcode", "android studio",
            # Data Visualization
            "matplotlib", "seaborn", "tableau", "plotly", "d3.js"
        ]
    
    def extract_text_from_pdf(self, pdf_bytes: bytes) -> str:
        """
        Extract text from PDF file with support for all fonts.
        Tries multiple methods for best compatibility.
        """
        text = ""
        
        # Method 1: Try pdfplumber (best for font handling)
        if HAS_PDFPLUMBER:
            try:
                pdf_file = io.BytesIO(pdf_bytes)
                with pdfplumber.open(pdf_file) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                if text.strip():
                    return text.strip()
            except Exception as e:
                print(f"[INFO] pdfplumber extraction failed: {e}, trying next method...")
        
        # Method 2: Try PyMuPDF (good font support)
        if HAS_PYMUPDF:
            try:
                pdf_file = io.BytesIO(pdf_bytes)
                doc = fitz.open(stream=pdf_file, filetype="pdf")
                for page_num in range(len(doc)):
                    page = doc[page_num]
                    page_text = page.get_text()
                    if page_text:
                        text += page_text + "\n"
                doc.close()
                if text.strip():
                    return text.strip()
            except Exception as e:
                print(f"[INFO] PyMuPDF extraction failed: {e}, trying next method...")
        
        # Method 3: Fallback to PyPDF2
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            if text.strip():
                return text.strip()
        except Exception as e:
            print(f"[INFO] PyPDF2 extraction failed: {e}")
        
        if not text.strip():
            raise Exception("Could not extract text from PDF. The PDF might be image-based or corrupted.")
        
        return text.strip()
    
    def extract_email_from_hyperlinks(self, pdf_bytes: bytes) -> str:
        """Extract email addresses from PDF hyperlinks (mailto: links and clickable emails)."""
        emails = []
        
        # Method 1: Try pdfplumber for hyperlink extraction
        if HAS_PDFPLUMBER:
            try:
                pdf_file = io.BytesIO(pdf_bytes)
                with pdfplumber.open(pdf_file) as pdf:
                    for page in pdf.pages:
                        # Extract hyperlinks/annotations
                        try:
                            # Method 1: Try page.hyperlinks (if available)
                            if hasattr(page, 'hyperlinks'):
                                links = page.hyperlinks
                                for link in links:
                                    uri = link.get('uri', '') if isinstance(link, dict) else str(link)
                                    # Check for mailto: links
                                    if uri and uri.startswith('mailto:'):
                                        email = uri.replace('mailto:', '').strip()
                                        if email:
                                            emails.append(email)
                                    # Check if URI itself is an email
                                    elif uri and '@' in uri:
                                        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
                                        matches = re.findall(email_pattern, uri)
                                        emails.extend(matches)
                            
                            # Method 2: Try annotations (pdfplumber stores links in annotations)
                            if hasattr(page, 'annots'):
                                try:
                                    annots = page.annots
                                    if annots:
                                        for annot in annots:
                                            # Check for URI action
                                            if isinstance(annot, dict):
                                                uri = annot.get('uri', '') or annot.get('A', {}).get('URI', '')
                                                if uri:
                                                    if uri.startswith('mailto:'):
                                                        email = uri.replace('mailto:', '').strip()
                                                        if email:
                                                            emails.append(email)
                                                    elif '@' in uri:
                                                        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
                                                        matches = re.findall(email_pattern, uri)
                                                        emails.extend(matches)
                                except Exception as e:
                                    pass  # Annotations might not be available
                        except Exception as e:
                            print(f"[INFO] pdfplumber hyperlink extraction failed: {e}")
            except Exception as e:
                print(f"[INFO] pdfplumber hyperlink extraction error: {e}")
        
        # Method 2: Try PyMuPDF for hyperlink extraction
        if HAS_PYMUPDF and not emails:
            try:
                pdf_file = io.BytesIO(pdf_bytes)
                doc = fitz.open(stream=pdf_file, filetype="pdf")
                for page_num in range(len(doc)):
                    page = doc[page_num]
                    # Get links from page
                    try:
                        links = page.get_links()
                        for link in links:
                            uri = link.get('uri', '') if isinstance(link, dict) else ''
                            # Check for mailto: links
                            if uri.startswith('mailto:'):
                                email = uri.replace('mailto:', '').strip()
                                if email:
                                    emails.append(email)
                            # Check if URI itself is an email
                            elif '@' in uri:
                                email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
                                matches = re.findall(email_pattern, uri)
                                emails.extend(matches)
                    except Exception as e:
                        print(f"[INFO] PyMuPDF hyperlink extraction failed: {e}")
                doc.close()
            except Exception as e:
                print(f"[INFO] PyMuPDF hyperlink extraction error: {e}")
        
        # Return first valid email found
        if emails:
            # Remove duplicates and return first
            unique_emails = list(dict.fromkeys(emails))  # Preserves order
            return unique_emails[0]
        return ""
    
    def extract_email(self, text: str, pdf_bytes: bytes = None) -> str:
        """Extract email address from text and optionally from PDF hyperlinks."""
        # Clean text - remove extra whitespace and newlines that might break emails
        # Replace newlines and multiple spaces with single space
        cleaned_text = re.sub(r'\s+', ' ', text)
        
        # Multiple email patterns for better coverage
        email_patterns = [
            # Standard email pattern
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            # Email with spaces (common in PDFs) - capture and clean
            r'\b[A-Za-z0-9._%+\-\s]+@[A-Za-z0-9.\-\s]+\.[A-Z|a-z]{2,}\b',
            # Email that might be split (less common but possible)
            r'[A-Za-z0-9._%+-]+\s*@\s*[A-Za-z0-9.-]+\s*\.\s*[A-Z|a-z]{2,}',
        ]
        
        all_matches = []
        for pattern in email_patterns:
            matches = re.findall(pattern, cleaned_text, re.IGNORECASE)
            if matches:
                all_matches.extend(matches)
        
        # Clean and validate emails
        valid_emails = []
        for email in all_matches:
            # Remove spaces, newlines, and other whitespace
            email_cleaned = re.sub(r'\s+', '', email.strip())
            
            # Validate it's a proper email format
            if self._is_valid_email(email_cleaned):
                valid_emails.append(email_cleaned.lower())
        
        # Remove duplicates while preserving order
        seen = set()
        unique_emails = []
        for email in valid_emails:
            if email not in seen:
                seen.add(email)
                unique_emails.append(email)
        
        if unique_emails:
            # Prefer emails that look more professional (not test/example emails)
            for email in unique_emails:
                if not any(test_word in email.lower() for test_word in ['test', 'example', 'sample', 'dummy', 'fake']):
                    return email
            # If all are test emails, return the first one
            return unique_emails[0]
        
        # If no email in text, try extracting from hyperlinks
        if pdf_bytes:
            hyperlink_email = self.extract_email_from_hyperlinks(pdf_bytes)
            if hyperlink_email:
                print(f"[INFO] Found email in PDF hyperlink: {hyperlink_email}")
                return hyperlink_email.lower()
        
        return ""
    
    def _is_valid_email(self, email: str) -> bool:
        """Validate if an email address is properly formatted."""
        if not email or len(email) < 5:  # Minimum: a@b.co
            return False
        
        # Basic structure check
        if '@' not in email or '.' not in email:
            return False
        
        # Split into local and domain parts
        parts = email.split('@')
        if len(parts) != 2:
            return False
        
        local_part, domain_part = parts
        
        # Validate local part
        if not local_part or len(local_part) > 64:
            return False
        
        # Validate domain part
        if not domain_part or '.' not in domain_part:
            return False
        
        # Check domain has valid TLD (at least 2 characters)
        domain_parts = domain_part.split('.')
        if len(domain_parts) < 2:
            return False
        
        tld = domain_parts[-1]
        if len(tld) < 2 or not tld.isalpha():
            return False
        
        # Check for invalid characters
        invalid_chars = [' ', '\n', '\t', '\r', '<', '>', '(', ')', '[', ']', '{', '}', '|', '\\', '/']
        if any(char in email for char in invalid_chars):
            return False
        
        return True
    
    def extract_phone(self, text: str) -> str:
        """Extract phone number from text."""
        phone_patterns = [
            r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            r'\(\d{3}\)\s?\d{3}[-.]?\d{4}',
            r'\+\d{1,3}\s?\d{10}'
        ]
        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        return ""
    
    def extract_name(self, text: str) -> str:
        """
        Extract candidate name using NER.
        Only returns names that actually appear in the resume text.
        """
        if not text or len(text.strip()) < 10:
            return ""
        
        # Try BERT NER first (more accurate)
        if self.ner_pipeline:
            try:
                # Check first 1000 chars where name usually appears
                name_section = text[:1000]
                entities = self.ner_pipeline(name_section)
                
                # Look for PERSON entities
                for entity in entities:
                    if entity.get('entity_group') == 'PER' or entity.get('label') == 'PER':
                        name = entity.get('word', '').strip()
                        # Validate it's a reasonable name (2-50 chars, contains letters)
                        if 2 <= len(name) <= 50 and re.search(r'[A-Za-z]', name):
                            # Clean up the name (remove special tokens)
                            name = re.sub(r'^##', '', name)
                            name = re.sub(r'##$', '', name)
                            if name:
                                return name
            except Exception as e:
                print(f"[INFO] BERT NER name extraction failed: {e}")
        
        # Fallback to spaCy
        if self.nlp:
            try:
                # Check first 500 chars where name usually appears
                name_section = text[:500]
                doc = self.nlp(name_section)
                
                # Look for PERSON entities, prefer longer names (more likely to be real)
                person_entities = [ent for ent in doc.ents if ent.label_ == "PERSON"]
                if person_entities:
                    # Get the first/longest person entity
                    name_entity = max(person_entities, key=lambda x: len(x.text))
                    name = name_entity.text.strip()
                    # Validate it's a reasonable name
                    if 2 <= len(name) <= 50 and re.search(r'[A-Za-z]', name):
                        return name
            except Exception as e:
                print(f"[INFO] spaCy name extraction failed: {e}")
        
        # If no name found, return empty (don't generate fake names)
        return ""
    
    def extract_skills(self, text: str) -> List[str]:
        """Extract skills from resume text, excluding education section."""
        # First, identify and exclude education section
        text_without_education = self._remove_education_section(text)
        text_lower = text_without_education.lower()
        found_skills = []
        
        # Common skill introduction phrases from dataset analysis
        # "proficient in" (100%), "skilled in" (98%), "expertise in" (55%)
        skill_intro_phrases = [
            "proficient in", "skilled in", "expertise in", "experience with", "familiar with",
            "knowledge of", "working with", "using", "specialize in", "expert in"
        ]
        
        # Look for skills mentioned after these phrases (more reliable)
        for phrase in skill_intro_phrases:
            # Find text after these phrases
            pattern = re.compile(re.escape(phrase) + r'[:\s]+([^.,;]+)', re.IGNORECASE)
            matches = pattern.findall(text_without_education)
            for match in matches:
                # Extract potential skills from the match
                potential_skills = re.split(r'[,;]\s*', match)
                for skill_text in potential_skills:
                    skill_text = skill_text.strip()
                    # Check if any of our known skills are in this text
                    for known_skill in self.skills_keywords:
                        if known_skill.lower() in skill_text.lower():
                            found_skills.append(known_skill.title())
        
        # Education-related keywords that should be excluded from skills
        education_exclusion_keywords = [
            "bachelor", "master", "phd", "ph.d", "doctorate", "degree", "diploma",
            "university", "college", "institute", "school", "graduated", "graduation",
            "course", "courses", "curriculum", "gpa", "cgpa", "grade", "semester"
        ]
        
        # Check for common skills, but exclude if in education context
        for skill in self.skills_keywords:
            skill_lower = skill.lower()
            if skill_lower in text_lower:
                # Check if this skill mention is in an education context
                # Find all occurrences and check context
                pattern = re.compile(re.escape(skill_lower), re.IGNORECASE)
                matches = list(pattern.finditer(text_without_education))
                
                for match in matches:
                    # Check context around the match (50 chars before and after)
                    start = max(0, match.start() - 50)
                    end = min(len(text_without_education), match.end() + 50)
                    context = text_without_education[start:end].lower()
                    
                    # If context contains education keywords, skip this occurrence
                    if not any(edu_kw in context for edu_kw in education_exclusion_keywords):
                        found_skills.append(skill.title())
                        break  # Only add once per skill
        
        # Use BERT NER for additional skill extraction (only from non-education text)
        if self.ner_pipeline:
            try:
                # Use text without education section
                entities = self.ner_pipeline(text_without_education[:512])  # BERT limit
                # Filter for technical terms (can be enhanced)
                for entity in entities:
                    if entity['score'] > 0.7:
                        word = entity['word'].lower()
                        # Check if it's a skill keyword
                        if any(skill in word for skill in self.skills_keywords):
                            # Check context to avoid education mentions
                            entity_text = entity.get('word', '')
                            if entity_text:
                                # Find context in original text
                                idx = text_without_education.lower().find(word)
                                if idx != -1:
                                    start = max(0, idx - 30)
                                    end = min(len(text_without_education), idx + len(word) + 30)
                                    context = text_without_education[start:end].lower()
                                    # Only add if not in education context
                                    if not any(edu_kw in context for edu_kw in education_exclusion_keywords):
                                        found_skills.append(entity['word'])
            except:
                pass
        
        # Clean and validate skills
        cleaned_skills = []
        company_indicators = ["pvt", "ltd", "inc", "corp", "llc", "company", "technologies", "solutions", "systems"]
        
        for skill in found_skills:
            skill_lower = skill.lower().strip()
            
            # Skip empty or very short skills
            if len(skill_lower) < 2:
                continue
            
            # Skip if it looks like a company name
            if any(indicator in skill_lower for indicator in company_indicators):
                continue
            
            # Skip if it's just a single word that's too generic or invalid
            invalid_skills = ["inter", "development", "at", "and", "the", "a", "an", "or", "of", "in", "on"]
            if skill_lower in invalid_skills:
                continue
            
            # Skip if it contains "at" which suggests it's part of a sentence fragment
            if " at " in skill_lower or skill_lower.startswith("at "):
                continue
            
            # Skip if it's too long (likely not a skill name)
            if len(skill) > 40:
                continue
            
            # Normalize skill names
            skill_normalized = skill.title().strip()
            
            # Fix common variations
            skill_normalized = skill_normalized.replace("Rest Api", "REST API")
            skill_normalized = skill_normalized.replace("Node.Js", "Node.js")
            skill_normalized = skill_normalized.replace("Nodejs", "Node.js")
            skill_normalized = skill_normalized.replace("Javascript", "JavaScript")
            skill_normalized = skill_normalized.replace("Sql", "SQL")
            skill_normalized = skill_normalized.replace("Mongodb", "MongoDB")
            skill_normalized = skill_normalized.replace("Mysql", "MySQL")
            skill_normalized = skill_normalized.replace("Postgresql", "PostgreSQL")
            
            cleaned_skills.append(skill_normalized)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_skills = []
        for skill in cleaned_skills:
            if skill.lower() not in seen:
                seen.add(skill.lower())
                unique_skills.append(skill)
        
        return unique_skills
    
    def _remove_education_section(self, text: str) -> str:
        """Remove education section from text to avoid extracting education content as skills."""
        lines = text.split('\n')
        education_keywords = [
            "education", "academic", "qualification", "qualifications",
            "academic background", "educational background", "degrees", "certifications"
        ]
        
        in_education_section = False
        filtered_lines = []
        education_start_idx = None
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            
            # Check if we're entering education section
            matched_edu_keyword = None
            for keyword in education_keywords:
                if keyword in line_lower:
                    matched_edu_keyword = keyword
                    break
            
            if matched_edu_keyword:
                # Check if it's actually a section header (not just a word in a sentence)
                if (line_lower.startswith(matched_edu_keyword) or 
                    line_lower == matched_edu_keyword or
                    ':' in line or 
                    line.isupper() or
                    len(line.split()) <= 3):
                    in_education_section = True
                    education_start_idx = i
                    continue
            
            # Check if we're leaving education section
            if in_education_section:
                # Look for other section headers
                section_keywords = ["experience", "work", "employment", "skills", "projects", 
                                  "certifications", "awards", "achievements", "publications", 
                                  "references", "summary", "objective"]
                
                # Check if this line is a new section header
                if any(kw in line_lower for kw in section_keywords):
                    # Check if it's actually a section header
                    if (line_lower.startswith(tuple(section_keywords)) or 
                        ':' in line or 
                        line.isupper() or
                        len(line.split()) <= 3):
                        # Don't include this line if it's clearly a new section
                        if not re.search(r'\d{4}', line):  # Not a date line
                            in_education_section = False
                            # Include this line as it's the start of a new section
                            filtered_lines.append(line)
                            continue
                
                # Skip lines in education section
                continue
            
            # Include lines not in education section
            filtered_lines.append(line)
        
        # Join filtered lines back
        return '\n'.join(filtered_lines)
    
    def extract_experience(self, text: str) -> str:
        """Extract work experience information with structured parsing."""
        # Extract structured experience data
        experience_data = self._extract_structured_experience(text)
        
        # Build formatted experience string
        parts = []
        
        # Current job - only show company name and duration
        if experience_data.get('current_job'):
            current = experience_data['current_job']
            company = current.get('company', '').strip()
            
            # Only add if we have a valid company name
            if company and len(company) > 2 and company.lower() not in ['skills', 'achievements', 'projects', 'education']:
                job_str = company
                if current.get('duration'):
                    job_str += f" ({current['duration']})"
                elif current.get('start_date'):
                    # Format start date as duration
                    job_str += f" (Since {current['start_date']})"
                elif current.get('date_range'):
                    job_str += f" ({current['date_range']})"
                parts.append(job_str)
        
        # Previous jobs - only show company name and duration
        if experience_data.get('previous_jobs'):
            for job in experience_data['previous_jobs'][:3]:  # Show max 3
                company = job.get('company', '').strip()
                
                # Only add if we have a valid company name
                if company and len(company) > 2 and company.lower() not in ['skills', 'achievements', 'projects', 'education']:
                    job_str = company
                    if job.get('duration'):
                        job_str += f" ({job['duration']})"
                    elif job.get('date_range'):
                        job_str += f" ({job['date_range']})"
                    parts.append(job_str)
        
        # Internships - only show company name and duration
        if experience_data.get('internships'):
            for internship in experience_data['internships']:
                company = internship.get('company', '').strip()
                
                # Only add if we have a valid company name
                if company and len(company) > 2 and company.lower() not in ['skills', 'achievements', 'projects', 'education']:
                    intern_str = company
                    if internship.get('duration'):
                        intern_str += f" ({internship['duration']})"
                    elif internship.get('date_range'):
                        intern_str += f" ({internship['date_range']})"
                    else:
                        intern_str += " (Completed)"
                    parts.append(intern_str)
        
        # Total experience
        if experience_data.get('total_experience'):
            parts.append(f"Total Experience: {experience_data['total_experience']}")
        
        if parts:
            return " | ".join(parts)
        
        # Fallback to old method if no structured data, but validate it
        fallback_result = self._extract_experience_fallback(text)
        # Only return fallback if it's not empty and doesn't look like garbage
        if fallback_result and fallback_result != "Experience information not found":
            # Check if it contains invalid patterns
            if not any(invalid in fallback_result.lower() for invalid in [' at skills', ' at achievements', ' at projects', ', and ensured']):
                return fallback_result
        
        # If no valid experience found, return a clean message
        return "Experience information not found"
    
    def _extract_structured_experience(self, text: str) -> Dict:
        """Extract structured experience data: current job, previous jobs, internships."""
        from datetime import datetime
        import calendar
        
        result = {
            'current_job': None,
            'previous_jobs': [],
            'internships': [],
            'total_experience': None
        }
        
        lines = text.split('\n')
        # Experience keywords - based on dataset analysis (97.6% have experience section)
        experience_keywords = [
            "experience", "work history", "employment", "professional experience",
            "career", "work experience", "employment history", "work", "work experience",
            "professional background", "employment background"
        ]
        internship_keywords = ["internship", "internships", "intern", "training", "trainee"]
        
        in_experience = False
        in_internship = False
        all_jobs = []
        all_internships = []
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if not line:
                i += 1
                continue
                
            line_lower = line.lower()
            
            # Detect section headers (more flexible matching)
            matched_keyword = None
            for keyword in experience_keywords:
                if keyword in line_lower:
                    matched_keyword = keyword
                    break
            
            if matched_keyword:
                # Check if it's actually a section header (not just a word in a sentence)
                if (line_lower.startswith(matched_keyword) or 
                    line_lower == matched_keyword or 
                    ':' in line or 
                    line.isupper() or
                    len(line.split()) <= 3):
                    in_experience = True
                    in_internship = False
                    i += 1
                    continue
            
            # Check for internship keywords
            matched_intern_keyword = None
            for keyword in internship_keywords:
                if keyword in line_lower:
                    matched_intern_keyword = keyword
                    break
            
            if matched_intern_keyword:
                if (line_lower.startswith(matched_intern_keyword) or 
                    line_lower == matched_intern_keyword or 
                    ':' in line or 
                    line.isupper() or
                    len(line.split()) <= 3):
                    in_internship = True
                    in_experience = False
                    i += 1
                    continue
            
            # Check if leaving section (more strict)
            if (in_experience or in_internship):
                # Only break if we hit a clear section header
                section_keywords = ["education", "skills", "projects", "certifications", "awards", "achievements", "references"]
                matched_section_kw = None
                for kw in section_keywords:
                    if kw in line_lower:
                        matched_section_kw = kw
                        break
                
                if matched_section_kw:
                    # Check if it's actually a section header
                    if (line_lower.startswith(matched_section_kw) or line_lower == matched_section_kw or ':' in line or line.isupper()):
                        if not re.search(r'\d{4}', line):
                            in_experience = False
                            in_internship = False
                            i += 1
                            continue
            
            # Extract job/internship entry
            if in_experience or in_internship:
                job_data = self._extract_job_entry(lines, i)
                if job_data and (job_data.get('title') or job_data.get('company')):
                    if in_internship or 'intern' in line_lower or 'internship' in line_lower:
                        all_internships.append(job_data)
                    else:
                        all_jobs.append(job_data)
                    # Skip lines we've processed
                    if job_data.get('lines_consumed', 0) > 0:
                        i += job_data['lines_consumed'] - 1
            
            i += 1
        
        # Identify current job (has "Present" or most recent)
        current_date = datetime.now()
        for job in all_jobs:
            if job.get('is_current', False) or 'present' in job.get('end_date', '').lower():
                result['current_job'] = job
                break
        
        # If no current job found, use most recent
        if not result['current_job'] and all_jobs:
            # Sort by end date (most recent first)
            sorted_jobs = sorted(all_jobs, key=lambda x: self._get_date_value(x.get('end_date', '')), reverse=True)
            if sorted_jobs:
                most_recent = sorted_jobs[0]
                # Check if it's likely current (within last 2 years or no end date)
                if self._is_likely_current(most_recent):
                    result['current_job'] = most_recent
                    all_jobs.remove(most_recent)
        
        # Previous jobs
        result['previous_jobs'] = [j for j in all_jobs if j != result['current_job']]
        result['internships'] = all_internships
        
        # Calculate total experience
        total_months = self._calculate_total_experience(all_jobs + all_internships)
        if total_months > 0:
            years = total_months // 12
            months = total_months % 12
            if years > 0 and months > 0:
                result['total_experience'] = f"{years} years {months} months"
            elif years > 0:
                result['total_experience'] = f"{years} years"
            else:
                result['total_experience'] = f"{months} months"
        
        return result
    
    def _extract_job_entry(self, lines: List[str], start_idx: int) -> Dict:
        """Extract a single job/internship entry from lines."""
        from datetime import datetime
        import calendar
        
        job_data = {
            'title': '',
            'company': '',
            'start_date': '',
            'end_date': '',
            'duration': '',
            'date_range': '',
            'is_current': False,
            'lines_consumed': 0
        }
        
        # Look ahead up to 8 lines for job info (more lines for better extraction)
        relevant_lines = []
        for i in range(start_idx, min(start_idx + 8, len(lines))):
            line = lines[i].strip()
            if line:
                relevant_lines.append(line)
            # Stop if we hit another section
            if i > start_idx and any(kw in line.lower() for kw in 
                ["education", "skills", "projects", "certifications", "awards"]):
                # But continue if this line has dates (might be part of current entry)
                if not re.search(r'\d{4}', line):
                    break
        
        if not relevant_lines:
            return None
        
        # Extract title - improved patterns
        title_patterns = [
            # Job title at start of line
            r'^([A-Z][A-Za-z\s]{3,50}(?:Engineer|Developer|Manager|Analyst|Specialist|Architect|Designer|Consultant|Intern|Trainee|Associate|Lead|Senior|Junior|Executive|Director|Coordinator|Assistant))',
            # Title followed by "at" or "@"
            r'^([A-Z][A-Za-z\s]{3,50})\s+(?:at|@|in)\s+',
            # Title followed by dash or separator
            r'^([A-Z][A-Za-z\s]{3,50})\s*[-–—]',
            # Title in all caps (common in resumes)
            r'^([A-Z]{2,}(?:\s+[A-Z]{2,}){0,3})\s+(?:at|@|in|[-–—])',
        ]
        
        for line in relevant_lines[:3]:  # Check first 3 lines
            for pattern in title_patterns:
                match = re.search(pattern, line)
                if match:
                    potential_title = match.group(1).strip()
                    # Validate it's not just a company name or date
                    if (len(potential_title) >= 3 and 
                        not re.match(r'^\d{4}', potential_title) and
                        not potential_title.isdigit()):
                        job_data['title'] = potential_title
                        break
            if job_data['title']:
                break
        
        # Extract company (usually after "at" or "@" or on next line)
        company_patterns = [
            r'(?:at|@|in)\s+([A-Z][A-Za-z0-9\s&.,]{2,40})',
            r'^([A-Z][A-Za-z0-9\s&.,]{2,40})$'
        ]
        
        for line in relevant_lines:
            for pattern in company_patterns:
                match = re.search(pattern, line)
                if match:
                    company = match.group(1).strip()
                    # Skip if it looks like a date or title
                    if not re.match(r'^\d{4}', company) and len(company) > 2:
                        job_data['company'] = company
                        break
            if job_data['company']:
                break
        
        # Extract date range
        date_info = self._extract_date_info_from_lines(relevant_lines)
        if date_info:
            job_data.update(date_info)
        
        # Mark as current if end date is "Present"
        if 'present' in job_data.get('end_date', '').lower() or job_data.get('is_current', False):
            job_data['is_current'] = True
        
        # Validate extracted data - be more strict
        title = job_data['title'].strip()
        company = job_data['company'].strip()
        
        # Invalid titles/companies to reject
        invalid_entries = ['skills', 'achievements', 'projects', 'education', 'certifications', 
                          'awards', 'references', 'summary', 'objective', 'at', 'and', 'the']
        
        # Must have at least a valid title (not empty, not just section names)
        if not title or len(title) < 3 or title.lower() in invalid_entries:
            # If no valid title, check if company is valid and could be a title
            if company and len(company) > 3 and company.lower() not in invalid_entries:
                # This might be a case where company name is on first line
                # But we still need a title, so skip this entry
                return None
            else:
                return None
        
        # Clean up title - remove common fragments
        if title.lower().startswith('at '):
            title = title[3:].strip()
        if title.lower().endswith(' at'):
            title = title[:-3].strip()
        
        # Clean up company - remove common fragments
        if company.lower().startswith('at '):
            company = company[3:].strip()
        if company.lower().endswith(' at'):
            company = company[:-3].strip()
        
        # Reject if title looks like it's just a fragment
        if ', and' in title.lower() or ' and ensured' in title.lower() or title.lower().endswith(' and'):
            return None
        
        # Reject if company looks like a fragment
        if ', and' in company.lower() or ' and ensured' in company.lower() or company.lower().endswith(' and'):
            return None
        
        job_data['title'] = title
        job_data['company'] = company
        job_data['lines_consumed'] = len(relevant_lines)
        
        return job_data
    
    def _extract_date_info_from_lines(self, lines: List[str]) -> Dict:
        """Extract date information from lines."""
        from datetime import datetime
        import calendar
        
        date_info = {}
        month_names = {name.lower(): i for i, name in enumerate(calendar.month_abbr[1:], 1)}
        month_names.update({name.lower(): i for i, name in enumerate(calendar.month_name[1:], 1)})
        current_date = datetime.now()
        
        # Combine lines for pattern matching
        combined = ' '.join(lines)
        
        # Patterns for date ranges
        patterns = [
            # "Jan 2020 - Present"
            (r'([A-Za-z]+)\s+(\d{4})\s*[-–—]\s*(?:Present|Current|Now)', 'month_year_present'),
            # "Jan 2020 - Dec 2022"
            (r'([A-Za-z]+)\s+(\d{4})\s*[-–—]\s*([A-Za-z]+)\s+(\d{4})', 'month_year_range'),
            # "2020 - Present"
            (r'(\d{4})\s*[-–—]\s*(?:Present|Current|Now)', 'year_present'),
            # "2020 - 2023"
            (r'(\d{4})\s*[-–—]\s*(\d{4})', 'year_range'),
            # "01/2020 - 12/2022"
            (r'(\d{1,2})[/-](\d{4})\s*[-–—]\s*(\d{1,2})[/-](\d{4})', 'month_year_slash_range'),
            # "01/2020 - Present"
            (r'(\d{1,2})[/-](\d{4})\s*[-–—]\s*(?:Present|Current|Now)', 'month_year_slash_present'),
        ]
        
        for pattern, pattern_type in patterns:
            match = re.search(pattern, combined, re.IGNORECASE)
            if match:
                groups = match.groups()
                
                if pattern_type == 'month_year_present':
                    month_name = groups[0].lower()
                    year = int(groups[1])
                    if month_name in month_names:
                        date_info['start_date'] = f"{calendar.month_name[month_names[month_name]]} {year}"
                        date_info['end_date'] = "Present"
                        date_info['is_current'] = True
                        # Calculate duration
                        months = (current_date.year - year) * 12 + (current_date.month - month_names[month_name])
                        if months > 0:
                            years = months // 12
                            months_remain = months % 12
                            if years > 0 and months_remain > 0:
                                date_info['duration'] = f"{years}y {months_remain}m"
                            elif years > 0:
                                date_info['duration'] = f"{years} years"
                            else:
                                date_info['duration'] = f"{months} months"
                
                elif pattern_type == 'month_year_range':
                    start_month = month_names.get(groups[0].lower(), 1)
                    start_year = int(groups[1])
                    end_month = month_names.get(groups[2].lower(), 12)
                    end_year = int(groups[3])
                    date_info['start_date'] = f"{calendar.month_name[start_month]} {start_year}"
                    date_info['end_date'] = f"{calendar.month_name[end_month]} {end_year}"
                    date_info['date_range'] = f"{calendar.month_abbr[start_month]} {start_year} - {calendar.month_abbr[end_month]} {end_year}"
                    # Calculate duration
                    months = (end_year - start_year) * 12 + (end_month - start_month)
                    if months > 0:
                        years = months // 12
                        months_remain = months % 12
                        if years > 0 and months_remain > 0:
                            date_info['duration'] = f"{years}y {months_remain}m"
                        elif years > 0:
                            date_info['duration'] = f"{years} years"
                        else:
                            date_info['duration'] = f"{months} months"
                
                elif pattern_type == 'year_present':
                    year = int(groups[0])
                    date_info['start_date'] = str(year)
                    date_info['end_date'] = "Present"
                    date_info['is_current'] = True
                    months = (current_date.year - year) * 12
                    if months > 0:
                        years = months // 12
                        date_info['duration'] = f"{years} years"
                
                elif pattern_type == 'year_range':
                    start_year = int(groups[0])
                    end_year = int(groups[1])
                    date_info['start_date'] = str(start_year)
                    date_info['end_date'] = str(end_year)
                    date_info['date_range'] = f"{start_year} - {end_year}"
                    years = end_year - start_year
                    if years > 0:
                        date_info['duration'] = f"{years} years"
                
                elif pattern_type in ['month_year_slash_range', 'month_year_slash_present']:
                    start_month = int(groups[0])
                    start_year = int(groups[1])
                    if pattern_type == 'month_year_slash_present':
                        date_info['start_date'] = f"{start_month}/{start_year}"
                        date_info['end_date'] = "Present"
                        date_info['is_current'] = True
                        months = (current_date.year - start_year) * 12 + (current_date.month - start_month)
                        if months > 0:
                            years = months // 12
                            months_remain = months % 12
                            if years > 0 and months_remain > 0:
                                date_info['duration'] = f"{years}y {months_remain}m"
                            elif years > 0:
                                date_info['duration'] = f"{years} years"
                    else:
                        end_month = int(groups[2])
                        end_year = int(groups[3])
                        date_info['start_date'] = f"{start_month}/{start_year}"
                        date_info['end_date'] = f"{end_month}/{end_year}"
                        date_info['date_range'] = f"{start_month}/{start_year} - {end_month}/{end_year}"
                        months = (end_year - start_year) * 12 + (end_month - start_month)
                        if months > 0:
                            years = months // 12
                            months_remain = months % 12
                            if years > 0 and months_remain > 0:
                                date_info['duration'] = f"{years}y {months_remain}m"
                            elif years > 0:
                                date_info['duration'] = f"{years} years"
                
                break
        
        return date_info
    
    def _get_date_value(self, date_str: str) -> int:
        """Convert date string to comparable integer value."""
        if not date_str or 'present' in date_str.lower():
            return 999999  # Present is most recent
        match = re.search(r'(\d{4})', date_str)
        if match:
            return int(match.group(1))
        return 0
    
    def _is_likely_current(self, job: Dict) -> bool:
        """Check if job is likely current position."""
        from datetime import datetime
        current_year = datetime.now().year
        
        end_date = job.get('end_date', '')
        if 'present' in end_date.lower():
            return True
        
        # Check if end date is recent (within 2 years) or missing
        year_match = re.search(r'(\d{4})', end_date)
        if year_match:
            end_year = int(year_match.group(1))
            return end_year >= current_year - 2
        else:
            # No end date, might be current
            return True
    
    def _calculate_total_experience(self, jobs: List[Dict]) -> int:
        """Calculate total experience in months from job list."""
        from datetime import datetime
        import calendar
        
        periods = []
        current_date = datetime.now()
        month_names = {name.lower(): i for i, name in enumerate(calendar.month_abbr[1:], 1)}
        month_names.update({name.lower(): i for i, name in enumerate(calendar.month_name[1:], 1)})
        
        for job in jobs:
            start_date = job.get('start_date', '')
            end_date = job.get('end_date', '')
            
            if not start_date:
                continue
            
            # Extract start year and month
            start_year = start_month = None
            if '/' in start_date:
                parts = start_date.split('/')
                if len(parts) == 2:
                    start_month = int(parts[0])
                    start_year = int(parts[1])
            else:
                # Try to extract from text
                year_match = re.search(r'(\d{4})', start_date)
                if year_match:
                    start_year = int(year_match.group(1))
                    month_match = re.search(r'([A-Za-z]+)', start_date)
                    if month_match:
                        month_name = month_match.group(1).lower()
                        if month_name in month_names:
                            start_month = month_names[month_name]
                    else:
                        start_month = 1
            
            if not start_year:
                continue
            
            # Extract end year and month
            end_year = end_month = None
            if 'present' in end_date.lower():
                end_year = current_date.year
                end_month = current_date.month
            elif end_date:
                if '/' in end_date:
                    parts = end_date.split('/')
                    if len(parts) == 2:
                        end_month = int(parts[0])
                        end_year = int(parts[1])
                else:
                    year_match = re.search(r'(\d{4})', end_date)
                    if year_match:
                        end_year = int(year_match.group(1))
                        month_match = re.search(r'([A-Za-z]+)', end_date)
                        if month_match:
                            month_name = month_match.group(1).lower()
                            if month_name in month_names:
                                end_month = month_names[month_name]
                        else:
                            end_month = 12
                    else:
                        end_year = current_date.year
                        end_month = current_date.month
            
            if start_year and end_year:
                start_total = start_year * 12 + (start_month or 1)
                end_total = end_year * 12 + (end_month or 12)
                if end_total > start_total:
                    periods.append((start_total, end_total))
        
        # Merge overlapping periods
        if not periods:
            return 0
        
        periods.sort(key=lambda x: x[0])
        merged = [periods[0]]
        for current in periods[1:]:
            last = merged[-1]
            if current[0] <= last[1]:
                merged[-1] = (last[0], max(last[1], current[1]))
            else:
                merged.append(current)
        
        return sum(end - start for start, end in merged)
    
    def _extract_experience_fallback(self, text: str) -> str:
        """Fallback method for experience extraction - improved based on dataset analysis."""
        # Try to find explicit experience statements (based on dataset patterns)
        experience_patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',  # "5 years of experience"
            r'experience[:\s]+(\d+)\+?\s*years?',  # "experience: 5 years"
            r'over\s+(\d+)\s*years',  # "over 5 years"
            r'(\d+)\s*years?\s*in',  # "5 years in"
            r'(\d+)\s*plus\s*years',  # "5 plus years"
            r'(\d+)\+?\s*years?\s*of\s+professional',  # "5 years of professional"
            r'(\d+)\+?\s*years?\s*background',  # "5 years background"
        ]
        
        for pattern in experience_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                years = matches[0] if isinstance(matches[0], str) else str(matches[0])
                return f"{years} years of experience"
        
        # Calculate from dates
        total_months = self._calculate_experience_from_dates(text)
        if total_months > 0:
            years = total_months // 12
            months = total_months % 12
            if years > 0 and months > 0:
                return f"{years} years {months} months of experience"
            elif years > 0:
                return f"{years} years of experience"
            else:
                return f"{months} months of experience"
        
        return "Experience information not found"
    
    def _calculate_experience_from_dates(self, text: str) -> int:
        """Calculate total experience in months from date ranges in resume."""
        from datetime import datetime
        import calendar
        
        # Date patterns: "Jan 2020 - Present", "2020-2023", "01/2020 - 12/2022", etc.
        date_patterns = [
            # "Jan 2020 - Present" or "January 2020 - Present"
            r'([A-Za-z]+)\s+(\d{4})\s*[-–—]\s*(?:Present|Current|Now)',
            # "Jan 2020 - Dec 2022"
            r'([A-Za-z]+)\s+(\d{4})\s*[-–—]\s*([A-Za-z]+)\s+(\d{4})',
            # "2020 - Present"
            r'(\d{4})\s*[-–—]\s*(?:Present|Current|Now)',
            # "2020 - 2023"
            r'(\d{4})\s*[-–—]\s*(\d{4})',
            # "01/2020 - 12/2022" or "1/2020 - 12/2022"
            r'(\d{1,2})[/-](\d{4})\s*[-–—]\s*(\d{1,2})[/-](\d{4})',
            # "01/2020 - Present"
            r'(\d{1,2})[/-](\d{4})\s*[-–—]\s*(?:Present|Current|Now)',
        ]
        
        periods = []  # Store all date periods
        month_names = {name.lower(): i for i, name in enumerate(calendar.month_abbr[1:], 1)}
        month_names.update({name.lower(): i for i, name in enumerate(calendar.month_name[1:], 1)})
        
        current_date = datetime.now()
        
        for pattern in date_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    groups = match.groups()
                    start_month = 1
                    end_month = 12
                    
                    if len(groups) == 2:
                        # "2020 - Present" or "2020 - 2023"
                        if groups[0].isdigit() and groups[1].isdigit():
                            start_year = int(groups[0])
                            end_year = int(groups[1])
                        elif groups[0].isdigit():
                            # "2020 - Present"
                            start_year = int(groups[0])
                            end_year = current_date.year
                            end_month = current_date.month
                        else:
                            continue
                    elif len(groups) == 4:
                        # "Jan 2020 - Dec 2022" or "01/2020 - 12/2022"
                        if groups[0].lower() in month_names:
                            # Month name format
                            start_month = month_names[groups[0].lower()]
                            start_year = int(groups[1])
                            end_month = month_names[groups[2].lower()]
                            end_year = int(groups[3])
                        elif groups[0].isdigit():
                            # Numeric format
                            start_month = int(groups[0])
                            start_year = int(groups[1])
                            end_month = int(groups[2])
                            end_year = int(groups[3])
                        else:
                            continue
                    else:
                        continue
                    
                    # Validate dates
                    if start_year < 1950 or start_year > current_date.year:
                        continue
                    if end_year < start_year or end_year > current_date.year + 1:
                        continue
                    if start_month < 1 or start_month > 12 or end_month < 1 or end_month > 12:
                        continue
                    
                    # Calculate months
                    start_total = start_year * 12 + start_month
                    end_total = end_year * 12 + end_month
                    months = end_total - start_total
                    
                    if months > 0 and months < 600:  # Sanity check (50 years max)
                        periods.append((start_total, end_total))
                        
                except (ValueError, KeyError):
                    continue
        
        # Merge overlapping periods to avoid double-counting
        if not periods:
            return 0
        
        # Sort by start date
        periods.sort(key=lambda x: x[0])
        
        # Merge overlapping periods
        merged = [periods[0]]
        for current in periods[1:]:
            last = merged[-1]
            # If current period overlaps or is adjacent to last period
            if current[0] <= last[1]:
                # Merge periods
                merged[-1] = (last[0], max(last[1], current[1]))
            else:
                # Add new period
                merged.append(current)
        
        # Calculate total months
        total_months = sum(end - start for start, end in merged)
        return total_months
    
    def _extract_experience_section(self, text: str) -> str:
        """Extract experience information from experience/work history/internship sections."""
        lines = text.split('\n')
        experience_keywords = [
            "experience", "work history", "employment", "professional experience", 
            "career", "work experience", "employment history",
            "internship", "internships", "intern", "training"
        ]
        
        in_experience_section = False
        in_internship_section = False
        experience_lines = []
        job_titles = []
        all_date_ranges = []
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            original_line = line.strip()
            
            # Check if we're entering experience section
            if any(keyword in line_lower for keyword in experience_keywords):
                if "intern" in line_lower:
                    in_internship_section = True
                else:
                    in_experience_section = True
                continue
            
            # Check if we're leaving experience section
            if in_experience_section or in_internship_section:
                if any(keyword in line_lower for keyword in ["education", "skills", "projects", "certifications", "awards", "achievements", "publications"]):
                    # Don't break immediately, check if this line has dates
                    if not re.search(r'\d{4}', original_line):
                        break
                
                # Extract date ranges from this line
                date_ranges = self._extract_date_ranges_from_line(original_line)
                if date_ranges:
                    all_date_ranges.extend(date_ranges)
                
                # Look for job titles
                title_patterns = [
                    r'^(?:Senior|Junior|Lead|Principal|Associate|Intern|Trainee)?\s*([A-Z][A-Za-z\s]{3,40}(?:Engineer|Developer|Manager|Analyst|Specialist|Architect|Designer|Consultant|Intern|Trainee|Associate))',
                    r'([A-Z][A-Za-z\s]{3,40})\s+(?:at|@|in)\s+[A-Z]',
                    r'^([A-Z][A-Za-z\s]{3,40})\s+[-–—]',  # Title followed by dash
                ]
                
                for pattern in title_patterns:
                    match = re.search(pattern, original_line)
                    if match:
                        title = match.group(1).strip()
                        if len(title) > 3 and len(title) < 50 and not title.isdigit():
                            job_titles.append(title)
                            break
                
                if original_line:
                    experience_lines.append(original_line)
        
        # Calculate total experience from all date ranges found
        if all_date_ranges:
            total_months = self._merge_and_calculate_months(all_date_ranges)
            if total_months > 0:
                years = total_months // 12
                months = total_months % 12
                if years > 0 and months > 0:
                    return f"{years} years {months} months of experience"
                elif years > 0:
                    return f"{years} years of experience"
                else:
                    return f"{months} months of experience"
        
        # If we found job titles, create summary
        if job_titles:
            unique_titles = list(dict.fromkeys(job_titles[:3]))
            if len(unique_titles) == 1:
                return f"Experience as {unique_titles[0]}"
            else:
                return f"Experience in roles: {', '.join(unique_titles)}"
        
        # If we found experience section but no dates/titles, try to extract years
        if experience_lines:
            year_pattern = r'(\d+)\+?\s*(?:years?|yrs?|months?)'
            for line in experience_lines[:15]:
                match = re.search(year_pattern, line, re.IGNORECASE)
                if match:
                    years = match.group(1)
                    return f"{years} years of experience"
            
            return "Professional experience found"
        
        return ""
    
    def _extract_date_ranges_from_line(self, line: str) -> list:
        """Extract date ranges from a single line."""
        from datetime import datetime
        import calendar
        
        date_ranges = []
        month_names = {name.lower(): i for i, name in enumerate(calendar.month_abbr[1:], 1)}
        month_names.update({name.lower(): i for i, name in enumerate(calendar.month_name[1:], 1)})
        current_date = datetime.now()
        
        # Patterns for date ranges
        patterns = [
            # "Jan 2020 - Present" or "January 2020 - Current"
            (r'([A-Za-z]+)\s+(\d{4})\s*[-–—]\s*(?:Present|Current|Now)', 2, True),
            # "Jan 2020 - Dec 2022"
            (r'([A-Za-z]+)\s+(\d{4})\s*[-–—]\s*([A-Za-z]+)\s+(\d{4})', 4, False),
            # "2020 - Present"
            (r'(\d{4})\s*[-–—]\s*(?:Present|Current|Now)', 1, True),
            # "2020 - 2023"
            (r'(\d{4})\s*[-–—]\s*(\d{4})', 2, False),
            # "01/2020 - 12/2022"
            (r'(\d{1,2})[/-](\d{4})\s*[-–—]\s*(\d{1,2})[/-](\d{4})', 4, False),
            # "01/2020 - Present"
            (r'(\d{1,2})[/-](\d{4})\s*[-–—]\s*(?:Present|Current|Now)', 2, True),
        ]
        
        for pattern, group_count, is_present in patterns:
            matches = re.finditer(pattern, line, re.IGNORECASE)
            for match in matches:
                try:
                    groups = match.groups()
                    start_month = 1
                    end_month = 12
                    
                    if group_count == 1 and is_present:
                        # "2020 - Present"
                        start_year = int(groups[0])
                        end_year = current_date.year
                        end_month = current_date.month
                    elif group_count == 2 and is_present:
                        # "01/2020 - Present" or "Jan 2020 - Present"
                        if groups[0].lower() in month_names:
                            start_month = month_names[groups[0].lower()]
                            start_year = int(groups[1])
                        elif groups[0].isdigit():
                            start_month = int(groups[0])
                            start_year = int(groups[1])
                        else:
                            continue
                        end_year = current_date.year
                        end_month = current_date.month
                    elif group_count == 2 and not is_present:
                        # "2020 - 2023"
                        start_year = int(groups[0])
                        end_year = int(groups[1])
                    elif group_count == 4 and not is_present:
                        # "Jan 2020 - Dec 2022" or "01/2020 - 12/2022"
                        if groups[0].lower() in month_names:
                            start_month = month_names[groups[0].lower()]
                            start_year = int(groups[1])
                            end_month = month_names[groups[2].lower()]
                            end_year = int(groups[3])
                        elif groups[0].isdigit():
                            start_month = int(groups[0])
                            start_year = int(groups[1])
                            end_month = int(groups[2])
                            end_year = int(groups[3])
                        else:
                            continue
                    else:
                        continue
                    
                    # Validate dates
                    if start_year < 1950 or start_year > current_date.year:
                        continue
                    if end_year < start_year or end_year > current_date.year + 1:
                        continue
                    if start_month < 1 or start_month > 12 or end_month < 1 or end_month > 12:
                        continue
                    
                    start_total = start_year * 12 + start_month
                    end_total = end_year * 12 + end_month
                    months = end_total - start_total
                    
                    if months > 0 and months < 600:  # Sanity check
                        date_ranges.append((start_total, end_total))
                        
                except (ValueError, KeyError, IndexError):
                    continue
        
        return date_ranges
    
    def _merge_and_calculate_months(self, date_ranges: list) -> int:
        """Merge overlapping date ranges and calculate total months."""
        if not date_ranges:
            return 0
        
        # Sort by start date
        date_ranges.sort(key=lambda x: x[0])
        
        # Merge overlapping periods
        merged = [date_ranges[0]]
        for current in date_ranges[1:]:
            last = merged[-1]
            # If current period overlaps or is adjacent to last period
            if current[0] <= last[1]:
                # Merge periods
                merged[-1] = (last[0], max(last[1], current[1]))
            else:
                # Add new period
                merged.append(current)
        
        # Calculate total months
        total_months = sum(end - start for start, end in merged)
        return total_months
    
    def extract_education(self, text: str) -> List[str]:
        """Extract education information - improved based on dataset analysis (99% have education section)."""
        education = []
        education_keywords = [
            "bachelor", "master", "phd", "ph.d", "doctorate", "degree", "diploma", 
            "university", "college", "institute", "school", "graduated", "graduation",
            "bachelor's", "master's", "doctorate", "associate", "certification"
        ]
        
        # Look for education section (very common - 99% of resumes have it)
        lines = text.split('\n')
        in_education_section = False
        education_start_idx = None
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            
            # Check if we're entering education section
            education_section_keywords = ["education", "academic", "qualification", "qualifications", 
                                         "academic background", "educational background"]
            
            matched_edu_keyword = None
            for keyword in education_section_keywords:
                if keyword in line_lower:
                    matched_edu_keyword = keyword
                    break
            
            if matched_edu_keyword:
                # Check if it's actually a section header
                if (line_lower.startswith(matched_edu_keyword) or 
                    line_lower == matched_edu_keyword or
                    ':' in line or 
                    line.isupper() or
                    len(line.split()) <= 3):
                    in_education_section = True
                    education_start_idx = i
                    continue
            
            # Check if we're leaving education section
            if in_education_section:
                # Look for other section headers
                section_keywords = ["experience", "work", "employment", "skills", "projects", 
                                  "certifications", "awards", "achievements", "publications", 
                                  "references", "summary", "objective", "highlights", "accomplishments"]
                
                # Check if this line is a new section header
                if any(kw in line_lower for kw in section_keywords):
                    # Check if it's actually a section header
                    if (line_lower.startswith(tuple(section_keywords)) or 
                        ':' in line or 
                        line.isupper() or
                        len(line.split()) <= 3):
                        # Don't include this line if it's clearly a new section
                        if not re.search(r'\d{4}', line):  # Not a date line
                            in_education_section = False
                            break
                
                # Extract education information
                if any(keyword in line_lower for keyword in education_keywords):
                    # Clean and add the line
                    cleaned_line = line.strip()
                    if cleaned_line and len(cleaned_line) > 5:  # Filter out very short lines
                        education.append(cleaned_line)
                # Continue collecting until we hit another section or empty line
                elif line.strip() == "" and education and len(education) >= 2:
                    # If we have at least 2 education entries and hit empty line, might be done
                    break
        
        # If we found education entries, return them
        if education:
            # Remove duplicates while preserving order
            seen = set()
            unique_education = []
            for edu in education:
                edu_lower = edu.lower()
                if edu_lower not in seen and len(edu) > 5:
                    seen.add(edu_lower)
                    unique_education.append(edu)
            return unique_education[:5]  # Return max 5 education entries
        
        return ["Education information not found"]
    
    def parse(self, pdf_bytes: bytes, filename: str) -> Dict:
        """
        Main parsing function.
        Uses ML model (LangChain orchestrated) for feature extraction.
        Returns structured data with name, email, skills, experience, and education.
        """
        try:
            # Try to use ML model first (if available)
            try:
                from modules.ml_resume_extractor import MLResumeExtractor
                ml_extractor = MLResumeExtractor()
                print("[INFO] Using ML model (LangChain + spaCy + BERT) for extraction")
                ml_result = ml_extractor.extract_all_features(pdf_bytes, filename)
                
                # ML model already does comprehensive extraction, use its results
                # Only fallback to standard extraction if ML results are empty
                text = self.extract_text_from_pdf(pdf_bytes)  # Keep for fallback
                
                # Use ML results as primary source
                parsed_data = {
                    "name": ml_result.get("name", "") or self.extract_name(text) or "",
                    "email": ml_result.get("email", "") or self.extract_email(text, pdf_bytes),
                    "phone": ml_result.get("phone", "") or self.extract_phone(text),
                    "skills": ml_result.get("skills", []) or self.extract_skills(text),
                    "experience": ml_result.get("experience", "") or self.extract_experience(text),
                    "education": ml_result.get("education", []) or self.extract_education(text),
                    "raw_text": text[:1000],
                    "ml_metadata": ml_result.get("ml_metadata", {})
                }
                
                # Ensure we have valid data
                if not parsed_data.get("name") and not parsed_data.get("email"):
                    print("[INFO] ML extraction may have missed some fields, enhancing with standard extraction...")
                    # Enhance with standard extraction for missing fields
                    if not parsed_data.get("name"):
                        parsed_data["name"] = self.extract_name(text) or ""
                    if not parsed_data.get("email"):
                        parsed_data["email"] = self.extract_email(text, pdf_bytes)
                    if not parsed_data.get("phone"):
                        parsed_data["phone"] = self.extract_phone(text)
                    if not parsed_data.get("skills"):
                        parsed_data["skills"] = self.extract_skills(text)
                    if not parsed_data.get("experience") or parsed_data["experience"] == "Experience information not found":
                        parsed_data["experience"] = self.extract_experience(text)
                    if not parsed_data.get("education") or (len(parsed_data.get("education", [])) == 1 and "not found" in str(parsed_data.get("education", [""])[0]).lower()):
                        parsed_data["education"] = self.extract_education(text)
                
                print(f"[INFO] ML extraction complete: Name={bool(parsed_data.get('name'))}, Email={bool(parsed_data.get('email'))}, Skills={len(parsed_data.get('skills', []))}")
                
                return parsed_data
            except ImportError:
                print("[INFO] ML model not available, using standard extraction")
            except Exception as ml_error:
                print(f"[INFO] ML model extraction failed: {ml_error}, using standard extraction")
            
            # Fallback to standard extraction
            text = self.extract_text_from_pdf(pdf_bytes)
            
            if not text or len(text.strip()) < 50:
                raise Exception("Could not extract sufficient text from PDF")
            
            # Extract name - only use what's actually in the resume
            extracted_name = self.extract_name(text)
            
            # Only use filename as fallback if it looks like a real name (not random characters)
            filename_fallback = filename.replace('.pdf', '').replace('_', ' ').strip()
            # Check if filename looks like a name (has spaces or is reasonable length)
            if not extracted_name and len(filename_fallback) > 0 and len(filename_fallback) <= 50:
                # Only use if it has at least one space (likely a name) or is short
                if ' ' in filename_fallback or len(filename_fallback.split()) <= 3:
                    extracted_name = filename_fallback.title()
            
            parsed_data = {
                "name": extracted_name or "",  # Empty string if nothing found (no fake names)
                "email": self.extract_email(text, pdf_bytes),  # Also check hyperlinks
                "phone": self.extract_phone(text),
                "skills": self.extract_skills(text),
                "experience": self.extract_experience(text),
                "education": self.extract_education(text),
                "raw_text": text[:1000]  # First 1000 chars for reference
            }
            
            return parsed_data
        except Exception as e:
            raise Exception(f"Error parsing resume: {str(e)}")
