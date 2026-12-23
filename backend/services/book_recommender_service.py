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

# Curated IIT Patna standard textbooks for offline fallback and zero-failure SLA (8 books per program)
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
        },
        {
            "title": "Database System Concepts",
            "author": "Abraham Silberschatz, Henry F. Korth, S. Sudarshan",
            "justification_for_course": "Core reference for relational schema design, SQL query optimization, indexing, and transaction management essential for data analytics storage layers.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Designing Data-Intensive Applications",
            "author": "Martin Kleppmann",
            "justification_for_course": "Indispensable guide to distributed data systems, batch/stream processing, replication, and scalable analytics infrastructure covered in upper CSDA semesters.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Probability and Statistics for Engineering and the Sciences",
            "author": "Jay L. Devore",
            "justification_for_course": "Provides rigorous mathematical grounding in probability distributions, hypothesis testing, and regression analysis required in early CSDA quantitative courses.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow",
            "author": "Aurélien Géron",
            "justification_for_course": "Practical end-to-end engineering guide for building, evaluating, and deploying supervised and unsupervised machine learning pipelines.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Linear Algebra and Its Applications",
            "author": "Gilbert Strang",
            "justification_for_course": "Mastery of vector spaces, eigenvalues, SVD, and matrix decompositions underpins dimensionality reduction and modern data analytics.",
            "difficulty_level": "Beginner"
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
        },
        {
            "title": "Computer Networking: A Top-Down Approach",
            "author": "James F. Kurose, Keith W. Ross",
            "justification_for_course": "Builds deep protocol-level understanding of TCP/IP, DNS, TLS, and routing—essential prerequisites for network intrusion detection and cyber defense.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Computer Security: Principles and Practice",
            "author": "William Stallings, Lawrie Brown",
            "justification_for_course": "Covers operating system security, access control, malware analysis, software vulnerabilities, and security auditing aligned with AICS core modules.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Introduction to Algorithms (CLRS)",
            "author": "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein",
            "justification_for_course": "Foundational CS text required for graph search, dynamic programming, and computational complexity underlying both AI planning and cryptanalysis.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Pattern Recognition and Machine Learning",
            "author": "Christopher M. Bishop",
            "justification_for_course": "Rigorous probabilistic treatment of graphical models, Bayesian inference, and kernel methods for upper-level AICS machine learning coursework.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "The Web Application Hacker's Handbook",
            "author": "Dafydd Stuttard, Marcus Pinto",
            "justification_for_course": "Authoritative practical guide to web security testing, injection defenses, authentication hardening, and ethical penetration testing labs.",
            "difficulty_level": "Intermediate"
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
        },
        {
            "title": "Principles of Economics",
            "author": "N. Gregory Mankiw",
            "justification_for_course": "Clear, rigorous introduction to microeconomic market equilibrium and macroeconomic policy essential for first-year BBA coursework.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Financial Accounting",
            "author": "Robert Libby, Patricia Libby, Frank Hodge",
            "justification_for_course": "Builds practical fluency in interpreting income statements, cash flows, and financial ratios for managerial decision-making.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Organizational Behavior",
            "author": "Stephen P. Robbins, Timothy A. Judge",
            "justification_for_course": "Explores workplace motivation, team dynamics, conflict resolution, and organizational culture across modern enterprises.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Operations Management: Sustainability and Supply Chain Management",
            "author": "Jay Heizer, Barry Render, Chuck Munson",
            "justification_for_course": "Covers process design, quality control, inventory optimization, and supply chain logistics central to BBA operations tracks.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Statistics for Business and Economics",
            "author": "David R. Anderson, Dennis J. Sweeney, Thomas A. Williams",
            "justification_for_course": "Equips undergraduate business students with quantitative forecasting, sampling, and data-driven business decision frameworks.",
            "difficulty_level": "Intermediate"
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
        },
        {
            "title": "Marketing Management",
            "author": "Philip Kotler, Kevin Lane Keller",
            "justification_for_course": "Comprehensive reference spanning foundational marketing principles through postgraduate brand architecture and global market expansion.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Principles of Corporate Finance",
            "author": "Richard A. Brealey, Stewart C. Myers, Franklin Allen",
            "justification_for_course": "Provides continuity across UG and PG finance modules covering cost of capital, derivatives, and corporate restructuring.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Business Analytics: Data Analysis & Decision Making",
            "author": "S. Christian Albright, Wayne L. Winston",
            "justification_for_course": "Develops quantitative modeling, optimization, and spreadsheet/simulation analytics prized in IIT Patna's integrated management curriculum.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Supply Chain Management: Strategy, Planning, and Operation",
            "author": "Sunil Chopra",
            "justification_for_course": "Graduate-caliber treatment of network design, demand forecasting, and global supply chain resilience.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Managerial Economics and Business Strategy",
            "author": "Michael R. Baye, Jeffrey T. Prince",
            "justification_for_course": "Connects game theory, pricing strategies, and industrial organization directly to executive business decisions.",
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
        },
        {
            "title": "Artificial Intelligence: A Modern Approach",
            "author": "Stuart Russell, Peter Norvig",
            "justification_for_course": "Comprehensive foundation for undergraduate-to-graduate transition covering search, logic, planning, and probabilistic agents.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Deep Learning",
            "author": "Ian Goodfellow, Yoshua Bengio, Aaron Courville",
            "justification_for_course": "Core theoretical reference for representation learning, regularization, convolutional/recurrent architectures, and deep generative models.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Introduction to Modern Cryptography",
            "author": "Jonathan Katz, Yehuda Lindell",
            "justification_for_course": "Provides provable security foundations, formal cryptographic reductions, and modern protocol proofs required for MS-level cybersecurity research.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Convex Optimization",
            "author": "Stephen Boyd, Lieven Vandenberghe",
            "justification_for_course": "Equips BS-MS scholars with duality theory and numerical optimization techniques central to machine learning research.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Speech and Language Processing",
            "author": "Daniel Jurafsky, James H. Martin",
            "justification_for_course": "Authoritative reference for modern NLP, large language models, transformers, and sequence modeling.",
            "difficulty_level": "Intermediate"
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
        },
        {
            "title": "Marketing Management",
            "author": "Philip Kotler, Kevin Lane Keller",
            "justification_for_course": "Essential MBA framework for strategic brand equity, pricing analytics, digital growth, and global marketing management.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Financial Accounting for Executives and MBAs",
            "author": "Peter D. Easton, John J. Wild, Robert F. Halsey",
            "justification_for_course": "Focuses on executive-level financial reporting interpretation, earnings quality, and corporate governance.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Supply Chain Management: Strategy, Planning, and Operation",
            "author": "Sunil Chopra",
            "justification_for_course": "Standard postgraduate operations text for global supply chain optimization, risk pooling, and logistics strategy.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Data Science for Business",
            "author": "Foster Provost, Tom Fawcett",
            "justification_for_course": "Bridges analytics modeling with business ROI, helping MBA leaders frame data-driven strategic initiatives.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Valuation: Measuring and Managing the Value of Companies",
            "author": "Tim Koller, Marc Goedhart, David Wessels (McKinsey & Company)",
            "justification_for_course": "Gold-standard practitioner reference for DCF modeling, M&A synergies, and corporate value creation.",
            "difficulty_level": "Advanced"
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
        },
        {
            "title": "AI Engineering: Building Applications with Foundation Models",
            "author": "Chip Huyen",
            "justification_for_course": "Directly addresses production LLM evaluation, RAG architecture, prompt engineering, latency/cost trade-offs, and AI product lifecycles.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Project Management: A Systems Approach to Planning, Scheduling, and Controlling",
            "author": "Harold Kerzner",
            "justification_for_course": "Comprehensive postgraduate text on enterprise PMO maturity, earned value management, and complex program execution.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Inspired: How to Create Tech Products Customers Love",
            "author": "Marty Cagan",
            "justification_for_course": "Essential for product and project leaders shipping iterative AI-powered software products with cross-functional engineering teams.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Competing in the Age of AI",
            "author": "Marco Iansiti, Karim R. Lakhani",
            "justification_for_course": "Examines how executive teams redesign operating models, governance, and competitive moats around AI factories.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Designing Machine Learning Systems",
            "author": "Chip Huyen",
            "justification_for_course": "Covers MLOps, monitoring, data drift, and iterative deployment workflows vital for managing enterprise AI deliveries.",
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
        },
        {
            "title": "The Elements of Statistical Learning",
            "author": "Trevor Hastie, Robert Tibshirani, Jerome Friedman",
            "justification_for_course": "Rigorous graduate treatment of high-dimensional statistics, boosting, support vector machines, and model selection.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Pattern Recognition and Machine Learning",
            "author": "Christopher M. Bishop",
            "justification_for_course": "Core probabilistic modeling reference for variational inference, expectation-maximization, and Bayesian graphical models.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Reinforcement Learning: An Introduction",
            "author": "Richard S. Sutton, Andrew G. Barto",
            "justification_for_course": "Foundational graduate reference for sequential decision making, deep Q-learning, and policy optimization in autonomous AI systems.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Designing Data-Intensive Applications",
            "author": "Martin Kleppmann",
            "justification_for_course": "Essential engineering blueprint for distributed data pipelines, fault-tolerant storage, and large-scale data science systems.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Probabilistic Machine Learning: An Introduction",
            "author": "Kevin P. Murphy",
            "justification_for_course": "Modern encyclopedic graduate reference bridging classical statistical ML with deep neural architectures and uncertainty quantification.",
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
        },
        {
            "title": "Introduction to Algorithms (CLRS)",
            "author": "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein",
            "justification_for_course": "Essential reference for advanced graph algorithms, amortized analysis, randomized algorithms, and NP-completeness proofs.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Compilers: Principles, Techniques, and Tools (Dragon Book)",
            "author": "Alfred V. Aho, Monica S. Lam, Ravi Sethi, Jeffrey D. Ullman",
            "justification_for_course": "Definitive postgraduate text on lexical/syntax analysis, intermediate representations, code generation, and static optimization.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Operating Systems: Three Easy Pieces",
            "author": "Remzi H. Arpaci-Dusseau, Andrea C. Arpaci-Dusseau",
            "justification_for_course": "Deep systems-level coverage of virtualization, concurrency primitives, scheduling, and crash-consistent file systems.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Database Internals: A Deep Dive into How Distributed Data Systems Work",
            "author": "Alex Petrov",
            "justification_for_course": "Examines B-trees, LSM-trees, storage engines, and distributed consensus used in modern production databases.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Computer Networking: A Top-Down Approach",
            "author": "James F. Kurose, Keith W. Ross",
            "justification_for_course": "Authoritative reference for transport protocols, congestion control, SDN, and high-throughput network systems.",
            "difficulty_level": "Intermediate"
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
        },
        {
            "title": "Convex Optimization",
            "author": "Stephen Boyd, Lieven Vandenberghe",
            "justification_for_course": "Core mathematical toolkit for deriving convergence guarantees, Lagrangian duals, and scalable optimization algorithms in doctoral research.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "High-Dimensional Probability: An Introduction with Applications in Data Science",
            "author": "Roman Vershynin",
            "justification_for_course": "Provides concentration inequalities, random matrix theory, and sub-Gaussian bounds essential for theoretical AI/CS publications.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "The Craft of Research",
            "author": "Wayne C. Booth, Gregory G. Colomb, Joseph M. Williams",
            "justification_for_course": "Gold-standard guide for framing research problems, constructing persuasive academic arguments, and writing peer-reviewed papers and theses.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Causality: Models, Reasoning, and Inference",
            "author": "Judea Pearl",
            "justification_for_course": "Seminal doctoral reference on structural causal models, counterfactual reasoning, and causal discovery across sciences and AI.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Foundations of Machine Learning",
            "author": "Mehryar Mohri, Afshin Rostamizadeh, Ameet Talwalkar",
            "justification_for_course": "Rigorous theoretical coverage of PAC learning, Rademacher complexity, generalization bounds, and online learning theory.",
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
        },
        {
            "title": "All of Statistics: A Concise Course in Statistical Inference",
            "author": "Larry Wasserman",
            "justification_for_course": "Fast-paced, mathematically rigorous bridge covering probability, bootstrap, nonparametric inference, and graphical models for MS scholars.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Introduction to Algorithms (CLRS)",
            "author": "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein",
            "justification_for_course": "Graduate-ready reference for algorithm design, complexity analysis, and computational problem solving.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Linear Algebra Done Right",
            "author": "Sheldon Axler",
            "justification_for_course": "Deepens conceptual mastery of linear operators, inner-product spaces, and spectral theorems vital for MS quantitative research.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Convex Optimization",
            "author": "Stephen Boyd, Lieven Vandenberghe",
            "justification_for_course": "Provides the mathematical optimization backbone for graduate machine learning, signal processing, and systems research.",
            "difficulty_level": "Advanced"
        },
        {
            "title": "Research Methodology: Methods and Techniques",
            "author": "C.R. Kothari, Gaurav Garg",
            "justification_for_course": "Supports MS capstone and thesis execution with structured experimental design and literature synthesis practices.",
            "difficulty_level": "Beginner"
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
        },
        {
            "title": "Computer Networking: A Top-Down Approach",
            "author": "James F. Kurose, Keith W. Ross",
            "justification_for_course": "Essential reference for application-layer protocols, socket programming, and network security in modern distributed web apps.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Software Engineering: A Practitioner's Approach",
            "author": "Roger S. Pressman, Bruce R. Maxim",
            "justification_for_course": "Industry-standard guide to agile lifecycles, requirements engineering, architecture design, and automated quality assurance.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Clean Code: A Handbook of Agile Software Craftsmanship",
            "author": "Robert C. Martin",
            "justification_for_course": "Develops production-grade coding discipline, refactoring patterns, and maintainable object-oriented design for MCA capstone projects.",
            "difficulty_level": "Beginner"
        },
        {
            "title": "Design Patterns: Elements of Reusable Object-Oriented Software",
            "author": "Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides",
            "justification_for_course": "Classic Gang of Four software architecture reference for scalable enterprise application development.",
            "difficulty_level": "Intermediate"
        },
        {
            "title": "Designing Data-Intensive Applications",
            "author": "Martin Kleppmann",
            "justification_for_course": "Prepares MCA graduates for modern cloud-native backend engineering, distributed caching, and resilient microservice architectures.",
            "difficulty_level": "Advanced"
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

    def get_gemini_book_recommendations(self, user_course: str, count: int = 6, refresh: bool = False) -> Dict[str, Any]:
        """
        Intercepts user query, validates the course, and calls Google Gemini API.
        Returns structured JSON with course name and recommended book array.
        """
        target_count = max(3, min(12, int(count or 6)))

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

        # Check Cache (keyed by course + count) unless refresh is requested
        cache_key = f"{matched_course.lower()}::{target_count}"
        if not refresh and cache_key in self._cache:
            logger.info(f"Book recommendations cache hit for [{matched_course}] (count={target_count})")
            return {
                "status": "success",
                "course": matched_course,
                "data": self._cache[cache_key],
                "source": "cache"
            }

        logger.info(f"Verified CET Program: [{matched_course}] — Requesting {target_count} Gemini Book Recommendations...")

        # If Gemini is configured, attempt call
        api_key = settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY")
        if api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)

                # Initialize model using configured GEMINI_MODEL with fallback to gemini-2.5-flash
                prompt = f"""
You are an academic advisor at Indian Institute of Technology Patna (IIT Patna).
Recommend exactly {target_count} distinct, essential, widely recognized core textbooks for a university student 
enrolled in the '{matched_course}' program.

Ensure balanced coverage across core subjects and difficulty levels (Beginner, Intermediate, and Advanced) spanning the full curriculum.
Focus on foundational, highly reputed academic textbooks commonly used in IIT/NIT engineering and management curricula.
Provide clear, specific justifications linking each textbook to this CET IIT Patna program curriculum.
"""
                model_name = settings.GEMINI_MODEL or 'gemini-2.5-flash'
                try:
                    model = genai.GenerativeModel(model_name)
                    response = model.generate_content(
                        prompt,
                        generation_config=genai.GenerationConfig(
                            response_mime_type="application/json",
                            response_schema=list[BookRecommendation],
                            temperature=0.3 if refresh else 0.2,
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
                                temperature=0.3 if refresh else 0.2,
                            )
                        )
                    else:
                        raise

                if response and response.text:
                    recommendations = json.loads(response.text)
                    if isinstance(recommendations, list) and len(recommendations) > 0:
                        # Top up from curated catalog if the model returned fewer than requested
                        if len(recommendations) < target_count:
                            existing_titles = {b.get("title", "").strip().lower() for b in recommendations if isinstance(b, dict)}
                            for curated in CURATED_COURSE_BOOKS.get(matched_course, []):
                                if curated["title"].strip().lower() not in existing_titles:
                                    recommendations.append(curated)
                                    existing_titles.add(curated["title"].strip().lower())
                                if len(recommendations) >= target_count:
                                    break
                        recommendations = recommendations[:target_count]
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
            selected = fallback_books[:target_count]
            self._cache[cache_key] = selected
            return {
                "status": "success",
                "course": matched_course,
                "data": selected,
                "source": "curated-cet-curriculum"
            }

        return {
            "status": "error",
            "message": f"Could not generate recommendations for '{matched_course}'. Please try again."
        }


# Global singleton instance
book_recommender_service = BookRecommenderService()
