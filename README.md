# AutoDoc AI – Multi-Agent Document Intelligence System

AutoDoc AI is a multi-agent, LLM-powered document automation system designed to intelligently process, summarize, and distribute insights from PDF documents. It integrates NLP, OCR, and task-planning agents to automate end-to-end document workflows.

The system combines AI-driven summarization, memory persistence, and automated report generation to reduce manual effort in document analysis and reporting.



##  Key Capabilities

• Multi-Agent Architecture (Planner, Executor, Memory, Aggregator)  
• Intelligent Task Planning based on user input  
• PDF Text Extraction with OCR fallback (Tesseract + Poppler)  
• LLM-based Summarization using Google FLAN-T5  
• Context Memory Storage using JSON persistence  
• Automated Report Generation (PDF, DOCX, PPTX)  
• Gmail API Integration for automated report delivery  
• Interactive Streamlit UI for user-friendly operation  


##  System Architecture

AutoDoc AI follows a modular agent-based architecture:

-Planner Agent
Determines execution steps dynamically based on the task.

-Executor Agent 
Handles OCR, text cleaning, summarization, and LLM inference.

-Memory Module 
Stores intermediate outputs to maintain workflow state.

-Aggregator Module
Combines results and exports structured reports.



##  Tech Stack

• Python  
• Transformers (Hugging Face)  
• Streamlit  
• PDFPlumber  
• Tesseract OCR  
• Google Gmail API  
• FPDF  
• python-docx  
• python-pptx  


##  Workflow

1. Upload PDF documents  
2. Provide task instructions  
3. Agent plans execution steps  
4. Text extraction + OCR (if needed)  
5. LLM summarization  
6. Structured report generation  
7. Export & email delivery  



##  Installation

Install dependencies:

pip install -r requirements.txt

Run the application:

streamlit run app.py



##  Security Note

Sensitive files such as credentials, tokens, and memory logs are excluded using `.gitignore` to ensure security and privacy.



##  Author

Rachita Nanda  
Data Science & Machine Learning Enthusiast  
AI | NLP | Generative AI | Automation Systems
