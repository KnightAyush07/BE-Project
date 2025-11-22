"""
ML Model for Resume Feature Extraction using LangChain Orchestration
Uses spaCy and BERT models for comprehensive feature extraction
"""

import re
import io
from typing import Dict, List, Optional, Any
import spacy
from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
import torch
try:
    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    HAS_LANGCHAIN = True
except ImportError:
    try:
        from langchain.schema import Document
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        HAS_LANGCHAIN = True
    except ImportError:
        HAS_LANGCHAIN = False
        Document = None
        RecursiveCharacterTextSplitter = None
import json

# Try to import better PDF libraries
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

try:
    import PyPDF2
    HAS_PYPDF2 = True
except ImportError:
    HAS_PYPDF2 = False
    PyPDF2 = None


class MLResumeExtractor:
    """
    ML Model for Resume Feature Extraction using LangChain orchestration.
    Combines spaCy and BERT models for comprehensive feature extraction.
    """
    
    def __init__(self):
        """Initialize ML models for resume extraction."""
        print("[ML] Initializing ML Resume Extractor...")
        
        # Initialize spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
            print("[ML] ✅ spaCy model loaded (en_core_web_sm)")
        except OSError:
            try:
                self.nlp = spacy.load("en_core_web_md")
                print("[ML] ✅ spaCy model loaded (en_core_web_md)")
            except OSError:
                print("[ML] ⚠️  spaCy model not found. Install with: python -m spacy download en_core_web_sm")
                self.nlp = None
        
        # Initialize BERT NER model
        try:
            self.bert_tokenizer = AutoTokenizer.from_pretrained("dslim/bert-base-NER")
            self.bert_model = AutoModelForTokenClassification.from_pretrained("dslim/bert-base-NER")
            self.bert_ner_pipeline = pipeline(
                "ner",
                model=self.bert_model,
                tokenizer=self.bert_tokenizer,
                aggregation_strategy="simple",
                device=-1  # Use CPU (set to 0 for GPU)
            )
            print("[ML] ✅ BERT NER model loaded (dslim/bert-base-NER)")
        except Exception as e:
            print(f"[ML] ⚠️  BERT NER model not available: {e}")
            try:
                # Fallback to pipeline
                self.bert_ner_pipeline = pipeline(
                    "ner",
                    model="dslim/bert-base-NER",
                    aggregation_strategy="simple"
                )
                print("[ML] ✅ BERT NER model loaded via pipeline")
            except Exception as e2:
                print(f"[ML] ⚠️  BERT NER fallback failed: {e2}")
                self.bert_ner_pipeline = None
        
        # Initialize text splitter for LangChain (if available)
        if HAS_LANGCHAIN and RecursiveCharacterTextSplitter:
            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=512,
                chunk_overlap=50,
                length_function=len,
            )
        else:
            self.text_splitter = None
            print("[ML] ⚠️  LangChain not available, using simple text splitting")
        
        # Skills keywords based on dataset analysis (400 resumes)
        # Most common: Python (52.8%), Java (48.2%), Django (26.8%), React (26%), JavaScript (25%)
        self.skills_keywords = [
            # Programming Languages (most common first)
            "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
            "kotlin", "swift", "php", "ruby", "scala", "r", "matlab", "perl", "shell", "bash",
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
        
        print("[ML] ✅ ML Resume Extractor initialized successfully")
    
    def extract_text_from_pdf(self, pdf_bytes: bytes) -> str:
        """Extract text from PDF with multiple fallback methods."""
        text = ""
        
        # Method 1: pdfplumber (best for font handling)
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
                print(f"[ML] pdfplumber extraction failed: {e}")
        
        # Method 2: PyMuPDF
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
                print(f"[ML] PyMuPDF extraction failed: {e}")
        
        # Method 3: PyPDF2
        if HAS_PYPDF2:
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
                print(f"[ML] PyPDF2 extraction failed: {e}")
        
        if not text.strip():
            raise Exception("Could not extract text from PDF")
        
        return text.strip()
    
    def extract_features_with_spacy(self, text: str) -> Dict[str, Any]:
        """Extract features using spaCy NER model."""
        if not self.nlp:
            return {}
        
        features = {
            "entities": [],
            "persons": [],
            "organizations": [],
            "locations": [],
            "dates": [],
            "emails": [],
            "phones": []
        }
        
        try:
            # Process text with spaCy
            doc = self.nlp(text)
            
            # Extract named entities
            for ent in doc.ents:
                entity_data = {
                    "text": ent.text,
                    "label": ent.label_,
                    "start": ent.start_char,
                    "end": ent.end_char
                }
                features["entities"].append(entity_data)
                
                # Categorize entities
                if ent.label_ == "PERSON":
                    features["persons"].append(ent.text)
                elif ent.label_ == "ORG":
                    features["organizations"].append(ent.text)
                elif ent.label_ == "GPE" or ent.label_ == "LOC":
                    features["locations"].append(ent.text)
                elif ent.label_ == "DATE":
                    features["dates"].append(ent.text)
            
            # Extract emails
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, text)
            features["emails"] = list(set(emails))
            
            # Extract phone numbers
            phone_patterns = [
                r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
                r'\(\d{3}\)\s?\d{3}[-.]?\d{4}',
                r'\+\d{1,3}\s?\d{10}'
            ]
            for pattern in phone_patterns:
                phones = re.findall(pattern, text)
                if phones:
                    features["phones"] = list(set(phones))
                    break
            
        except Exception as e:
            print(f"[ML] spaCy extraction error: {e}")
        
        return features
    
    def extract_features_with_bert(self, text: str) -> Dict[str, Any]:
        """Extract features using BERT NER model."""
        if not self.bert_ner_pipeline:
            return {}
        
        features = {
            "bert_entities": [],
            "persons": [],
            "organizations": [],
            "locations": [],
            "misc": []
        }
        
        try:
            # BERT has token limit, so split text if needed
            max_length = 512
            text_chunks = [text[i:i+max_length] for i in range(0, len(text), max_length)]
            
            all_entities = []
            for chunk in text_chunks:
                try:
                    entities = self.bert_ner_pipeline(chunk)
                    if isinstance(entities, list):
                        all_entities.extend(entities)
                except Exception as e:
                    print(f"[ML] BERT chunk processing error: {e}")
                    continue
            
            # Process BERT entities
            for entity in all_entities:
                if isinstance(entity, dict):
                    entity_data = {
                        "word": entity.get("word", ""),
                        "score": entity.get("score", 0.0),
                        "entity": entity.get("entity_group", entity.get("label", "")),
                        "start": entity.get("start", 0),
                        "end": entity.get("end", 0)
                    }
                    features["bert_entities"].append(entity_data)
                    
                    # Categorize by entity type
                    entity_type = entity.get("entity_group", entity.get("label", "")).upper()
                    word = entity.get("word", "").strip()
                    
                    if entity_type == "PER" and word:
                        features["persons"].append(word)
                    elif entity_type == "ORG" and word:
                        features["organizations"].append(word)
                    elif entity_type == "LOC" and word:
                        features["locations"].append(word)
                    elif word:
                        features["misc"].append(word)
            
            # Remove duplicates
            features["persons"] = list(set(features["persons"]))
            features["organizations"] = list(set(features["organizations"]))
            features["locations"] = list(set(features["locations"]))
            
        except Exception as e:
            print(f"[ML] BERT extraction error: {e}")
        
        return features
    
    def extract_skills_ml(self, text: str) -> List[str]:
        """Extract skills using ML-based approach, excluding education section."""
        # Remove education section first
        text_without_education = self._remove_education_section_ml(text)
        found_skills = []
        text_lower = text_without_education.lower()
        
        # Education-related keywords that should be excluded from skills
        education_exclusion_keywords = [
            "bachelor", "master", "phd", "ph.d", "doctorate", "degree", "diploma",
            "university", "college", "institute", "school", "graduated", "graduation",
            "course", "courses", "curriculum", "gpa", "cgpa", "grade", "semester"
        ]
        
        # Direct keyword matching with context checking
        for skill in self.skills_keywords:
            skill_lower = skill.lower()
            if skill_lower in text_lower:
                # Check context to avoid education mentions
                pattern = re.compile(re.escape(skill_lower), re.IGNORECASE)
                matches = list(pattern.finditer(text_without_education))
                
                for match in matches:
                    # Check context around the match
                    start = max(0, match.start() - 50)
                    end = min(len(text_without_education), match.end() + 50)
                    context = text_without_education[start:end].lower()
                    
                    # Skip if in education context
                    if not any(edu_kw in context for edu_kw in education_exclusion_keywords):
                        found_skills.append(skill.title())
                        break  # Only add once per skill
        
        # Use spaCy for additional skill extraction (only from non-education text)
        if self.nlp:
            try:
                doc = self.nlp(text_without_education[:2000])  # Process first 2000 chars
                # Look for technical terms (nouns that match skill patterns)
                for token in doc:
                    if (token.pos_ == "NOUN" and 
                        len(token.text) > 3 and 
                        token.text.lower() in [s.lower() for s in self.skills_keywords]):
                        # Check context
                        token_idx = token.idx
                        start = max(0, token_idx - 30)
                        end = min(len(text_without_education), token_idx + len(token.text) + 30)
                        context = text_without_education[start:end].lower()
                        
                        if not any(edu_kw in context for edu_kw in education_exclusion_keywords):
                            found_skills.append(token.text.title())
            except Exception as e:
                print(f"[ML] spaCy skill extraction error: {e}")
        
        # Use BERT for technical term extraction (only from non-education text)
        if self.bert_ner_pipeline:
            try:
                # Extract technical terms using BERT
                entities = self.bert_ner_pipeline(text_without_education[:512])
                for entity in entities:
                    if isinstance(entity, dict):
                        word = entity.get("word", "").lower()
                        if any(skill in word for skill in self.skills_keywords):
                            # Check context
                            entity_word = entity.get("word", "")
                            if entity_word:
                                idx = text_without_education.lower().find(word)
                                if idx != -1:
                                    start = max(0, idx - 30)
                                    end = min(len(text_without_education), idx + len(word) + 30)
                                    context = text_without_education[start:end].lower()
                                    
                                    if not any(edu_kw in context for edu_kw in education_exclusion_keywords):
                                        found_skills.append(entity.get("word", "").title())
            except Exception as e:
                print(f"[ML] BERT skill extraction error: {e}")
        
        # Clean and validate skills (same as resume_parser)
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
    
    def _remove_education_section_ml(self, text: str) -> str:
        """Remove education section from text to avoid extracting education content as skills."""
        lines = text.split('\n')
        education_keywords = [
            "education", "academic", "qualification", "qualifications",
            "academic background", "educational background", "degrees", "certifications"
        ]
        
        in_education_section = False
        filtered_lines = []
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            
            # Check if we're entering education section
            if any(keyword in line_lower for keyword in education_keywords):
                # Check if it's actually a section header
                if (line_lower.startswith(tuple(education_keywords)) or 
                    ':' in line or 
                    line.isupper() or
                    len(line.split()) <= 3):
                    in_education_section = True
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
    
    def extract_experience_ml(self, text: str) -> Dict[str, Any]:
        """Extract experience information using ML models."""
        experience_data = {
            "total_years": 0,
            "current_job": None,
            "previous_jobs": [],
            "internships": [],
            "date_ranges": []
        }
        
        # Use spaCy for date extraction
        if self.nlp:
            try:
                doc = self.nlp(text)
                dates = []
                for ent in doc.ents:
                    if ent.label_ == "DATE":
                        dates.append(ent.text)
                
                # Extract years from dates
                years = []
                for date in dates:
                    year_matches = re.findall(r'\b(19|20)\d{2}\b', date)
                    if year_matches:
                        years.extend([int(match) for match in year_matches])
                
                if years:
                    current_year = 2024
                    min_year = min(years)
                    max_year = max(years)
                    experience_data["total_years"] = max(0, current_year - min_year)
                    experience_data["date_ranges"] = dates[:10]  # Store first 10 dates
            except Exception as e:
                print(f"[ML] spaCy experience extraction error: {e}")
        
        # Extract job titles using BERT
        if self.bert_ner_pipeline:
            try:
                # Look for job title patterns
                job_title_patterns = [
                    r'(?:Senior|Junior|Lead|Principal|Associate)?\s*([A-Z][A-Za-z\s]+(?:Engineer|Developer|Manager|Analyst|Specialist|Architect|Designer|Consultant))',
                    r'([A-Z][A-Za-z\s]+)\s+(?:at|@|in)\s+[A-Z]',
                ]
                
                for pattern in job_title_patterns:
                    matches = re.finditer(pattern, text)
                    for match in matches:
                        title = match.group(1).strip()
                        if len(title) > 3 and len(title) < 50:
                            if not experience_data["current_job"]:
                                experience_data["current_job"] = {"title": title}
                            elif title not in [j.get("title", "") for j in experience_data["previous_jobs"]]:
                                experience_data["previous_jobs"].append({"title": title})
            except Exception as e:
                print(f"[ML] BERT job title extraction error: {e}")
        
        return experience_data
    
    def extract_education_ml(self, text: str) -> List[str]:
        """Extract education information using ML models."""
        education = []
        
        # Use spaCy for education extraction
        if self.nlp:
            try:
                doc = self.nlp(text)
                education_keywords = ["bachelor", "master", "phd", "degree", "university", "college", "diploma"]
                
                # Find sentences with education keywords
                for sent in doc.sents:
                    sent_text = sent.text.lower()
                    if any(keyword in sent_text for keyword in education_keywords):
                        # Extract degree and institution
                        degree_match = re.search(r'(bachelor|master|phd|ph\.d|doctorate|diploma)', sent_text, re.IGNORECASE)
                        if degree_match:
                            education.append(sent.text.strip())
            except Exception as e:
                print(f"[ML] spaCy education extraction error: {e}")
        
        return list(set(education))
    
    def extract_all_features(self, pdf_bytes: bytes, filename: str = "") -> Dict[str, Any]:
        """
        Main ML extraction function using LangChain orchestration.
        Combines spaCy and BERT models for comprehensive feature extraction.
        """
        print(f"[ML] Starting ML feature extraction for: {filename}")
        
        # Step 1: Extract text from PDF
        text = self.extract_text_from_pdf(pdf_bytes)
        print(f"[ML] Extracted {len(text)} characters from PDF")
        
        if not text or len(text.strip()) < 50:
            raise Exception("Could not extract sufficient text from PDF")
        
        # Step 2: Create LangChain Document (if available)
        chunks = []
        if HAS_LANGCHAIN and Document and self.text_splitter:
            document = Document(page_content=text, metadata={"filename": filename})
            # Step 3: Split text into chunks for processing
            chunks = self.text_splitter.split_documents([document])
            print(f"[ML] Split text into {len(chunks)} chunks using LangChain")
        else:
            # Simple text splitting fallback
            chunk_size = 512
            chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
            print(f"[ML] Split text into {len(chunks)} chunks (simple splitting)")
        
        # Step 4: Extract features using spaCy (process full text for better accuracy)
        print("[ML] Extracting features with spaCy...")
        spacy_features = self.extract_features_with_spacy(text)
        
        # Step 5: Extract features using BERT (process chunks for better coverage)
        print("[ML] Extracting features with BERT...")
        bert_features = self.extract_features_with_bert(text)
        
        # Step 6: Extract skills using ML (comprehensive extraction)
        print("[ML] Extracting skills with ML...")
        skills = self.extract_skills_ml(text)
        print(f"[ML] Found {len(skills)} skills")
        
        # Step 7: Extract experience using enhanced ML + structured parsing
        print("[ML] Extracting experience with ML...")
        experience_ml = self.extract_experience_ml(text)
        # Use structured experience extraction from resume_parser for better results
        structured_experience = self._extract_structured_experience_enhanced(text)
        if structured_experience:
            experience_ml.update(structured_experience)
        
        # Step 8: Extract education using ML
        print("[ML] Extracting education with ML...")
        education = self.extract_education_ml(text)
        print(f"[ML] Found {len(education)} education entries")
        
        # Step 9: Extract name (improved logic - prefer BERT, then spaCy, then first line)
        candidate_name = self._extract_name_enhanced(text, spacy_features, bert_features, filename)
        
        # Step 10: Extract email and phone
        emails = spacy_features.get("emails", [])
        phones = spacy_features.get("phones", [])
        
        # Step 11: Merge organizations (companies, universities)
        organizations = list(set(
            bert_features.get("organizations", []) + 
            spacy_features.get("organizations", [])
        ))
        
        # Step 12: Format experience string
        experience_str = self._format_experience_enhanced(experience_ml, structured_experience)
        
        # Step 13: Build final structured output
        result = {
            "name": candidate_name,
            "email": emails[0] if emails else "",
            "phone": phones[0] if phones else "",
            "skills": skills if skills else [],
            "experience": experience_str,
            "experience_structured": experience_ml,
            "education": education if education else ["Education information not found"],
            "organizations": organizations[:10],  # Top 10 organizations
            "locations": list(set(
                bert_features.get("locations", []) + 
                spacy_features.get("locations", [])
            ))[:10],
            "raw_text": text[:1000],  # First 1000 chars for reference
            "ml_metadata": {
                "spacy_entities_count": len(spacy_features.get("entities", [])),
                "bert_entities_count": len(bert_features.get("bert_entities", [])),
                "text_length": len(text),
                "chunks_processed": len(chunks),
                "skills_count": len(skills),
                "education_count": len(education)
            }
        }
        
        print(f"[ML] ✅ Feature extraction complete!")
        print(f"[ML]    Name: {candidate_name[:50] if candidate_name else 'Not found'}")
        print(f"[ML]    Email: {emails[0] if emails else 'Not found'}")
        print(f"[ML]    Skills: {len(skills)}")
        print(f"[ML]    Education: {len(education)}")
        
        return result
    
    def _extract_name_enhanced(self, text: str, spacy_features: Dict, bert_features: Dict, filename: str) -> str:
        """Enhanced name extraction using multiple methods."""
        # Method 1: BERT entities (most accurate)
        bert_persons = bert_features.get("persons", [])
        if bert_persons:
            # Filter out common false positives and take the longest/most likely name
            valid_names = [p for p in bert_persons if len(p.split()) >= 2 and len(p) > 3]
            if valid_names:
                # Usually the first person entity is the candidate name
                return valid_names[0].strip()
        
        # Method 2: spaCy entities
        spacy_persons = spacy_features.get("persons", [])
        if spacy_persons:
            valid_names = [p for p in spacy_persons if len(p.split()) >= 2 and len(p) > 3]
            if valid_names:
                # Check first few lines where name usually appears
                first_lines = text[:500].split('\n')
                for line in first_lines[:5]:
                    for name in valid_names:
                        if name in line:
                            return name.strip()
                return valid_names[0].strip()
        
        # Method 3: First line heuristic (name usually at top)
        first_lines = text.split('\n')[:3]
        for line in first_lines:
            line = line.strip()
            # Check if line looks like a name (2-4 words, capitalized, no special chars)
            if (2 <= len(line.split()) <= 4 and 
                line.replace(' ', '').isalpha() and 
                line[0].isupper() and
                5 <= len(line) <= 50):
                return line.strip()
        
        # Method 4: Filename fallback (if looks like a name)
        if filename:
            name_from_file = filename.replace('.pdf', '').replace('_', ' ').replace('-', ' ').strip()
            if 2 <= len(name_from_file.split()) <= 4 and len(name_from_file) <= 50:
                return name_from_file.title()
        
        return ""
    
    def _extract_structured_experience_enhanced(self, text: str) -> Dict[str, Any]:
        """Enhanced structured experience extraction using regex and ML."""
        from datetime import datetime
        import calendar
        
        result = {
            "current_job": None,
            "previous_jobs": [],
            "internships": [],
            "total_experience": None,
            "date_ranges": []
        }
        
        lines = text.split('\n')
        experience_keywords = ["experience", "work history", "employment", "professional experience"]
        internship_keywords = ["internship", "internships", "intern"]
        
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
            
            # Detect experience section
            if any(kw in line_lower for kw in experience_keywords):
                if (line_lower.startswith(tuple(experience_keywords)) or 
                    ':' in line or line.isupper() or len(line.split()) <= 3):
                    in_experience = True
                    in_internship = False
                    i += 1
                    continue
            
            # Detect internship section
            if any(kw in line_lower for kw in internship_keywords):
                if (line_lower.startswith(tuple(internship_keywords)) or 
                    ':' in line or line.isupper()):
                    in_internship = True
                    in_experience = False
                    i += 1
                    continue
            
            # Extract job/internship entries
            if in_experience or in_internship:
                job_data = self._extract_job_entry_enhanced(lines, i)
                if job_data and (job_data.get('title') or job_data.get('company')):
                    if in_internship or 'intern' in line_lower:
                        all_internships.append(job_data)
                    else:
                        all_jobs.append(job_data)
                    if job_data.get('lines_consumed', 0) > 0:
                        i += job_data['lines_consumed'] - 1
            
            i += 1
        
        # Identify current job
        current_date = datetime.now()
        for job in all_jobs:
            if job.get('is_current', False) or 'present' in job.get('end_date', '').lower():
                result['current_job'] = job
                break
        
        if not result['current_job'] and all_jobs:
            sorted_jobs = sorted(all_jobs, key=lambda x: self._get_date_value(x.get('end_date', '')), reverse=True)
            if sorted_jobs:
                most_recent = sorted_jobs[0]
                if self._is_likely_current(most_recent):
                    result['current_job'] = most_recent
                    all_jobs.remove(most_recent)
        
        result['previous_jobs'] = [j for j in all_jobs if j != result['current_job']]
        result['internships'] = all_internships
        
        # Calculate total experience
        total_months = self._calculate_total_experience_months(all_jobs + all_internships)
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
    
    def _extract_job_entry_enhanced(self, lines: List[str], start_idx: int) -> Dict:
        """Extract a single job/internship entry with enhanced patterns."""
        from datetime import datetime
        import calendar
        
        job_data = {
            'title': '',
            'company': '',
            'start_date': '',
            'end_date': '',
            'duration': '',
            'is_current': False,
            'lines_consumed': 0
        }
        
        # Look ahead up to 8 lines
        relevant_lines = []
        for i in range(start_idx, min(start_idx + 8, len(lines))):
            line = lines[i].strip()
            if line:
                relevant_lines.append(line)
            if i > start_idx and any(kw in line.lower() for kw in 
                ["education", "skills", "projects", "certifications"]):
                if not re.search(r'\d{4}', line):
                    break
        
        if not relevant_lines:
            return None
        
        # Extract title (improved patterns)
        title_patterns = [
            r'^([A-Z][A-Za-z\s]{3,50}(?:Engineer|Developer|Manager|Analyst|Specialist|Architect|Designer|Consultant|Intern|Trainee))',
            r'^([A-Z][A-Za-z\s]{3,50})\s+(?:at|@|in)\s+',
            r'^([A-Z][A-Za-z\s]{3,50})\s*[-–—]',
        ]
        
        for line in relevant_lines[:3]:
            for pattern in title_patterns:
                match = re.search(pattern, line)
                if match:
                    potential_title = match.group(1).strip()
                    if 3 <= len(potential_title) <= 50 and not re.match(r'^\d{4}', potential_title):
                        job_data['title'] = potential_title
                        break
            if job_data['title']:
                break
        
        # Extract company
        company_patterns = [
            r'(?:at|@|in)\s+([A-Z][A-Za-z0-9\s&.,]{2,40})',
            r'^([A-Z][A-Za-z0-9\s&.,]{2,40})$'
        ]
        
        for line in relevant_lines:
            for pattern in company_patterns:
                match = re.search(pattern, line)
                if match:
                    company = match.group(1).strip()
                    if not re.match(r'^\d{4}', company) and len(company) > 2:
                        job_data['company'] = company
                        break
            if job_data['company']:
                break
        
        # Extract date range
        date_info = self._extract_date_info_from_lines(relevant_lines)
        if date_info:
            job_data.update(date_info)
        
        if 'present' in job_data.get('end_date', '').lower():
            job_data['is_current'] = True
        
        job_data['lines_consumed'] = len(relevant_lines)
        return job_data if (job_data['title'] or job_data['company']) else None
    
    def _extract_date_info_from_lines(self, lines: List[str]) -> Dict:
        """Extract date information from lines."""
        from datetime import datetime
        import calendar
        
        date_info = {}
        month_names = {name.lower(): i for i, name in enumerate(calendar.month_abbr[1:], 1)}
        month_names.update({name.lower(): i for i, name in enumerate(calendar.month_name[1:], 1)})
        current_date = datetime.now()
        
        combined = ' '.join(lines)
        
        patterns = [
            (r'([A-Za-z]+)\s+(\d{4})\s*[-–—]\s*(?:Present|Current|Now)', 'month_year_present'),
            (r'([A-Za-z]+)\s+(\d{4})\s*[-–—]\s*([A-Za-z]+)\s+(\d{4})', 'month_year_range'),
            (r'(\d{4})\s*[-–—]\s*(?:Present|Current|Now)', 'year_present'),
            (r'(\d{4})\s*[-–—]\s*(\d{4})', 'year_range'),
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
                        months = (current_date.year - year) * 12 + (current_date.month - month_names[month_name])
                        if months > 0:
                            years = months // 12
                            months_remain = months % 12
                            if years > 0 and months_remain > 0:
                                date_info['duration'] = f"{years}y {months_remain}m"
                            elif years > 0:
                                date_info['duration'] = f"{years} years"
                elif pattern_type == 'month_year_range':
                    start_month = month_names.get(groups[0].lower(), 1)
                    start_year = int(groups[1])
                    end_month = month_names.get(groups[2].lower(), 12)
                    end_year = int(groups[3])
                    date_info['start_date'] = f"{calendar.month_name[start_month]} {start_year}"
                    date_info['end_date'] = f"{calendar.month_name[end_month]} {end_year}"
                    months = (end_year - start_year) * 12 + (end_month - start_month)
                    if months > 0:
                        years = months // 12
                        months_remain = months % 12
                        if years > 0 and months_remain > 0:
                            date_info['duration'] = f"{years}y {months_remain}m"
                        elif years > 0:
                            date_info['duration'] = f"{years} years"
                elif pattern_type == 'year_present':
                    year = int(groups[0])
                    date_info['start_date'] = str(year)
                    date_info['end_date'] = "Present"
                    date_info['is_current'] = True
                    date_info['duration'] = f"{current_date.year - year} years"
                elif pattern_type == 'year_range':
                    start_year = int(groups[0])
                    end_year = int(groups[1])
                    date_info['start_date'] = str(start_year)
                    date_info['end_date'] = str(end_year)
                    date_info['duration'] = f"{end_year - start_year} years"
                break
        
        return date_info
    
    def _get_date_value(self, date_str: str) -> int:
        """Convert date string to comparable integer."""
        if not date_str or 'present' in date_str.lower():
            return 999999
        match = re.search(r'(\d{4})', date_str)
        if match:
            return int(match.group(1))
        return 0
    
    def _is_likely_current(self, job: Dict) -> bool:
        """Check if job is likely current."""
        from datetime import datetime
        current_year = datetime.now().year
        end_date = job.get('end_date', '')
        if 'present' in end_date.lower():
            return True
        year_match = re.search(r'(\d{4})', end_date)
        if year_match:
            end_year = int(year_match.group(1))
            return end_year >= current_year - 2
        return True
    
    def _calculate_total_experience_months(self, jobs: List[Dict]) -> int:
        """Calculate total experience in months."""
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
    
    def _format_experience_enhanced(self, experience_ml: Dict[str, Any], structured: Dict[str, Any] = None) -> str:
        """Format experience data into readable string - only company name and duration."""
        parts = []
        
        # Use structured data if available (more accurate)
        if structured:
            if structured.get("current_job"):
                current = structured["current_job"]
                company = current.get('company', '').strip()
                
                # Only show company name and duration
                if company and len(company) > 2:
                    job_str = company
                    if current.get('duration'):
                        job_str += f" ({current['duration']})"
                    elif current.get('start_date'):
                        job_str += f" (Since {current['start_date']})"
                    elif current.get('date_range'):
                        job_str += f" ({current['date_range']})"
                    parts.append(job_str)
            
            if structured.get("previous_jobs"):
                for job in structured["previous_jobs"][:3]:
                    company = job.get("company", '').strip()
                    
                    # Only show company name and duration
                    if company and len(company) > 2:
                        job_str = company
                        if job.get("duration"):
                            job_str += f" ({job['duration']})"
                        elif job.get("date_range"):
                            job_str += f" ({job['date_range']})"
                        parts.append(job_str)
            
            if structured.get("internships"):
                for internship in structured["internships"]:
                    company = internship.get("company", '').strip()
                    
                    # Only show company name and duration
                    if company and len(company) > 2:
                        intern_str = company
                        if internship.get("duration"):
                            intern_str += f" ({internship['duration']})"
                        elif internship.get("date_range"):
                            intern_str += f" ({internship['date_range']})"
                        else:
                            intern_str += " (Completed)"
                        parts.append(intern_str)
            
            if structured.get("total_experience"):
                parts.append(f"Total Experience: {structured['total_experience']}")
        
        # Fallback to ML experience data
        if not parts:
            if experience_ml.get("current_job"):
                job = experience_ml["current_job"]
                company = job.get("company", '').strip()
                
                # Only show company name
                if company and len(company) > 2:
                    job_str = company
                    parts.append(job_str)
            
            if experience_ml.get("previous_jobs"):
                for job in experience_ml["previous_jobs"][:3]:
                    company = job.get("company", '').strip()
                    
                    # Only show company name
                    if company and len(company) > 2:
                        job_str = company
                        parts.append(job_str)
            
            if experience_ml.get("total_years", 0) > 0:
                parts.append(f"Total Experience: {experience_ml['total_years']} years")
        
        return " | ".join(parts) if parts else "Experience information not found"

