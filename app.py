# from flask import Flask, render_template, request, jsonify
# import fitz  # PyMuPDF for PDF processing
# import docx  # python-docx for DOCX processing
# import os
# from crewai import Agent, Task, Crew
# import warnings
# from crewai_tools import SerperDevTool
# from werkzeug.utils import secure_filename
# from dotenv import load_dotenv

# # Load environment variables
# load_dotenv()

# app = Flask(__name__)
# app.config['UPLOAD_FOLDER'] = 'uploads'
# app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
# app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'docx'}

# # Create upload folder if it doesn't exist
# os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# # Suppress warnings
# warnings.filterwarnings('ignore')

# def allowed_file(filename):
#     """Check if file extension is allowed"""
#     return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# def extract_text_from_pdf(file_path):
#     """Extracts text from a PDF file using PyMuPDF."""
#     try:
#         doc = fitz.open(file_path)
#         text = ""
#         for page in doc:
#             text += page.get_text()
#         doc.close()
#         return text
#     except Exception as e:
#         raise Exception(f"Error extracting PDF text: {str(e)}")

# def extract_text_from_docx(file_path):
#     """Extracts text from a DOCX file using python-docx."""
#     try:
#         doc = docx.Document(file_path)
#         fullText = []
#         for para in doc.paragraphs:
#             fullText.append(para.text)
#         return "\n".join(fullText)
#     except Exception as e:
#         raise Exception(f"Error extracting DOCX text: {str(e)}")

# def extract_text_from_resume(file_path):
#     """Determines file type and extracts text."""
#     if file_path.endswith(".pdf"):
#         return extract_text_from_pdf(file_path)
#     elif file_path.endswith(".docx"):
#         return extract_text_from_docx(file_path)
#     else:
#         return "Unsupported file format."

# def process_resume(resume_text, location):
#     """Process resume using CrewAI agents following the workflow diagram"""
    
#     try:
#         # Initialize search tool for job research
#         search_tool = SerperDevTool()
        
#         # AGENT 1: Resume Scorer (Check ATS Score)
#         resume_scorer = Agent(
#             role="Professional Resume Scorer & ATS Analyzer",
#             goal="Analyze the resume and provide an ATS score out of 10 with detailed feedback on strengths and areas for improvement.",
#             verbose=True,
#             backstory="""You are an expert ATS (Applicant Tracking System) analyzer and professional resume reviewer. 
#             With years of experience in recruitment and HR technology, you understand what makes a resume stand out to both 
#             automated systems and human recruiters. You analyze resumes for structure, keywords, formatting, and content quality."""
#         )
        
#         # AGENT 2: Resume Advisor (How to Improve Resume)
#         resume_advisor = Agent(
#             role="Professional Resume Writer & Editor",
#             goal="Based on the feedback from the Resume Scorer, improve the resume by correcting grammar, enhancing sentence structure, and providing actionable suggestions while preserving the original content.",
#             verbose=True,
#             backstory="""You are a professional resume writer with expertise in crafting compelling resumes that get results. 
#             You excel at improving grammar, sentence structure, and overall presentation while maintaining the candidate's 
#             authentic voice and experience. You focus on making resumes clear, concise, and impactful."""
#         )
        
#         # AGENT 3: Job Researcher (Provide Jobs)
#         job_researcher = Agent(
#             role="Senior Recruitment Consultant & Job Market Expert",
#             goal="Find the 5 most relevant, recently posted jobs based on the improved resume and location preference. Search platforms like LinkedIn, Naukri.com, and other job boards.",
#             tools=[search_tool],
#             verbose=True,
#             backstory="""You are a senior recruitment consultant with deep knowledge of the job market across various industries. 
#             You excel at matching candidates with the perfect opportunities by analyzing their skills and experience against 
#             current job market demands. You have access to job listings from LinkedIn, Naukri.com, and other major job boards, 
#             and you know how to find the most relevant and recent postings."""
#         )
        
#         # TASK 1: Check ATS Score
#         resume_scorer_task = Task(
#             description="""Analyze this resume and provide a comprehensive ATS score and feedback.
            
