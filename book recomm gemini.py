import os
import json
import difflib
import google.generativeai as genai
import typing_extensions as typing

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
    "Master of Business Administration (MBA)",
    "MBA Gen AI & Project Management",
    "MTech Artificial Intelligence and Data Science Engineering",
    "MTech Computer Science and Engineering",
    "PhD"
}

# Course Acronym / Code Mapping
COURSE_ALIASES = {
    "CSDA": "BSc Computer Science and Data Analytics (CSDA)",
    "AICS": "BSc Artificial Intelligence and Cyber Security (AICS)",
    "BBA": "Bachelor of Business Administration (BBA)",
    "MBA": "Master of Business Administration (MBA)",
}

# ==========================================
# 2. Gemini API & Schema Configuration
# ==========================================

# Configure Gemini Client
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

# Define strict JSON schema matching Pydantic / TypedDict standards
class BookRecommendation(typing.TypedDict):
    title: str
    author: str
    justification_for_course: str
    difficulty_level: str

# ==========================================
# 3. Course Validation Logic
# ==========================================

def validate_course_input(user_course: str) -> str | None:
    """Validates user course against CET programs using aliases and fuzzy matching."""
    clean_course = user_course.strip().upper()
    
    # Direct alias resolution (e.g., 'CSDA' -> 'BSc Computer Science...')
    if clean_course in COURSE_ALIASES:
        return COURSE_ALIASES[clean_course]
    
    # Fuzzy matching for typos/partial names
    matches = difflib.get_close_matches(
        user_course.title(), 
        VALID_CET_COURSES, 
        n=1, 
        cutoff=0.5 
    )
    return matches[0] if matches else None

# ==========================================
# 4. Gemini Recommendation Engine (Course-Wise)
# ==========================================

def get_gemini_book_recommendations(user_course: str) -> dict:
    """
    Intercepts user query, validates the course, and calls Google Gemini API.
    Returns structured JSON with course name and recommended book array.
    """
    # Validate Course
    matched_course = validate_course_input(user_course)
    if not matched_course:
        return {
            "status": "error",
            "message": f"Sorry, '{user_course}' is not an active program at CET IIT Patna. We only provide recommendations for supported programs."
        }
        
    print(f"✅ Verified CET Program: [{matched_course}]")
    print("Calling Google Gemini API...")

    # Initialize Gemini model
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    prompt = f"""
    You are an academic advisor at Indian Institute of Technology Patna (IIT Patna).
    Recommend 3 essential, widely recognized core textbooks for a university student 
    enrolled in the '{matched_course}' program.
    
    Focus on foundational, highly reputed academic textbooks commonly used in IIT/NIT engineering and management curricula.
    """

    try:
        # Generate content with enforced JSON schema
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=list[BookRecommendation],
                temperature=0.2, # Low temperature for factual consistency
            )
        )
        
        # Parse guaranteed JSON response
        recommendations = json.loads(response.text)
        
        return {
            "status": "success",
            "course": matched_course,
            "data": recommendations
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": f"Gemini API execution error: {str(e)}"
        }

# ==========================================
# 5. Execution Test Suite
# ==========================================
if __name__ == "__main__":
    
    print("--- Test 1: Course Alias (CSDA) ---")
    res1 = get_gemini_book_recommendations(user_course="CSDA")
    print(json.dumps(res1, indent=2))

    print("\n--- Test 2: Typo Handling in Course Name ---")
    res2 = get_gemini_book_recommendations(user_course="bchelor of busines admin")
    print(json.dumps(res2, indent=2))

    print("\n--- Test 3: Unsupported Program (MBBS) ---")
    res3 = get_gemini_book_recommendations(user_course="MBBS Medicine")
    print(json.dumps(res3, indent=2))