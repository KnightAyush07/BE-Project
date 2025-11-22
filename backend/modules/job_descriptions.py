"""
Job Descriptions Module
Contains predefined job descriptions for different roles.
"""

JOB_DESCRIPTIONS = {
    "full-stack-developer": {
        "title": "Full Stack Developer",
        "description": """We are seeking a skilled Full Stack Developer to join our dynamic team. 
        The ideal candidate will be responsible for developing and maintaining web applications 
        from frontend to backend. You will work with modern web technologies, design responsive 
        user interfaces, implement RESTful APIs, and ensure seamless integration between 
        frontend and backend systems. The role requires strong problem-solving skills, 
        experience with version control, and the ability to work in an agile environment.""",
        "required_skills": [
            "JavaScript",
            "TypeScript",
            "React",
            "Node.js",
            "Express",
            "MongoDB",
            "PostgreSQL",
            "REST API",
            "Git",
            "HTML",
            "CSS",
            "Frontend Development",
            "Backend Development",
            "Database Design"
        ],
        "experience_years": 2
    },
    "ml-developer": {
        "title": "ML Developer",
        "description": """We are looking for an experienced Machine Learning Developer to design, 
        develop, and deploy ML models and algorithms. The candidate will work on data preprocessing, 
        feature engineering, model training, and deployment. You should have strong knowledge of 
        machine learning frameworks, deep learning, statistical analysis, and experience with 
        cloud platforms for ML deployment. The role involves working with large datasets, 
        optimizing model performance, and collaborating with data scientists and engineers.""",
        "required_skills": [
            "Python",
            "Machine Learning",
            "Deep Learning",
            "TensorFlow",
            "PyTorch",
            "Scikit-learn",
            "Pandas",
            "NumPy",
            "Data Science",
            "Neural Networks",
            "Natural Language Processing",
            "Computer Vision",
            "Model Deployment",
            "Statistics"
        ],
        "experience_years": 2
    },
    "java-developer": {
        "title": "Java Developer",
        "description": """We are seeking a proficient Java Developer to build robust, scalable 
        enterprise applications. The ideal candidate will develop server-side applications using 
        Java and Spring framework, work with databases, implement microservices architecture, 
        and ensure code quality through testing. You should have experience with Java ecosystem, 
        Spring Boot, RESTful services, and software design patterns. The role requires strong 
        understanding of object-oriented programming, multithreading, and enterprise application 
        development.""",
        "required_skills": [
            "Java",
            "Spring Framework",
            "Spring Boot",
            "Hibernate",
            "JPA",
            "Maven",
            "Gradle",
            "REST API",
            "Microservices",
            "MySQL",
            "PostgreSQL",
            "JUnit",
            "Design Patterns",
            "Object-Oriented Programming"
        ],
        "experience_years": 2
    }
}


def get_job_description(role: str) -> dict:
    """
    Get job description for a specific role.
    
    Args:
        role: Role identifier (full-stack-developer, ml-developer, java-developer)
    
    Returns:
        Dictionary containing job description details
    
    Raises:
        ValueError: If role is not found
    """
    role_lower = role.lower().replace(" ", "-")
    
    if role_lower not in JOB_DESCRIPTIONS:
        # Try to find by partial match
        for key, value in JOB_DESCRIPTIONS.items():
            if role_lower in key or key in role_lower:
                return value.copy()
        
        raise ValueError(f"Job description not found for role: {role}")
    
    return JOB_DESCRIPTIONS[role_lower].copy()


def get_all_roles() -> list:
    """Get list of all available roles."""
    return list(JOB_DESCRIPTIONS.keys())


def get_role_titles() -> dict:
    """Get mapping of role identifiers to titles."""
    return {key: value["title"] for key, value in JOB_DESCRIPTIONS.items()}