#             Please evaluate:
#             1. Overall ATS Score (out of 10)
#             2. Resume Structure and Organization
#             3. Keyword Optimization
#             4. Formatting and Readability
#             5. Content Quality (experience, skills, achievements)
#             6. Missing Sections (if any)
#             7. Strengths and Weaknesses
#             8. Specific Improvement Recommendations
            
#             Resume to analyze:
#             {resume_text}
            
#             Provide your analysis in a clear, structured format with the score prominently displayed.""",
#             expected_output="""A comprehensive analysis containing:
#             - Overall ATS Score (X/10)
#             - Detailed breakdown of strengths
#             - List of areas for improvement
#             - Specific recommendations for missing sections
#             - Keyword suggestions
#             All formatted in markdown for easy reading.""",
#             agent=resume_scorer,
#         )
        
#         # TASK 2: How to Improve Resume
#         resume_advisor_task = Task(
#             description="""Based on the ATS score and feedback received, improve this resume.
            
#             Your tasks:
#             1. Correct all grammatical errors and improve sentence structure
#             2. Enhance clarity and professional tone
#             3. Preserve all original content, dates, and factual information
#             4. Maintain the original section headers and structure
#             5. Improve bullet points for impact
#             6. Ensure ATS-friendly formatting
            
#             Focus on:
#             - Grammar and spelling corrections
#             - Better sentence construction
#             - Professional language
#             - Clear, concise descriptions
#             - Action-oriented language
            
#             DO NOT add fictional information or change factual details.
            
#             Original Resume:
#             {resume_text}""",
#             expected_output="""The enhanced resume in markdown format with:
#             - All grammar and spelling corrected
#             - Improved sentence structure
#             - Professional tone throughout
#             - Clear, impactful bullet points
#             - Original content and facts preserved
#             - All sections properly formatted""",
#             context=[resume_scorer_task],
#             agent=resume_advisor
#         )
        
#         # TASK 3: Provide Jobs (LinkedIn, Naukri, etc.)
#         job_research_task = Task(
#             description="""Find the 5 most relevant, recently posted jobs for this candidate.
            
#             Search criteria:
#             - Location: {location}
#             - Based on skills and experience from the enhanced resume
#             - Recently posted (within last 30 days preferred)
#             - From platforms: LinkedIn, Naukri.com, Indeed, and other job boards
            
#             For each job, provide:
#             1. Job Title
#             2. Company Name
#             3. Location
#             4. Salary Range (if available)
#             5. Key Requirements
#             6. Job Description Summary
#             7. Direct Link to Apply
#             8. Date Posted (if available)
            
#             Focus on quality matches that align with the candidate's experience level and skills.
            
#             Enhanced Resume (use this for matching):
#             The resume has been enhanced by the Resume Advisor with improved content.""",
#             expected_output="""A list of exactly 5 relevant job opportunities, each containing:
#             - Job Title and Company
#             - Location and Salary (if available)
#             - Brief description
#             - Key requirements
#             - Application link
#             - Posting date
            
#             Format as a numbered list in markdown with clear sections for each job.""",
#             context=[resume_advisor_task],
#             agent=job_researcher
#         )
        
#         # Create and run the crew
#         crew = Crew(
#             agents=[resume_scorer, resume_advisor, job_researcher],
#             tasks=[resume_scorer_task, resume_advisor_task, job_research_task],
#             verbose=True
#         )
        
#         # Kickoff the crew with inputs
#         result = crew.kickoff(inputs={
#             "resume": resume_text,
#             "resume_text": resume_text,
#             "location": location
#         })
        
#         # Extract outputs from each task
#         scorer_output = resume_scorer_task.output.raw_output.strip("```markdown").strip("```").strip()
#         advisor_output = resume_advisor_task.output.raw_output.strip("```markdown").strip("```").strip()
#         jobs_output = job_research_task.output.raw_output.strip("```markdown").strip("```").strip()
        
#         return {
#             'scorer': scorer_output,
#             'advisor': advisor_output,
#             'jobs': jobs_output
#         }
    
