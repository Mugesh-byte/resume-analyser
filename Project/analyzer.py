import csv
import os
import json
import time
import google.generativeai as genai
from google.api_core import exceptions
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Gemini
try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY not found in environment variables.")
        model = None
    else:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
except Exception as e:
    print(f"Error initializing Gemini: {e}")
    model = None

def evaluate_candidate(resume_text, job_description):
    """
    Evaluates a candidate against a job description using Gemini.
    """
    if not model:
        print("Gemini model not initialized.")
        return {"match_score": 0, "reasoning": "Gemini model unavailable.", "missing_skills": []}
        
    system_prompt = """
    You are an expert technical recruiter. You will be given a Job Description and a Resume.
    Your task is to evaluate the candidate's suitability for the role.
    
    Return a valid JSON object with:
    - match_score: (integer) 0 to 100 representing the fit.
    - reasoning: (string) A concise explanation of why this score was given, highlighting key matches and missing requirements.
    - missing_skills: (list of strings) Important skills from the JD that are missing in the resume.
    """
    
    user_content = f"""
    ### JOB DESCRIPTION:
    {job_description}
    
    ### RESUME:
    {resume_text}
    """
    
    retries = 3
    for attempt in range(retries):
        try:
            full_prompt = f"{system_prompt}\n\nUSER CONTENT:\n{user_content}"
            
            response = model.generate_content(
                full_prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            
            content = response.text
            return json.loads(content)

        except exceptions.ResourceExhausted as e:
            wait_time = (attempt + 1) * 10 # Linear backoff: 10, 20, 30 seconds
            print(f"Quota exceeded, waiting {wait_time}s... (Attempt {attempt+1}/{retries})")
            time.sleep(wait_time)
        except Exception as e:
            # Check for 429 in string representation if strictly not catching ResourceExhausted class
            if "429" in str(e):
                 wait_time = (attempt + 1) * 10
                 print(f"Quota exceeded (429), waiting {wait_time}s... (Attempt {attempt+1}/{retries})")
                 time.sleep(wait_time)
            else:
                print(f"Error calling Gemini API for evaluation: {e}")
                return {"match_score": 0, "reasoning": f"Error: {e}", "missing_skills": []}
    
    return {"match_score": 0, "reasoning": "Error: Quota exceeded after retries", "missing_skills": []}

def analyze_candidates(candidates_data, job_description, threshold=0):
    """
    candidates_data: List of dicts, must contain 'raw_text'
    job_description: String text
    threshold: Minimum score to be considered 'eligible'
    """
    results = []
    
    print(f"Analyzing {len(candidates_data)} candidates with Gemini...")
    
    for cand in candidates_data:
        # Evaluate
        eval_result = evaluate_candidate(cand.get('raw_text', ''), job_description)
        
        # Merge results
        cand['match_score'] = eval_result.get('match_score', 0)
        cand['reasoning'] = eval_result.get('reasoning', '')
        cand['missing_skills'] = ", ".join(eval_result.get('missing_skills', []))
        
        # Determine eligibility
        is_eligible = cand['match_score'] >= threshold
        cand['eligible'] = "Yes" if is_eligible else "No"
        
        results.append(cand)
        time.sleep(5) # Avoid rate limits
            
    # Sort by Score Descending
    results.sort(key=lambda x: x['match_score'], reverse=True)
    return results

def export_to_csv(data, filename="eligible_candidates.csv"):
    if not data:
        print("No data to export.")
        return

    # Normalize fields for CSV (handle lists, etc if necessary)
    # The current data structure seems flat enough (skills is string joined previously)
    # But just in case 'education' or 'experience' are complex list of objs, we might want to flatten or ignore them for CSV.
    # For now, we'll dump what we have. Complex objects in CSV might look ugly.
    
    # Let's ensure inconsistent keys don't break DictWriter by getting all possible keys
    all_keys = set()
    for item in data:
        all_keys.update(item.keys())
    
    keys = list(all_keys)
    # Sort for consistency, maybe prioritize some columns
    priority_cols = ['name', 'match_score', 'eligible', 'email', 'skills', 'reasoning']
    sorted_keys = [k for k in priority_cols if k in keys] + [k for k in keys if k not in priority_cols]

    with open(filename, 'w', newline='', encoding='utf-8') as output_file:
        dict_writer = csv.DictWriter(output_file, fieldnames=sorted_keys)
        dict_writer.writeheader()
        dict_writer.writerows(data)
    print(f"Exported {len(data)} candidates to {filename}")

