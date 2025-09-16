# Financial Document Q&A Assistant

A simple web application to process financial documents and answer questions about them.

## Setup Instructions

1. Clone this repository:
```bash
git clone <your-repo-url>
cd financial-qa-app
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

## How to Run

Start the Streamlit app:
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage Steps

1. **Upload Document**: Click on "Browse files" in the sidebar and select a PDF or Excel file with financial data
2. **Process**: Click the "Process Document" button to extract the data
3. **View Data**: The extracted tables and text will appear on the left side
4. **Ask Questions**: Type your question in the text box on the right side (e.g., "What is the revenue?")
5. **Get Answers**: Click "Get Answer" to search the document for relevant information

## Supported File Types
- PDF files (.pdf)
- Excel files (.xlsx, .xls)

## Example Questions
- What is the total revenue?
- Show me the expenses
- What are the profit details?
- What are the total assets?

## Features
- Extract text and tables from financial documents
- Simple keyword-based Q&A system
- Display extracted data in table format
- Chat history to track questions and answers

## Note
This is a basic implementation using keyword matching. For better accuracy, consider integrating with Ollama or other NLP models.

## Requirements
- Python 3.8+
- Streamlit
- pandas
- pdfplumber
