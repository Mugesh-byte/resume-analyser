# Gemini Resume Analyzer

This project now uses Google's Gemini models for more accurate resume parsing and evaluation.

## Setup

1.  **Install Google Generative AI Library**:
    ```bash
    pip install google-generativeai
    ```

2.  **Set API Key**:
    You must set the `GEMINI_API_KEY` environment variable. You can get an API key from [Google AI Studio](https://aistudio.google.com/).
    
    *Windows (PowerShell)*:
    ```powershell
    $env:GEMINI_API_KEY = "your_api_key_here"
    ```
    
    *Command Prompt*:
    ```cmd
    set GEMINI_API_KEY=your_api_key_here
    ```

    Or add it to your `.env` file:
    ```
    GEMINI_API_KEY=your_api_key_here
    ```

## Usage

Run the main script:

```bash
python main.py --dir resumes --job job.txt
```

## Features

- **Parsing**: Extracts structured data (Name, Email, Skills, Experience, Education) using Gemini 2.5 Flash.
- **Evaluation**: Performs specific comparison of the resume against the job description, providing a `match_score` (0-100) and detailed `reasoning`.

## Files

- `resume_parser.py`: Contains the logic for Gemini interactions for parsing.
- `analyzer.py`: Contains the logic for Gemini interactions for evaluation.
- `main.py`: Entry point for the analyzer.