#     except Exception as e:
#         raise Exception(f"Error processing resume with AI agents: {str(e)}")

# @app.route('/')
# def index():
#     """Render the main upload page"""
#     return render_template('index.html')

# @app.route('/upload', methods=['POST'])
# def upload_file():
#     """Handle resume upload and processing"""
#     try:
#         # Validate file presence
#         if 'resume' not in request.files:
#             return jsonify({'error': 'No file uploaded'}), 400
        
#         file = request.files['resume']
#         location = request.form.get('location', 'India').strip()
        
#         # Validate file selection
#         if file.filename == '':
#             return jsonify({'error': 'No file selected'}), 400
        
#         # Validate file type
#         if not allowed_file(file.filename):
#             return jsonify({'error': 'Invalid file type. Only PDF and DOCX files are allowed.'}), 400
        
#         # Validate location
#         if not location:
#             return jsonify({'error': 'Please provide a location preference'}), 400
        
#         # Save file securely
#         filename = secure_filename(file.filename)
#         filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
#         file.save(filepath)
        
#         # Extract text from resume
#         print(f"Extracting text from {filename}...")
#         resume_text = extract_text_from_resume(filepath)
        
#         if not resume_text or len(resume_text.strip()) < 100:
#             os.remove(filepath)
#             return jsonify({'error': 'Could not extract sufficient text from resume. Please ensure the file is not corrupted or empty.'}), 400
        
#         print(f"Processing resume with AI agents for location: {location}")
        
#         # Process resume with CrewAI agents
#         results = process_resume(resume_text, location)
        
#         # Clean up uploaded file
#         os.remove(filepath)
#         print("Processing complete. File cleaned up.")
        
#         return jsonify({
#             'success': True,
#             'results': results
#         })
    
#     except Exception as e:
#         # Clean up file if it exists
#         if 'filepath' in locals() and os.path.exists(filepath):
#             os.remove(filepath)
        
#         print(f"Error: {str(e)}")
#         return jsonify({'error': str(e)}), 500

# @app.route('/health')
# def health_check():
#     """Health check endpoint"""
#     return jsonify({'status': 'healthy', 'message': 'AI Resume Enhancement API is running'})

# if __name__ == '__main__':
#     # Check for required environment variables
#     if not os.getenv('SERPER_API_KEY'):
#         print("WARNING: SERPER_API_KEY not found in environment variables!")
#         print("Please set it in .env file or export it: export SERPER_API_KEY=your_key_here")
    
#     app.run(debug=True, host='0.0.0.0', port=5000)

from flask import Flask, render_template, request, jsonify
import fitz  # PyMuPDF for PDF processing
import docx  # python-docx for DOCX processing
import os
from crewai import Agent, Task, Crew
import warnings
from crewai_tools import SerperDevTool
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'docx'}

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Suppress warnings
warnings.filterwarnings('ignore')

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def extract_text_from_pdf(file_path):
    """Extracts text from a PDF file using PyMuPDF."""
    try:
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
    except Exception as e:
        raise Exception(f"Error extracting PDF text: {str(e)}")

def extract_text_from_docx(file_path):
    """Extracts text from a DOCX file using python-docx."""
    try:
        doc = docx.Document(file_path)
        fullText = []
        for para in doc.paragraphs:
            fullText.append(para.text)
        return "\n".join(fullText)
    except Exception as e:
        raise Exception(f"Error extracting DOCX text: {str(e)}")

def extract_text_from_resume(file_path):
    """Determines file type and extracts text."""
    if file_path.endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.endswith(".docx"):
        return extract_text_from_docx(file_path)
    else:
        return "Unsupported file format."

