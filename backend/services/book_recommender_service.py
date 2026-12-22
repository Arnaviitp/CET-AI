"""
IITP CET AI — Course-Wise Academic Book Recommendation Service
--------------------------------------------------------------
Provides AI-curated core textbook recommendations for students enrolled in
IIT Patna Centre for Educational Technology (CET) degree programs.

Features:
  1. Validates user queries against verified CET academic programs.
  2. Resolves program acronyms and aliases (CSDA, AICS, BBA, MBA, etc.).
  3. Uses fuzzy matching (difflib) for typos and partial program names.
  4. Calls Google Gemini (gemini-2.5-flash / gemini-3.5-flash-lite) with strict JSON schema.
  5. Built-in high-quality fallback curriculum catalog for offline or rate-limited operation.
  6. In-memory cache for instant response times on recurring course queries.
"""

import os
import re
import json
import logging
import difflib
from typing import Dict, Any, List, Optional
import typing_extensions as typing

from ..config import settings

logger = logging.getLogger(__name__)

# ==========================================
# 1. CET IIT Patna Course Data & Aliases
# ==========================================

# Valid CET IIT Patna courses
VALID_CET_COURSES = {
    "BSc Computer Science and Data Analytics (CSDA)",
    "BSc Artificial Intelligence and Cyber Security (AICS)",
    "Bachelor of Business Administration (BBA)",
    "BBA - MBA (Integrated)",
    "BS - MS in Artificial Intelligence (AICS)",
    "Master of Science (MS)",
    "Master of Business Administration (MBA)",
    "MBA Gen AI & Project Management",
    "Master of Computer Applications (MCA) - Joint IIIT Ranchi & IIT Patna",
    "MTech Artificial Intelligence and Data Science Engineering",
    "MTech Computer Science and Engineering",
    "PhD"
}

# Course Acronym / Code Mapping
COURSE_ALIASES = {
    "CSDA": "BSc Computer Science and Data Analytics (CSDA)",
    "BS CSDA": "BSc Computer Science and Data Analytics (CSDA)",
    "BSC CSDA": "BSc Computer Science and Data Analytics (CSDA)",
    "DATA ANALYTICS": "BSc Computer Science and Data Analytics (CSDA)",
    "AICS": "BSc Artificial Intelligence and Cyber Security (AICS)",
    "BS AICS": "BSc Artificial Intelligence and Cyber Security (AICS)",
    "BSC AICS": "BSc Artificial Intelligence and Cyber Security (AICS)",
    "CYBER SECURITY": "BSc Artificial Intelligence and Cyber Security (AICS)",
    "BBA": "Bachelor of Business Administration (BBA)",
    "MS": "Master of Science (MS)",
    "MSC": "Master of Science (MS)",
    "MASTER OF SCIENCE": "Master of Science (MS)",
    "MBA": "Master of Business Administration (MBA)",
    "MCA": "Master of Computer Applications (MCA) - Joint IIIT Ranchi & IIT Patna",
    "IIIT RANCHI MCA": "Master of Computer Applications (MCA) - Joint IIIT Ranchi & IIT Patna",
    "BBA-MBA": "BBA - MBA (Integrated)",
    "BBA MBA": "BBA - MBA (Integrated)",
    "INTEGRATED MBA": "BBA - MBA (Integrated)",
    "BS-MS": "BS - MS in Artificial Intelligence (AICS)",
    "BS MS": "BS - MS in Artificial Intelligence (AICS)",
    "BS MS AICS": "BS - MS in Artificial Intelligence (AICS)",
    "MBA GEN AI": "MBA Gen AI & Project Management",
    "MBA GENAI": "MBA Gen AI & Project Management",
    "MBA GEN AI & PRODUCT MANAGEMENT": "MBA Gen AI & Project Management",
    "MTECH AI": "MTech Artificial Intelligence and Data Science Engineering",
    "MTECH AIDS": "MTech Artificial Intelligence and Data Science Engineering",
    "MTECH CSE": "MTech Computer Science and Engineering",
    "MTECH CS": "MTech Computer Science and Engineering",
    "PHD": "PhD",
    "DOCTORATE": "PhD"
}

# Structured Schema matching Pydantic / TypedDict standards
class BookRecommendation(typing.TypedDict):
    title: str
    author: str
    justification_for_course: str
    difficulty_level: str

