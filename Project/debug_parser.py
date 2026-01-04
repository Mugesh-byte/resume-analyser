import os
import sys
# Make sure we can import from current dir
sys.path.append(os.getcwd())
from resume_parser import parse_resume

resume_dir = "resumes"
print("Starting debug...")
for filename in os.listdir(resume_dir):
    print(f"File: {filename}")
    path = os.path.join(resume_dir, filename)
    if os.path.isfile(path):
        print(f"Parsing {path}...")
        try:
            res = parse_resume(path)
            print(f"Result for {filename}: {res is not None}")
            if res:
                print(f"Name: {res.get('name')}")
        except Exception as e:
            print(f"EXCEPTION for {filename}: {e}")
print("Done debug.")