def process_resume(resume_text, location):
    """Process resume using CrewAI agents following the workflow diagram"""
    
    try:
        # Initialize search tool for job research
        search_tool = SerperDevTool()
        
        # AGENT 1: Resume Scorer (Check ATS Score)
        resume_scorer = Agent(
            role="Professional Resume Scorer & ATS Analyzer",
            goal="Analyze the resume and provide an ATS score out of 10 with detailed feedback on strengths and areas for improvement.",
            verbose=True,
            backstory="""You are an expert ATS (Applicant Tracking System) analyzer and professional resume reviewer. 
            With years of experience in recruitment and HR technology, you understand what makes a resume stand out to both 
            automated systems and human recruiters. You analyze resumes for structure, keywords, formatting, and content quality."""
        )
        
        # AGENT 2: Resume Advisor (How to Improve Resume)
        resume_advisor = Agent(
            role="Professional Resume Writer & Editor",
            goal="Based on the feedback from the Resume Scorer, improve the resume by correcting grammar, enhancing sentence structure, and providing actionable suggestions while preserving the original content.",
            verbose=True,
            backstory="""You are a professional resume writer with expertise in crafting compelling resumes that get results. 
            You excel at improving grammar, sentence structure, and overall presentation while maintaining the candidate's 
            authentic voice and experience. You focus on making resumes clear, concise, and impactful."""
        )
        
        # AGENT 3: Job Researcher (Provide Jobs)
        job_researcher = Agent(
            role="Senior Recruitment Consultant & Job Market Expert",
            goal="Find the 5 most relevant, recently posted jobs based on the improved resume and location preference. Search platforms like LinkedIn, Naukri.com, and other job boards.",
            tools=[search_tool],
            verbose=True,
            backstory="""You are a senior recruitment consultant with deep knowledge of the job market across various industries. 
            You excel at matching candidates with the perfect opportunities by analyzing their skills and experience against 
            current job market demands. You have access to job listings from LinkedIn, Naukri.com, and other major job boards, 
            and you know how to find the most relevant and recent postings."""
        )
        
        # TASK 1: Check ATS Score
        resume_scorer_task = Task(
            description="""Analyze this resume and provide a comprehensive ATS score and feedback.
            
            Please evaluate:
            1. Overall ATS Score (out of 10)
            2. Resume Structure and Organization
            3. Keyword Optimization
            4. Formatting and Readability
            5. Content Quality (experience, skills, achievements)
            6. Missing Sections (if any)
            7. Strengths and Weaknesses
            8. Specific Improvement Recommendations
            
            Resume to analyze:
            {resume_text}
            
            Provide your analysis in a clear, structured format with the score prominently displayed.""",
            expected_output="""A comprehensive analysis containing:
            - Overall ATS Score (X/10)
            - Detailed breakdown of strengths
            - List of areas for improvement
            - Specific recommendations for missing sections
            - Keyword suggestions
            All formatted in markdown for easy reading.""",
            agent=resume_scorer,
        )
        
        # TASK 2: How to Improve Resume
        resume_advisor_task = Task(
            description="""Based on the ATS score and feedback received, improve this resume.
            
            Your tasks:
            1. Correct all grammatical errors and improve sentence structure
            2. Enhance clarity and professional tone
            3. Preserve all original content, dates, and factual information
            4. Maintain the original section headers and structure
            5. Improve bullet points for impact
            6. Ensure ATS-friendly formatting
            
            Focus on:
            - Grammar and spelling corrections
            - Better sentence construction
            - Professional language
            - Clear, concise descriptions
            - Action-oriented language
            
            DO NOT add fictional information or change factual details.
            
            Original Resume:
            {resume_text}""",
            expected_output="""The enhanced resume in markdown format with:
            - All grammar and spelling corrected
            - Improved sentence structure
            - Professional tone throughout
            - Clear, impactful bullet points
            - Original content and facts preserved
            - All sections properly formatted""",
            context=[resume_scorer_task],
            agent=resume_advisor
        )
        
        # TASK 3: Provide Jobs (LinkedIn, Naukri, etc.)
        job_research_task = Task(
            description="""Find the 5 most relevant, recently posted jobs for this candidate.
            
            Search criteria:
            - Location: {location}
            - Based on skills and experience from the enhanced resume
            - Recently posted (within last 30 days preferred)
            - From platforms: LinkedIn, Naukri.com, Indeed, and other job boards
            
            For each job, provide:
            1. Job Title
            2. Company Name
            3. Location
            4. Salary Range (if available)
            5. Key Requirements
            6. Job Description Summary
            7. Direct Link to Apply
            8. Date Posted (if available)
            
            Focus on quality matches that align with the candidate's experience level and skills.
            
            Enhanced Resume (use this for matching):
            The resume has been enhanced by the Resume Advisor with improved content.""",
            expected_output="""A list of exactly 5 relevant job opportunities, each containing:
            - Job Title and Company
            - Location and Salary (if available)
            - Brief description
            - Key requirements
            - Application link
            - Posting date
            
            Format as a numbered list in markdown with clear sections for each job.""",
            context=[resume_advisor_task],
            agent=job_researcher
        )
        
        # Create and run the crew
        crew = Crew(
            agents=[resume_scorer, resume_advisor, job_researcher],
            tasks=[resume_scorer_task, resume_advisor_task, job_research_task],
            verbose=True
        )
        
        # Kickoff the crew with inputs
        result = crew.kickoff(inputs={
            "resume": resume_text,
            "resume_text": resume_text,
            "location": location
        })
        
        # ============================================
        # FIXED: Extract outputs from each task
        # Changed from .raw_output to .raw
        # This works with newer CrewAI versions
        # ============================================
        try:
            # Try new API first (.raw)
            scorer_output = str(resume_scorer_task.output.raw).strip("```markdown").strip("```").strip()
            advisor_output = str(resume_advisor_task.output.raw).strip("```markdown").strip("```").strip()
            jobs_output = str(job_research_task.output.raw).strip("```markdown").strip("```").strip()
        except AttributeError:
            try:
                # Fallback to older API (.raw_output)
                scorer_output = str(resume_scorer_task.output.raw_output).strip("```markdown").strip("```").strip()
                advisor_output = str(resume_advisor_task.output.raw_output).strip("```markdown").strip("```").strip()
                jobs_output = str(job_research_task.output.raw_output).strip("```markdown").strip("```").strip()
            except AttributeError:
                # Last resort: just convert to string
                scorer_output = str(resume_scorer_task.output).strip("```markdown").strip("```").strip()
                advisor_output = str(resume_advisor_task.output).strip("```markdown").strip("```").strip()
                jobs_output = str(job_research_task.output).strip("```markdown").strip("```").strip()
        
        return {
            'scorer': scorer_output,
            'advisor': advisor_output,
            'jobs': jobs_output
        }
    
    except Exception as e:
        raise Exception(f"Error processing resume with AI agents: {str(e)}")