# Curated IIT Patna standard textbooks for offline fallback and zero-failure SLA
CURATED_COURSE_BOOKS = {
    "BSc Computer Science and Data Analytics (CSDA)": [
        {
            "title": "Introduction to Algorithms (CLRS)",
            "author": "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein",
            "justification_for_course": "Foundational cornerstone text for data structures and algorithmic complexity analysis, mandatory for CSDA computational thinking and efficient data manipulation.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Python for Data Analysis: Data Wrangling with Pandas, NumPy, and Jupyter",
            "author": "Wes McKinney",
            "justification_for_course": "Written by the creator of pandas, this is the definitive operational handbook for modern data processing pipelines and exploratory analytics at IIT Patna.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "An Introduction to Statistical Learning (ISLR)",
            "author": "Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani",
            "justification_for_course": "Crucial mathematical and conceptual bridge between classical statistics and applied predictive analytics required for third-year CSDA modules.",
            "difficulty_level": "Intermediate"
        }
    ],
    "BSc Artificial Intelligence and Cyber Security (AICS)": [
        {
            "title": "Artificial Intelligence: A Modern Approach",
            "author": "Stuart Russell, Peter Norvig",
            "justification_for_course": "The gold standard university AI reference covering agent architectures, search heuristics, probabilistic reasoning, and knowledge representation.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Cryptography and Network Security: Principles and Practice",
            "author": "William Stallings",
            "justification_for_course": "Essential text for the cybersecurity curriculum covering symmetric/asymmetric ciphers, public key infrastructure, and network defense architectures.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Deep Learning",
            "author": "Ian Goodfellow, Yoshua Bengio, Aaron Courville",
            "justification_for_course": "Comprehensive theoretical treatment of neural network representations, backpropagation dynamics, and generative modeling for advanced AICS semesters.",
            "difficulty_level": "Advanced"
        }
    ],
    "Bachelor of Business Administration (BBA)": [
        {
            "title": "Management: Tasks, Responsibilities, Practices",
            "author": "Peter F. Drucker",
            "justification_for_course": "Classic foundation for organizational leadership, corporate decision-making structures, and managerial economics in undergraduate business study.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Principles of Corporate Finance",
            "author": "Richard A. Brealey, Stewart C. Myers, Franklin Allen",
            "justification_for_course": "Standard university reference for capital budgeting, risk-return trade-offs, and balance sheet stewardship.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Marketing Management",
            "author": "Philip Kotler, Kevin Lane Keller",
            "justification_for_course": "The definitive curriculum guide for consumer behavior modeling, brand positioning, and modern omnichannel marketing strategies.",
            "difficulty_level": "Beginner"
        }
    ],
    "BBA - MBA (Integrated)": [
        {
            "title": "Strategic Management: Concepts and Cases",
            "author": "Fred R. David, Forest R. David",
            "justification_for_course": "Bridges undergraduate general management with postgraduate strategic positioning, industry competitive analysis, and corporate synergy execution.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Financial Statement Analysis and Security Valuation",
            "author": "Stephen H. Penman",
            "justification_for_course": "Essential for dual-degree candidates transitioning into corporate valuation, M&A due diligence, and capital markets analytics.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Competing in the Age of AI: Strategy and Leadership When Algorithms and Networks Run the World",
            "author": "Marco Iansiti, Karim R. Lakhani",
            "justification_for_course": "Tailored for IIT Patna's tech-forward integrated management curriculum, exploring digital operating models and AI-driven business scaling.",
            "difficulty_level": "Intermediate"
        }
    ],
    "BS - MS in Artificial Intelligence (AICS)": [
        {
            "title": "Pattern Recognition and Machine Learning",
            "author": "Christopher M. Bishop",
            "justification_for_course": "Rigorous Bayesian treatment of machine learning models essential for students aiming for advanced dual-degree master's research.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "The Web Application Hacker's Handbook: Finding and Exploiting Security Flaws",
            "author": "Dafydd Stuttard, Marcus Pinto",
            "justification_for_course": "Hands-on, rigorous reference for application security vulnerabilities, defensive engineering, and penetration testing.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Reinforcement Learning: An Introduction",
            "author": "Richard S. Sutton, Andrew G. Barto",
            "justification_for_course": "The seminal textbook on Markov decision processes, temporal difference learning, and policy gradients for graduate-level AI research.",
            "difficulty_level": "Advanced"
        }
    ],
    "Master of Business Administration (MBA)": [
        {
            "title": "Competitive Strategy: Techniques for Analyzing Industries and Competitors",
            "author": "Michael E. Porter",
            "justification_for_course": "Foundational MBA text introducing the Five Forces framework and generic competitive strategies applied in executive case studies.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Corporate Finance",
            "author": "Jonathan Berk, Peter DeMarzo",
            "justification_for_course": "Rigorous treatment of valuation, dividend policy, capital structure, and derivatives for executive finance decision making.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Organizational Behavior",
            "author": "Stephen P. Robbins, Timothy A. Judge",
            "justification_for_course": "Core postgraduate text analyzing interpersonal dynamics, organizational psychology, negotiation, and high-performance team leadership.",
            "difficulty_level": "Intermediate"
        }
    ],
    "MBA Gen AI & Project Management": [
        {
            "title": "A Guide to the Project Management Body of Knowledge (PMBOK Guide)",
            "author": "Project Management Institute (PMI)",
            "justification_for_course": "The global benchmark framework for agile sprints, waterfall lifecycles, risk management, and stakeholder governance.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Generative Deep Learning: Teaching Machines to Paint, Write, Compose, and Play",
            "author": "David Foster",
            "justification_for_course": "Provides project managers with the concrete technical intuition behind VAEs, GANs, Transformers, and diffusion pipelines.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Designing Data-Intensive Applications",
            "author": "Martin Kleppmann",
            "justification_for_course": "Crucial for tech project leaders orchestrating large-scale AI pipelines, distributed storage, and real-time streaming architectures.",
            "difficulty_level": "Advanced"
        }
    ],
    "MTech Artificial Intelligence and Data Science Engineering": [
        {
            "title": "Deep Learning",
            "author": "Ian Goodfellow, Yoshua Bengio, Aaron Courville",
            "justification_for_course": "Mandatory reference for graduate mathematical optimization, convolutional networks, attention mechanisms, and generative models.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Convex Optimization",
            "author": "Stephen Boyd, Lieven Vandenberghe",
            "justification_for_course": "Provides rigorous mathematical formulation for unconstrained/equality-constrained optimization fundamental to MTech thesis investigations.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Speech and Language Processing",
            "author": "Daniel Jurafsky, James H. Martin",
            "justification_for_course": "The definitive graduate guide for statistical natural language processing, transformer architectures, and computational linguistics.",
            "difficulty_level": "Advanced"
        }
    ],
    "MTech Computer Science and Engineering": [
        {
            "title": "Computer Architecture: A Quantitative Approach",
            "author": "John L. Hennessy, David A. Patterson",
            "justification_for_course": "Seminal graduate textbook on instruction-level parallelism, memory hierarchies, vector architectures, and datacenter hardware design.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Distributed Systems: Principles and Paradigms",
            "author": "Andrew S. Tanenbaum, Maarten van Steen",
            "justification_for_course": "Core postgraduate reference for consensus protocols (Paxos/Raft), fault tolerance, RPCs, and distributed shared memory.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Introduction to Automata Theory, Languages, and Computation",
            "author": "John E. Hopcroft, Rajeev Motwani, Jeffrey D. Ullman",
            "justification_for_course": "Rigorous theoretical foundation for decidability, Turing machines, complexity classes (P vs NP), and formal grammar analysis.",
            "difficulty_level": "Advanced"
        }
    ],
    "PhD": [
        {
            "title": "The Elements of Statistical Learning: Data Mining, Inference, and Prediction",
            "author": "Trevor Hastie, Robert Tibshirani, Jerome Friedman",
            "justification_for_course": "Indispensable doctoral-level reference for statistical inference, kernel methods, regularization, and non-parametric learning theory.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Research Methodology: Methods and Techniques",
            "author": "C.R. Kothari, Gaurav Garg",
            "justification_for_course": "Essential reference for research design, hypothesis formulation, experimental sampling rigor, and publication ethics for doctoral dissertations.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Information Theory, Inference and Learning Algorithms",
            "author": "David J.C. MacKay",
            "justification_for_course": "Profound interdisciplinary synthesis of Shannon entropy, coding theorems, Monte Carlo sampling, and probabilistic inference for PhD researchers.",
            "difficulty_level": "Advanced"
        }
    ],
    "Master of Science (MS)": [
        {
            "title": "Pattern Recognition and Machine Learning",
            "author": "Christopher M. Bishop",
            "justification_for_course": "Rigorous probabilistic and Bayesian foundation for MS-level machine learning and data analytics tracks.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Designing Data-Intensive Applications",
            "author": "Martin Kleppmann",
            "justification_for_course": "Covers scalable distributed storage, stream processing, and reliable system design for postgraduate CS/Data Science.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Deep Learning",
            "author": "Ian Goodfellow, Yoshua Bengio, Aaron Courville",
            "justification_for_course": "Core graduate reference for neural architectures, optimization, and representation learning.",
            "difficulty_level": "Advanced"
        }
    ],
    "Master of Computer Applications (MCA) - Joint IIIT Ranchi & IIT Patna": [
        {
            "title": "Introduction to Algorithms (CLRS)",
            "author": "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein",
            "justification_for_course": "Essential graduate algorithms reference for advanced software engineering and competitive systems design in MCA.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Database System Concepts",
            "author": "Abraham Silberschatz, Henry F. Korth, S. Sudarshan",
            "justification_for_course": "Core textbook for relational modeling, query optimization, and transaction concurrency in enterprise applications.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Operating System Concepts",
            "author": "Abraham Silberschatz, Peter B. Galvin, Greg Gagne",
            "justification_for_course": "Covers processes, virtual memory, file systems, and concurrency critical for MCA systems coursework.",
            "difficulty_level": "Intermediate"
        }
    ]
}


