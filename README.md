# CampusAI — AI-Powered College Assistant Platform

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Gemini](https://img.shields.io/badge/AI-Google%20Gemini-4285F4)
![Bootstrap](https://img.shields.io/badge/Bootstrap-7952B3?logo=bootstrap&logoColor=white)
![Render](https://img.shields.io/badge/Deployment-Render-000000?logo=render&logoColor=white)

A full-stack, AI-powered college assistant designed to bring academic performance monitoring, learning resources, personalized AI assistance and placement preparation into a single web platform.

**Live demo:** [CampusAI](https://campus-ai-iho5.onrender.com/)

## Overview

CampusAI helps students monitor academic progress, access study materials, prepare for recruitment assessments and interact with a Generative AI assistant. The platform combines Django-based backend workflows, relational database management and Google Gemini API integration with a responsive web interface.

## Key Features

| Module | Features |
| --- | --- |
| Authentication | Student registration, login and student profiles |
| Academic Management | Semester results, SGPA and CGPA tracking, internal assessments and performance analytics |
| Performance Monitoring | Student performance categorization and parent email notification workflow |
| Learning Materials | Department- and semester-wise resources, PDF access and downloads |
| AI Assistant | Gemini-powered conversations, chat history and supported file attachments |
| Aptitude Preparation | Multiple-choice questions, explanations and practice results |
| Technical Preparation | Subject-wise technical MCQs and performance tracking |
| Coding Practice | Python coding problems, test cases and submission history |
| Company Preparation | Practice resources for TCS, Infosys, Wipro, Cognizant and Zoho |
| AI Mock Interviews | AI-assisted interview practice, evaluation and feedback |
| Placement Goals | Goal creation and progress tracking |
| Administration | Django Admin for managing users, academic resources and question banks |

## Technology Stack

| Layer | Technologies |
| --- | --- |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap |
| Backend | Python, Django, Django ORM |
| Database | SQLite |
| Generative AI | Google Gemini API |
| Production server | Gunicorn |
| Static file serving | WhiteNoise |
| Deployment | Render |
| Version control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    U[Student] --> UI[Responsive Web Interface]
    A[Administrator] --> ADM[Django Admin]
    UI --> DJ[Django Application]
    ADM --> DJ
    DJ --> AC[Accounts and Academics]
    DJ --> LM[Learning Materials]
    DJ --> PL[Placement Preparation]
    DJ --> AI[AI Chatbot]
    AC --> DB[(SQLite Database)]
    LM --> DB
    PL --> DB
    AI --> DB
    AI --> G[Google Gemini API]
    PL --> G
    AC --> E[Email Notification Service]
```

## Project Structure

```text
CampusAI/
├── accounts/           # Authentication and student profiles
├── academics/          # Academic results and analytics
├── chatbot/            # AI assistant and conversation management
├── materials/          # Learning resources
├── placements/         # Placement preparation and assessments
├── config/             # Django project configuration
├── static/             # Static assets
├── templates/          # HTML templates
├── manage.py
├── requirements.txt
├── seed_data.json      # Initial placement question bank
├── build.sh            # Render build script
├── start.sh            # Database initialization and server startup
└── README.md
```

## Getting Started

### Prerequisites

- Python compatible with the versions in `requirements.txt`
- Git
- Google Gemini API key for AI features

### Local Installation (Windows PowerShell)

Clone this repository using its GitHub HTTPS URL, then open the cloned folder containing `manage.py`.

```powershell
python -m venv env
.\env\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file beside `manage.py` and configure the environment variables:

```dotenv
SECRET_KEY=your-generated-django-secret-key
DEBUG=True
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=your-supported-gemini-model
```

Configure any additional email or coding API credentials required by your installation. Never commit the `.env` file or real credentials to GitHub.

Initialize a **new** local database:

```powershell
python manage.py migrate
python manage.py loaddata seed_data.json
python manage.py createsuperuser
python manage.py runserver
```

Do not reload the seed fixture into an existing populated database unless you intend to update its matching records.

Open:

- Application: http://127.0.0.1:8000/
- Administration: http://127.0.0.1:8000/admin/

Register a separate student account through the application to access the student dashboard. A Django superuser account is intended for administration and may not have a student profile.

## Initial Question Bank

The exported placement fixture contains 147 records:

| Record type | Count |
| --- | ---: |
| Technical questions | 94 |
| Aptitude questions | 37 |
| Coding problems | 7 |
| Placement companies | 5 |
| Coding test cases | 4 |
| **Total** | **147** |

The fixture provides company-oriented practice content; it is not a verified collection of actual past recruitment questions.

## Deployment on Render

The project uses a Python web service with the following configuration:

| Setting | Value |
| --- | --- |
| Build command | `bash build.sh` |
| Start command | `bash start.sh` |
| Database | SQLite |
| Web server | Gunicorn |
| Production debug mode | `False` |

Configure the Python version, Django secret key, Gemini credentials and any required administrator environment variables in the Render dashboard. The startup script is designed to initialize the database and load the question-bank fixture on a fresh deployment.

### Deployment Limitations

- Free Render services use an ephemeral filesystem. New student accounts, uploaded files and database changes may be lost after a filesystem reset.
- The seed fixture restores the original question bank, not private student records.
- Permanent SQLite and uploaded-file storage require an appropriate persistent storage configuration.
- AI features depend on Gemini API availability and quota. Email and coding execution features depend on their respective service configurations.
- This is an academic demonstration project, not a production-ready student information system.

## Future Enhancements

- Faculty portal with role-based access to assigned students
- Advanced academic risk analytics and mentoring workflows
- Persistent production database and file storage
- Retrieval-augmented generation (RAG) for college-specific learning resources
- Automated testing and CI/CD improvements

## Author

**Mathan Kumar**  
B.E. Computer Science and Engineering

[GitHub](https://github.com/Mathan495) · [LinkedIn](https://www.linkedin.com/in/mathan-kumar027/)

---

Developed as an academic full-stack project exploring Django, Generative AI integration and student-centric educational technology.
