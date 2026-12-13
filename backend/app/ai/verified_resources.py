from typing import Dict, List

# Curated, verified official documentation and reputable free learning URLs
VERIFIED_RESOURCES: Dict[str, List[Dict[str, str]]] = {
    "Python": [
        {"title": "Official Python 3 Tutorial", "url": "https://docs.python.org/3/tutorial/", "platform": "Python Docs"},
        {"title": "Scientific Computing with Python", "url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/", "platform": "freeCodeCamp"},
    ],
    "Flask": [
        {"title": "Flask Official Documentation & Tutorial", "url": "https://flask.palletsprojects.com/en/stable/tutorial/", "platform": "Pallets Docs"},
        {"title": "Flask Quickstart Guide", "url": "https://flask.palletsprojects.com/en/stable/quickstart/", "platform": "Pallets Docs"},
    ],
    "Django": [
        {"title": "Writing Your First Django App", "url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/", "platform": "Django Docs"},
    ],
    "FastAPI": [
        {"title": "FastAPI Official User Guide", "url": "https://fastapi.tiangolo.com/tutorial/", "platform": "FastAPI Docs"},
    ],
    "REST API": [
        {"title": "MDN HTTP & Web APIs Guide", "url": "https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Client-side_APIs/Introduction", "platform": "MDN Web Docs"},
        {"title": "Postman API Learning Center", "url": "https://learning.postman.com/docs/getting-started/overview/", "platform": "Postman"},
    ],
    "React": [
        {"title": "Learn React Official Guide", "url": "https://react.dev/learn", "platform": "React Docs"},
    ],
    "Next.js": [
        {"title": "Next.js Official Foundations Course", "url": "https://nextjs.org/learn", "platform": "Next.js Docs"},
    ],
    "JavaScript": [
        {"title": "MDN JavaScript Guide", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "platform": "MDN Web Docs"},
        {"title": "JavaScript Algorithms & Data Structures", "url": "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures-v8/", "platform": "freeCodeCamp"},
    ],
    "TypeScript": [
        {"title": "TypeScript Handbook", "url": "https://www.typescriptlang.org/docs/handbook/intro.html", "platform": "TypeScript Docs"},
    ],
    "HTML5": [
        {"title": "MDN HTML Structuring the Web", "url": "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content", "platform": "MDN Web Docs"},
    ],
    "CSS3": [
        {"title": "MDN CSS Styling Basics", "url": "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics", "platform": "MDN Web Docs"},
    ],
    "Tailwind CSS": [
        {"title": "Tailwind CSS Official Documentation", "url": "https://tailwindcss.com/docs/installation", "platform": "Tailwind Docs"},
    ],
    "Node.js": [
        {"title": "Node.js Official Learn Guides", "url": "https://nodejs.org/en/learn/getting-started/introduction-to-nodejs", "platform": "Node.js Docs"},
    ],
    "Express.js": [
        {"title": "Express.js Getting Started", "url": "https://expressjs.com/en/starter/installing.html", "platform": "Express Docs"},
    ],
    "SQL": [
        {"title": "SQLBolt Interactive Lessons", "url": "https://sqlbolt.com/", "platform": "SQLBolt"},
        {"title": "PostgreSQL SQL Tutorial", "url": "https://www.postgresql.org/docs/current/tutorial.html", "platform": "PostgreSQL Docs"},
    ],
    "PostgreSQL": [
        {"title": "PostgreSQL Official Tutorial", "url": "https://www.postgresql.org/docs/current/tutorial.html", "platform": "PostgreSQL Docs"},
    ],
    "MySQL": [
        {"title": "MySQL Official Tutorial", "url": "https://dev.mysql.com/doc/refman/8.4/en/tutorial.html", "platform": "MySQL Docs"},
    ],
    "SQLite": [
        {"title": "SQLite Official Documentation", "url": "https://www.sqlite.org/docs.html", "platform": "SQLite Docs"},
    ],
    "SQLAlchemy": [
        {"title": "SQLAlchemy Unified Tutorial", "url": "https://docs.sqlalchemy.org/en/20/tutorial/index.html", "platform": "SQLAlchemy Docs"},
    ],
    "MongoDB": [
        {"title": "MongoDB Official Manual", "url": "https://www.mongodb.com/docs/manual/crud/", "platform": "MongoDB Docs"},
    ],
    "Docker": [
        {"title": "Docker Official Get Started Guide", "url": "https://docs.docker.com/get-started/", "platform": "Docker Docs"},
    ],
    "Kubernetes": [
        {"title": "Kubernetes Basics Tutorial", "url": "https://kubernetes.io/docs/tutorials/kubernetes-basics/", "platform": "Kubernetes Docs"},
    ],
    "Git": [
        {"title": "Pro Git Book (Official)", "url": "https://git-scm.com/book/en/v2", "platform": "Git SCM"},
    ],
    "GitHub": [
        {"title": "GitHub Skills Interactive Courses", "url": "https://skills.github.com/", "platform": "GitHub Skills"},
    ],
    "CI/CD": [
        {"title": "GitHub Actions Quickstart", "url": "https://docs.github.com/en/actions/get-started/quickstart", "platform": "GitHub Docs"},
    ],
    "AWS": [
        {"title": "AWS Skill Builder Free Training", "url": "https://explore.skillbuilder.aws/learn", "platform": "AWS Training"},
    ],
    "Google Cloud": [
        {"title": "Google Cloud Skills Boost", "url": "https://www.cloudskillsboost.google/", "platform": "Google Cloud"},
    ],
    "Machine Learning": [
        {"title": "Kaggle Intro to Machine Learning", "url": "https://www.kaggle.com/learn/intro-to-machine-learning", "platform": "Kaggle Learn"},
        {"title": "Scikit-learn Official User Guide", "url": "https://scikit-learn.org/stable/user_guide.html", "platform": "Scikit-learn Docs"},
    ],
    "Scikit-learn": [
        {"title": "Scikit-learn Getting Started", "url": "https://scikit-learn.org/stable/getting_started.html", "platform": "Scikit-learn Docs"},
    ],
    "Pandas": [
        {"title": "Kaggle Pandas Course", "url": "https://www.kaggle.com/learn/pandas", "platform": "Kaggle Learn"},
        {"title": "Pandas 10 Minutes Guide", "url": "https://pandas.pydata.org/docs/user_guide/10min.html", "platform": "Pandas Docs"},
    ],
    "PyTorch": [
        {"title": "PyTorch Learn the Basics", "url": "https://pytorch.org/tutorials/beginner/basics/intro.html", "platform": "PyTorch Docs"},
    ],
    "TensorFlow": [
        {"title": "TensorFlow Quickstart for Beginners", "url": "https://www.tensorflow.org/tutorials/quickstart/beginner", "platform": "TensorFlow Docs"},
    ],
    "Natural Language Processing": [
        {"title": "Hugging Face NLP Course", "url": "https://huggingface.co/learn/nlp-course/chapter1/1", "platform": "Hugging Face"},
        {"title": "spaCy 101 Course", "url": "https://spacy.io/usage/spacy-101", "platform": "spaCy Docs"},
    ],
    "Pytest": [
        {"title": "Pytest Getting Started Guide", "url": "https://docs.pytest.org/en/stable/getting-started.html", "platform": "Pytest Docs"},
    ],
    "Unit Testing": [
        {"title": "Python unittest & Pytest Guides", "url": "https://docs.pytest.org/en/stable/getting-started.html", "platform": "Pytest Docs"},
    ],
    "Data Structures & Algorithms": [
        {"title": "GeeksforGeeks DSA Tutorial", "url": "https://www.geeksforgeeks.org/dsa/dsa-tutorial-learn-data-structures-and-algorithms/", "platform": "GeeksforGeeks"},
        {"title": "Visualgo Algorithm Visualizations", "url": "https://visualgo.net/en", "platform": "VisuAlgo"},
    ],
    "System Design": [
        {"title": "System Design Primer (GitHub)", "url": "https://github.com/donnemartin/system-design-primer", "platform": "GitHub Open Source"},
    ],
    "Java": [
        {"title": "Dev.java Official Tutorials", "url": "https://dev.java/learn/", "platform": "Oracle / Dev.java"},
    ],
    "Spring Boot": [
        {"title": "Spring Boot Official Guides", "url": "https://spring.io/guides/gs/spring-boot", "platform": "Spring.io"},
    ],
    "Linux": [
        {"title": "Linux Journey Interactive Guide", "url": "https://linuxjourney.com/", "platform": "Linux Journey"},
    ],
    "Postman": [
        {"title": "Postman Learning Center", "url": "https://learning.postman.com/docs/getting-started/overview/", "platform": "Postman"},
    ],
}

DEFAULT_FALLBACK_RESOURCES: List[Dict[str, str]] = [
    {"title": "freeCodeCamp Curriculum", "url": "https://www.freecodecamp.org/learn/", "platform": "freeCodeCamp"},
    {"title": "MDN Web Docs", "url": "https://developer.mozilla.org/en-US/docs/Learn_web_development", "platform": "MDN Web Docs"},
]


def get_verified_resources_for_skill(skill_name: str) -> List[Dict[str, str]]:
    if skill_name in VERIFIED_RESOURCES:
        return VERIFIED_RESOURCES[skill_name]
    lower_map = {k.lower(): v for k, v in VERIFIED_RESOURCES.items()}
    if skill_name.lower() in lower_map:
        return lower_map[skill_name.lower()]
    return DEFAULT_FALLBACK_RESOURCES