class BookRecommenderService:
    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._gemini_configured = False
        self._init_gemini()

    def _init_gemini(self):
        """Initializes Google Gemini client if API key is present."""
        api_key = settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY")
        if api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)
                self._gemini_configured = True
                logger.info("BookRecommenderService: Gemini client configured successfully.")
            except Exception as e:
                logger.warning(f"BookRecommenderService: Failed to configure Gemini: {e}")
                self._gemini_configured = False
        else:
            logger.info("BookRecommenderService: No GEMINI_API_KEY found, fallback catalog enabled.")

    def validate_course_input(self, user_course: str) -> Optional[str]:
        """
        Validates user course against CET programs using aliases and fuzzy matching.
        """
        if not user_course or not user_course.strip():
            return None

        clean_course = user_course.strip().upper()

        # Direct alias resolution (e.g. 'CSDA' -> 'BSc Computer Science...')
        if clean_course in COURSE_ALIASES:
            return COURSE_ALIASES[clean_course]

        # Exact match (case-insensitive) against valid CET courses
        for course in VALID_CET_COURSES:
            if clean_course == course.upper():
                return course

        # Fuzzy matching for typos/partial names
        matches = difflib.get_close_matches(
            user_course.strip().title(),
            VALID_CET_COURSES,
            n=1,
            cutoff=0.45
        )
        if matches:
            return matches[0]

        # Check if any alias matches on a word boundary or clean_course is a valid token of an alias
        for alias, full_course in COURSE_ALIASES.items():
            if re.search(rf"\b{re.escape(alias)}\b", clean_course):
                return full_course
            if len(clean_course) >= 3 and clean_course in alias.split():
                return full_course

        return None

    def get_supported_courses(self) -> List[Dict[str, Any]]:
        """Returns structured metadata for all verified CET IIT Patna programs."""
        program_order = [
            ("BSc Computer Science and Data Analytics (CSDA)", "CSDA", "UG / Bachelor of Science"),
            ("BSc Artificial Intelligence and Cyber Security (AICS)", "AICS", "UG / Bachelor of Science"),
            ("Bachelor of Business Administration (BBA)", "BBA", "UG / Management"),
            ("BBA - MBA (Integrated)", "BBA-MBA", "Integrated / Dual Degree"),
            ("BS - MS in Artificial Intelligence (AICS)", "BS-MS", "Integrated / AI Dual Degree"),
            ("Master of Science (MS)", "MS", "PG / Master of Science"),
            ("Master of Business Administration (MBA)", "MBA", "PG / Master of Business"),
            ("MBA Gen AI & Project Management", "MBA GenAI", "PG / Executive & Tech"),
            ("Master of Computer Applications (MCA) - Joint IIIT Ranchi & IIT Patna", "MCA (Joint)", "PG / Joint IIIT Ranchi & IIT Patna"),
            ("MTech Artificial Intelligence and Data Science Engineering", "MTech AI", "PG / Master of Technology"),
            ("MTech Computer Science and Engineering", "MTech CSE", "PG / Master of Technology"),
            ("PhD", "PhD", "Doctoral / Advanced Research")
        ]

        result = []
        for full_name, acronym, level in program_order:
            result.append({
                "name": full_name,
                "acronym": acronym,
                "level": level,
                "is_active": True
            })
        return result

    def get_gemini_book_recommendations(self, user_course: str) -> Dict[str, Any]:
        """
        Intercepts user query, validates the course, and calls Google Gemini API.
        Returns structured JSON with course name and recommended book array.
        """
        # Validate Course
        matched_course = self.validate_course_input(user_course)
        if not matched_course:
            return {
                "status": "error",
                "message": (
                    f"Sorry, '{user_course}' is not an active program at CET IIT Patna. "
                    "We only provide recommendations for supported programs (e.g. CSDA, AICS, BBA, MBA, MTech, PhD)."
                ),
                "supported_programs": sorted(list(VALID_CET_COURSES))
            }

        # Check Cache
        cache_key = matched_course.lower()
        if cache_key in self._cache:
            logger.info(f"Book recommendations cache hit for [{matched_course}]")
            return {
                "status": "success",
                "course": matched_course,
                "data": self._cache[cache_key],
                "source": "cache"
            }

        logger.info(f"Verified CET Program: [{matched_course}] — Requesting Gemini Book Recommendations...")

        # If Gemini is configured, attempt call
        api_key = settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY")
        if api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)

                # Initialize model using configured GEMINI_MODEL with fallback to gemini-2.5-flash
                prompt = f"""
You are an academic advisor at Indian Institute of Technology Patna (IIT Patna).
Recommend 3 essential, widely recognized core textbooks for a university student 
enrolled in the '{matched_course}' program.

Focus on foundational, highly reputed academic textbooks commonly used in IIT/NIT engineering and management curricula.
Provide clear justifications linking the textbook to this specific CET IIT Patna program curriculum.
"""
                model_name = settings.GEMINI_MODEL or 'gemini-2.5-flash'
                try:
                    model = genai.GenerativeModel(model_name)
                    response = model.generate_content(
                        prompt,
                        generation_config=genai.GenerationConfig(
                            response_mime_type="application/json",
                            response_schema=list[BookRecommendation],
                            temperature=0.2,
                        )
                    )
                except Exception as first_err:
                    if model_name != 'gemini-2.5-flash':
                        logger.warning(f"Model '{model_name}' failed for [{matched_course}]: {first_err}. Retrying with 'gemini-2.5-flash'.")
                        model_name = 'gemini-2.5-flash'
                        model = genai.GenerativeModel(model_name)
                        response = model.generate_content(
                            prompt,
                            generation_config=genai.GenerationConfig(
                                response_mime_type="application/json",
                                response_schema=list[BookRecommendation],
                                temperature=0.2,
                            )
                        )
                    else:
                        raise

                if response and response.text:
                    recommendations = json.loads(response.text)
                    if isinstance(recommendations, list) and len(recommendations) > 0:
                        self._cache[cache_key] = recommendations
                        return {
                            "status": "success",
                            "course": matched_course,
                            "data": recommendations,
                            "source": model_name
                        }
            except Exception as e:
                logger.warning(f"Gemini API call failed for [{matched_course}]: {e}. Falling back to verified institutional curriculum catalog.")

        # Fallback to curated high-quality syllabus textbooks if API is rate-limited or offline
        fallback_books = CURATED_COURSE_BOOKS.get(matched_course)
        if fallback_books:
            self._cache[cache_key] = fallback_books
            return {
                "status": "success",
                "course": matched_course,
                "data": fallback_books,
                "source": "curated-cet-curriculum"
            }

        return {
            "status": "error",
            "message": f"Could not generate recommendations for '{matched_course}'. Please try again."
        }


# Global singleton instance
book_recommender_service = BookRecommenderService()
