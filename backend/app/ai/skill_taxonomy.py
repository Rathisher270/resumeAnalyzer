import re
from typing import Dict, List, Set, Tuple

# Canonical skills organized by category with aliases/variants
SKILL_CATALOG: Dict[str, Dict[str, List[str]]] = {
    "Programming Languages": {
        "Python": ["python", "python3", "py"],
        "JavaScript": ["javascript", "js", "ecmascript", "es6"],
        "TypeScript": ["typescript", "ts"],
        "Java": ["java", "core java", "java 8", "java 11", "java 17"],
        "C++": ["c++", "cpp"],
        "C": ["c programming", "ansi c"],
        "C#": ["c#", "csharp", "c sharp"],
        "Go": ["golang", "go language"],
        "Rust": ["rust", "rustlang"],
        "SQL": ["sql", "structured query language", "t-sql", "pl/sql"],
        "R": ["r programming", "r language", "rstudio"],
        "Kotlin": ["kotlin"],
        "Swift": ["swift"],
        "PHP": ["php"],
        "Ruby": ["ruby"],
        "Bash": ["bash", "shell scripting", "shell script"],
        "HTML5": ["html", "html5"],
        "CSS3": ["css", "css3"],
    },
    "Web & Backend Frameworks": {
        "React": ["react", "react.js", "reactjs"],
        "Next.js": ["next.js", "nextjs"],
        "Angular": ["angular", "angularjs"],
        "Vue.js": ["vue", "vue.js", "vuejs"],
        "Node.js": ["node", "node.js", "nodejs"],
        "Express.js": ["express", "express.js", "expressjs"],
        "Flask": ["flask", "flask api", "flask rest"],
        "Django": ["django", "django rest framework", "drf"],
        "FastAPI": ["fastapi"],
        "Spring Boot": ["spring boot", "springboot", "spring framework"],
        "ASP.NET": ["asp.net", ".net core", "dotnet"],
        "REST API": [
            "rest api",
            "rest apis",
            "restful",
            "restful api",
            "restful apis",
            "api development",
            "web apis",
        ],
        "GraphQL": ["graphql"],
        "Tailwind CSS": ["tailwind", "tailwind css", "tailwindcss"],
        "Bootstrap": ["bootstrap"],
    },
    "Data Science & AI": {
        "Machine Learning": ["machine learning", "ml", "supervised learning", "unsupervised learning"],
        "Deep Learning": ["deep learning", "dl", "neural networks", "cnn", "rnn"],
        "Natural Language Processing": ["nlp", "natural language processing", "text mining"],
        "Computer Vision": ["computer vision", "opencv", "image processing"],
        "Scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
        "TensorFlow": ["tensorflow", "tf", "keras"],
        "PyTorch": ["pytorch", "torch"],
        "Pandas": ["pandas"],
        "NumPy": ["numpy"],
        "spaCy": ["spacy"],
        "NLTK": ["nltk"],
        "Sentence Transformers": ["sentence transformers", "sentence-transformers", "sbert"],
        "Hugging Face": ["hugging face", "huggingface", "transformers"],
        "LangChain": ["langchain"],
        "Large Language Models": ["llm", "llms", "large language models", "generative ai", "genai"],
        "Prompt Engineering": ["prompt engineering"],
        "RAG": ["rag", "retrieval augmented generation"],
        "Data Analysis": ["data analysis", "exploratory data analysis", "eda", "data analytics"],
        "Data Visualization": ["data visualization", "matplotlib", "seaborn", "plotly"],
        "Power BI": ["power bi", "powerbi"],
        "Tableau": ["tableau"],
    },
    "Databases & ORMs": {
        "PostgreSQL": ["postgresql", "postgres"],
        "MySQL": ["mysql"],
        "SQLite": ["sqlite", "sqlite3"],
        "MongoDB": ["mongodb", "mongo"],
        "Redis": ["redis"],
        "Firebase": ["firebase", "firestore"],
        "SQLAlchemy": ["sqlalchemy"],
        "Prisma": ["prisma"],
        "Elasticsearch": ["elasticsearch"],
    },
    "Cloud, DevOps & Tools": {
        "AWS": ["aws", "amazon web services", "ec2", "s3", "lambda"],
        "Azure": ["azure", "microsoft azure"],
        "Google Cloud": ["gcp", "google cloud", "google cloud platform"],
        "Docker": ["docker", "containerization", "dockerfile"],
        "Kubernetes": ["kubernetes", "k8s"],
        "Git": ["git", "version control"],
        "GitHub": ["github"],
        "CI/CD": ["ci/cd", "ci cd", "github actions", "jenkins", "gitlab ci"],
        "Linux": ["linux", "ubuntu", "unix"],
        "Postman": ["postman"],
        "Pytest": ["pytest"],
        "Jest": ["jest"],
        "Unit Testing": ["unit testing", "unit tests", "automated testing"],
        "Terraform": ["terraform"],
        "Nginx": ["nginx"],
        "Jira": ["jira"],
        "Vite": ["vite"],
        "Vercel": ["vercel"],
        "Render": ["render"],
    },
    "CS Fundamentals & Architecture": {
        "Data Structures & Algorithms": [
            "data structures",
            "algorithms",
            "dsa",
            "data structures and algorithms",
            "data structures & algorithms",
        ],
        "Object-Oriented Programming": [
            "oop",
            "object oriented programming",
            "object-oriented programming",
            "oops",
        ],
        "System Design": ["system design", "scalable architecture", "distributed systems"],
        "Microservices": ["microservices", "microservice architecture"],
        "DBMS": ["dbms", "database management", "database design", "normalization"],
        "Operating Systems": ["operating systems", "os concepts"],
        "Computer Networks": ["computer networks", "networking", "tcp/ip", "http"],
        "Agile / Scrum": ["agile", "scrum", "kanban"],
        "SDLC": ["sdlc", "software development life cycle"],
    },
    "Soft Skills": {
        "Communication": ["communication", "written communication", "verbal communication"],
        "Problem Solving": ["problem solving", "problem-solving", "analytical thinking"],
        "Teamwork": ["teamwork", "collaboration", "team player", "cross-functional"],
        "Leadership": ["leadership", "mentoring", "team lead"],
        "Time Management": ["time management", "prioritization"],
        "Critical Thinking": ["critical thinking", "analytical skills"],
        "Adaptability": ["adaptability", "fast learner", "quick learner"],
    },
}

