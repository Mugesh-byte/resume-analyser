import os
import sqlite3
import json
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from resume_parser import parse_resume
from analyzer import analyze_candidates

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max limit

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_results_to_db(results):
    """
    Saves analysis results to the SQLite database.
    """
    try:
        conn = sqlite3.connect('resumes.db')
        cursor = conn.cursor()
        
        for cand in results:
            # Serialize complex types to JSON strings for storage
            skills_str = json.dumps(cand.get('skills', [])) if isinstance(cand.get('skills'), list) else str(cand.get('skills', ''))
            education_str = json.dumps(cand.get('education', []))
            internships_str = json.dumps(cand.get('internships', []))
            courses_str = json.dumps(cand.get('courses_completed', []))
            
            cursor.execute("""
                INSERT INTO candidates (
                    name, email, skills, educational_qualification, 
                    internships, courses_completed, match_score, 
                    eligible, reasoning, missing_skills
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                cand.get('name', 'Unknown'),
                cand.get('email', ''),
                skills_str,
                education_str,
                internships_str,
                courses_str,
                cand.get('match_score', 0),
                cand.get('eligible', 'No'),
                cand.get('reasoning', ''),
                cand.get('missing_skills', '')
            ))
            
        conn.commit()
        conn.close()
        print(f"Saved {len(results)} candidates to database.")
    except Exception as e:
        print(f"Error saving to database: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resumes' not in request.files:
        return jsonify({'error': 'No resume files provided'}), 400
    
    files = request.files.getlist('resumes')
    job_description = request.form.get('job_description', '')
    threshold = float(request.form.get('threshold', 20.0))

    if not job_description:
        return jsonify({'error': 'Job description is required'}), 400

    parsed_candidates = []
    
    # Process each file
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            try:
                # Parse the resume
                data = parse_resume(file_path)
                if data:
                    data['filename'] = filename # Track filename
                    parsed_candidates.append(data)
            except Exception as e:
                print(f"Error parsing {filename}: {e}")
            finally:
                # Clean up uploaded file to save space? 
                # For now let's keep them or delete? Let's keep them for debugging or delete?
                # The user didn't specify. I'll delete them to keep the server clean.
                try:
                    os.remove(file_path)
                except:
                    pass

    if not parsed_candidates:
        return jsonify({'error': 'No valid resumes could be parsed'}), 400

    # Analyze candidates
    results = analyze_candidates(parsed_candidates, job_description, threshold=threshold)
    
    # Save to database
    save_results_to_db(results)
    
    return jsonify({
        'status': 'success',
        'results': results,
        'total_parsed': len(parsed_candidates)
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
