import os
import argparse
from resume_parser import parse_resume
from analyzer import analyze_candidates, export_to_csv
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def run():
    parser = argparse.ArgumentParser(description="Resume Analyzer with Google Gemini")
    parser.add_argument("--dir", help="Directory containing resumes", required=True)
    parser.add_argument("--job", help="Path to text file containing Job Description", required=True)
    parser.add_argument("--threshold", help="Minimum match score (0-100)", type=float, default=20.0)
    parser.add_argument("--output", help="Output CSV output filename", default="eligible_candidates.csv")
    
    args = parser.parse_args()
    
    resume_dir = args.dir
    jd_path = args.job
    
    if not os.path.exists(resume_dir):
        print(f"Directory {resume_dir} not found.")
        return
        
    if not os.path.exists(jd_path):
        print(f"Job description file {jd_path} not found.")
        return

    # Read Job Description
    with open(jd_path, 'r', encoding='utf-8') as f:
        job_description = f.read()

    candidates = []
    
    print("Parsing resumes...")
    
    for filename in os.listdir(resume_dir):
        file_path = os.path.join(resume_dir, filename)
        if os.path.isfile(file_path):
            
            data = parse_resume(file_path)
                
            if data:
                # Normalize skills format for CSV if it's a list
                if isinstance(data.get('skills'), list):
                    data['skills'] = ", ".join(data['skills'])
                candidates.append(data)
        
        # Enforce rate limit delay between files regardless of success
        import time
        print("Waiting 10s to respect API rate limits...")
        time.sleep(10)
    
    if not candidates:
        print("No valid resumes found.")
        return

    print("Analyzing and Ranking...")
    
    # Analyze candidates (uses Gemini internally now)
    final_results = analyze_candidates(candidates, job_description, threshold=args.threshold)
    
    # Filter for display (but we keep all in results usually, let's just count eligible)
    eligible_results = [r for r in final_results if r.get('eligible') == "Yes"]
    
    print("--------------------------------------------------")
    print(f"Total Candidates: {len(candidates)}")
    print(f"Eligible Candidates: {len(eligible_results)}")
    print("--------------------------------------------------")
    for res in final_results: # Show all, maybe? Or just eligible? The user usually wants to see the top ones.
        # Let's show top 5 or all if small count
        print(f"{res.get('name')} ({res.get('match_score')}%) - {res.get('email')}")
        print(f"   Reasoning: {res.get('reasoning')}")

    # Store in SQL Database
    try:
        import sqlite3
        import json
        conn = sqlite3.connect('resumes.db')
        cursor = conn.cursor()

        print(f"Storing {len(eligible_results)} eligible candidates to SQL database...")

        for cand in eligible_results:
            name = cand.get('name')
            email = cand.get('email')
            skills = cand.get('skills') # Already joined to string
            
            # Serialize complex fields
            inter = cand.get('internships', [])
            if isinstance(inter, list):
                internships = json.dumps(inter)
            else:
                internships = str(inter)
                
            courses = cand.get('courses_completed', [])
            if isinstance(courses, list):
                courses_completed = ", ".join(courses)
            else:
                courses_completed = str(courses)

            edu = cand.get('education', [])
            if isinstance(edu, list):
                educational_qualification = json.dumps(edu)
            else:
                 educational_qualification = str(edu)

            cursor.execute("""
                INSERT INTO candidates (name, skills, email, internships, courses_completed, educational_qualification)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, skills, email, internships, courses_completed, educational_qualification))

        conn.commit()
        conn.close()
        print("Database update complete.")

    except Exception as e:
        print(f"Error updating database: {e}")

    # Prepare data for CSV
    export_to_csv(final_results, args.output)

if __name__ == "__main__":
    run()