# Related prerequisite / foundational relationships:
# target_skill -> [(related_skill, explanation_template), ...]
RELATED_SKILL_MAP: Dict[str, List[Tuple[str, str]]] = {
    "REST API": [
        ("Python", "Your resume demonstrates Python knowledge, but does not provide sufficient evidence of practical REST API design and development."),
        ("Flask", "You mention Flask, though practical REST API endpoint design, status codes, and API testing are not clearly demonstrated."),
        ("Django", "You mention Django, though building and documenting RESTful APIs is not explicitly detailed."),
        ("Node.js", "Your resume shows Node.js experience, but practical REST API architecture and endpoint handling are not clearly detailed."),
        ("Express.js", "Express.js knowledge is present, though full REST API design practices are not explicitly highlighted."),
    ],
    "Flask": [
        ("Python", "Your resume shows Python programming, which is the foundation for Flask, but lacks hands-on Flask web development experience."),
        ("Django", "You have Django experience, which transfers well to Flask, though Flask-specific project work is missing."),
        ("FastAPI", "You have FastAPI experience, which is closely related, though Flask itself is not demonstrated."),
    ],
    "Django": [
        ("Python", "Your resume demonstrates Python programming, which prepares you for Django, though Django framework experience is missing."),
        ("Flask", "You have Flask experience, which shares MVC/web concepts, though Django ORM and architecture are not shown."),
    ],
    "FastAPI": [
        ("Python", "You know Python, which is the core language for FastAPI, though async API building with FastAPI is not shown."),
        ("Flask", "Your Flask experience translates well to FastAPI, though FastAPI-specific implementation is not listed."),
    ],
    "React": [
        ("JavaScript", "Your resume shows JavaScript fundamentals, which are essential for React, but lacks component-based React UI development."),
        ("HTML5", "You have front-end markup knowledge, though modern React state and component architecture are missing."),
        ("Vue.js", "You have experience with Vue.js component architecture, which transfers well, though React itself is not shown."),
        ("Angular", "You have Angular SPA experience, though React-specific hooks and ecosystem skills are not listed."),
    ],
    "Next.js": [
        ("React", "Your resume includes React, which Next.js builds upon, though SSR/routing in Next.js is not demonstrated."),
    ],
    "TypeScript": [
        ("JavaScript", "Your resume shows JavaScript experience, making TypeScript a natural next step, though static typing in TypeScript is not shown."),
    ],
    "PostgreSQL": [
        ("SQL", "Your resume shows SQL knowledge, though production PostgreSQL usage and schema design are not explicitly demonstrated."),
        ("MySQL", "You have relational database experience with MySQL, though PostgreSQL-specific work is not listed."),
        ("SQLite", "You have worked with SQLite, which shares SQL fundamentals, though PostgreSQL experience is not shown."),
    ],
    "MySQL": [
        ("SQL", "Your resume shows SQL fundamentals, though MySQL database administration or projects are not explicitly listed."),
        ("PostgreSQL", "You have PostgreSQL relational DB experience, though MySQL specifically is not listed."),
        ("SQLite", "You have SQLite experience, though MySQL-specific usage is not shown."),
    ],
    "SQLAlchemy": [
        ("SQL", "You have SQL knowledge, though Python ORM modeling with SQLAlchemy is not demonstrated."),
        ("Python", "You know Python, though ORM-based database integration via SQLAlchemy is missing."),
    ],
    "Machine Learning": [
        ("Python", "Your resume shows Python programming, which is foundational for ML, though supervised/unsupervised modeling experience is missing."),
        ("Data Analysis", "You have data analysis skills, though training and evaluating Machine Learning models is not clearly demonstrated."),
        ("Pandas", "You have data manipulation skills with Pandas, though ML model building and evaluation are not shown."),
    ],
    "Deep Learning": [
        ("Machine Learning", "Your resume covers Machine Learning fundamentals, though neural network / Deep Learning architectures are not shown."),
        ("Python", "You have Python skills, though Deep Learning frameworks like PyTorch or TensorFlow are missing."),
    ],
    "Natural Language Processing": [
        ("Python", "Your resume demonstrates Python, though text processing and NLP pipelines are not shown."),
        ("Machine Learning", "You have general ML exposure, though NLP-specific techniques are not demonstrated."),
    ],
    "Docker": [
        ("Linux", "Your resume shows Linux familiarity, which helps with containers, though Docker containerization is not demonstrated."),
        ("Git", "You use developer tooling like Git, though containerizing apps with Docker is missing."),
    ],
    "Kubernetes": [
        ("Docker", "Your resume shows Docker container experience, though orchestration with Kubernetes is not demonstrated."),
    ],
    "CI/CD": [
        ("Git", "Your resume shows Git version control, though automated CI/CD pipelines are not demonstrated."),
        ("GitHub", "You use GitHub, though automated workflows with GitHub Actions or CI/CD are missing."),
    ],
    "Pytest": [
        ("Python", "Your resume shows Python programming, though automated testing with Pytest is not demonstrated."),
        ("Unit Testing", "You mention unit testing, though Pytest-specific test suites are not explicitly listed."),
    ],
    "AWS": [
        ("Linux", "You have Linux basics, though deploying and managing services on AWS cloud is not demonstrated."),
        ("Docker", "You have containerization experience, though cloud deployment on AWS is missing."),
    ],
}