@app.route('/')
def index():
    """Render the main upload page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle resume upload and processing"""
    try:
        # Validate file presence
        if 'resume' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['resume']
        location = request.form.get('location', 'India').strip()
        
        # Validate file selection
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only PDF and DOCX files are allowed.'}), 400
        
        # Validate location
        if not location:
            return jsonify({'error': 'Please provide a location preference'}), 400
        
        # Save file securely
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract text from resume
        print(f"Extracting text from {filename}...")
        resume_text = extract_text_from_resume(filepath)
        
        if not resume_text or len(resume_text.strip()) < 100:
            os.remove(filepath)
            return jsonify({'error': 'Could not extract sufficient text from resume. Please ensure the file is not corrupted or empty.'}), 400
        
        print(f"Processing resume with AI agents for location: {location}")
        
        # Process resume with CrewAI agents
        results = process_resume(resume_text, location)
        
        # Clean up uploaded file
        os.remove(filepath)
        print("Processing complete. File cleaned up.")
        
        return jsonify({
            'success': True,
            'results': results
        })
    
    except Exception as e:
        # Clean up file if it exists
        if 'filepath' in locals() and os.path.exists(filepath):
            os.remove(filepath)
        
        print(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'AI Resume Enhancement API is running'})

if __name__ == '__main__':
    # Check for required environment variables
    if not os.getenv('SERPER_API_KEY'):
        print("WARNING: SERPER_API_KEY not found in environment variables!")
        print("Please set it in .env file or export it: export SERPER_API_KEY=your_key_here")
    
    app.run(debug=True, host='0.0.0.0', port=5000)