# Build reverse lookup structures once at import time
ALIAS_TO_CANONICAL: Dict[str, Tuple[str, str]] = {}
CANONICAL_TO_CATEGORY: Dict[str, str] = {}

for category, skills in SKILL_CATALOG.items():
    for canonical, aliases in skills.items():
        CANONICAL_TO_CATEGORY[canonical] = category
        ALIAS_TO_CANONICAL[canonical.lower()] = (canonical, category)
        for alias in aliases:
            ALIAS_TO_CANONICAL[alias.lower()] = (canonical, category)


def _compile_pattern(term: str) -> re.Pattern:
    escaped = re.escape(term)
    # Handle C++, C#, .NET cleanly where \b fails on punctuation
    if re.search(r"[^a-zA-Z0-9_]", term):
        return re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", re.IGNORECASE)
    return re.compile(rf"\b{escaped}\b", re.IGNORECASE)


# Precompile patterns sorted longest-first to prefer specific matches
COMPILED_PATTERNS: List[Tuple[str, str, str, re.Pattern]] = []
for alias, (canonical, category) in sorted(
    ALIAS_TO_CANONICAL.items(), key=lambda kv: len(kv[0]), reverse=True
):
    # Skip single-letter ambiguous tokens unless handled specifically (e.g. avoid standalone 'c' or 'r' false positives)
    if alias in {"c", "r"}:
        continue
    COMPILED_PATTERNS.append((alias, canonical, category, _compile_pattern(alias)))


# Special strict pattern for standalone C language (e.g., "C, C++" or "Proficient in C")
C_LANG_PATTERN = re.compile(r"(?:^|[\s,;/|(])C(?=$|[\s,;/|)])")


def extract_skills_from_text(text: str) -> List[Dict[str, str]]:
    """Extract deduplicated canonical skills with category and matched snippet."""
    if not text:
        return []

    found: Dict[str, Dict[str, str]] = {}
    for alias, canonical, category, pattern in COMPILED_PATTERNS:
        if canonical in found:
            continue
        match = pattern.search(text)
        if match:
            start = max(0, match.start() - 35)
            end = min(len(text), match.end() + 45)
            snippet = " ".join(text[start:end].split())
            found[canonical] = {
                "name": canonical,
                "category": category,
                "matched_term": match.group(0),
                "context_snippet": snippet,
            }

    if "C" not in found:
        c_match = C_LANG_PATTERN.search(text)
        if c_match:
            start = max(0, c_match.start() - 25)
            end = min(len(text), c_match.end() + 35)
            found["C"] = {
                "name": "C",
                "category": "Programming Languages",
                "matched_term": "C",
                "context_snippet": " ".join(text[start:end].split()),
            }

    return list(found.values())


def get_skill_category(skill_name: str) -> str:
    return CANONICAL_TO_CATEGORY.get(skill_name, "Technical Skills")
