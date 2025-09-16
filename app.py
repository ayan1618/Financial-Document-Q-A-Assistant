# Financial Document Q&A Assistant
# Created for Soothsayer Analytics Internship Assignment
# This app processes financial documents and answers questions about them

import streamlit as st
import pandas as pd
import pdfplumber
import re
import os
from io import BytesIO

# Set page config
st.set_page_config(page_title="Financial Document Q&A", layout="wide")

# Title of the app
st.title("📊 Financial Document Q&A Assistant")
st.markdown("Upload your financial documents (PDF/Excel) and ask questions about the data!")

# Initialize session state to store extracted data
if 'extracted_data' not in st.session_state:
    st.session_state.extracted_data = None
if 'document_text' not in st.session_state:
    st.session_state.document_text = ""
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Function to extract text from PDF
def extract_pdf_data(pdf_file):
    """Extract text and tables from PDF file"""
    try:
        text_content = ""
        all_tables = []
        
        # Read PDF using pdfplumber
        with pdfplumber.open(pdf_file) as pdf:
            # Go through each page
            for page_num, page in enumerate(pdf.pages):
                # Extract text from page
                page_text = page.extract_text()
                if page_text:
                    text_content += f"\n--- Page {page_num + 1} ---\n"
                    text_content += page_text
                
                # Try to extract tables
                tables = page.extract_tables()
                if tables:
                    for table in tables:
                        # Convert table to dataframe
                        if table and len(table) > 0:
                            df = pd.DataFrame(table[1:], columns=table[0])
                            all_tables.append(df)
        
        return text_content, all_tables
    except Exception as e:
        st.error(f"Error reading PDF: {str(e)}")
        return None, None

# Function to extract data from Excel
def extract_excel_data(excel_file):
    """Extract data from Excel file"""
    try:
        # Read all sheets from Excel
        excel_data = pd.read_excel(excel_file, sheet_name=None)
        
        text_content = ""
        all_tables = []
        
        # Process each sheet
        for sheet_name, df in excel_data.items():
            text_content += f"\n--- Sheet: {sheet_name} ---\n"
            # Convert dataframe to string for text search
            text_content += df.to_string()
            # Store the dataframe for display
            all_tables.append(df)
        
        return text_content, all_tables
    except Exception as e:
        st.error(f"Error reading Excel: {str(e)}")
        return None, None

# Simple function to find financial values in text
def find_financial_values(text, keyword):
    """Search for financial values related to a keyword"""
    # Convert to lowercase for matching
    text_lower = text.lower()
    keyword_lower = keyword.lower()
    
    # Look for lines containing the keyword
    lines = text.split('\n')
    relevant_lines = []
    
    for line in lines:
        if keyword_lower in line.lower():
            # Try to find numbers in the line (simple regex for amounts)
            numbers = re.findall(r'[\d,]+\.?\d*', line)
            if numbers or keyword_lower in line.lower():
                relevant_lines.append(line.strip())
    
    return relevant_lines

# Function to answer questions about the financial data
def answer_question(question, text_data):
    """Simple Q&A system using keyword matching"""
    question_lower = question.lower()
    
    # Define keywords for common financial terms
    financial_keywords = {
        'revenue': ['revenue', 'sales', 'income', 'turnover'],
        'expense': ['expense', 'cost', 'expenditure', 'spending'],
        'profit': ['profit', 'earnings', 'net income', 'gross profit'],
        'asset': ['asset', 'assets', 'current asset', 'fixed asset'],
        'liability': ['liability', 'liabilities', 'debt', 'payable'],
        'cash': ['cash', 'cash flow', 'cash and cash equivalents'],
        'equity': ['equity', 'shareholder', 'stockholder']
    }
    
    # Check which financial term the user is asking about
    found_results = []
    for main_term, keywords in financial_keywords.items():
        for keyword in keywords:
            if keyword in question_lower:
                # Find relevant lines in the document
                results = find_financial_values(text_data, keyword)
                if results:
                    found_results.extend(results[:3])  # Limit to top 3 results
                    break
    
    # If no specific keyword found, do a general search
    if not found_results:
        # Extract main words from question
        words = question.split()
        for word in words:
            if len(word) > 3:  # Skip short words
                results = find_financial_values(text_data, word)
                if results:
                    found_results.extend(results[:2])
    
    # Prepare the answer
    if found_results:
        answer = "Based on the document, here's what I found:\n\n"
        for i, result in enumerate(found_results[:5], 1):  # Show max 5 results
            answer += f"{i}. {result}\n"
    else:
        answer = "I couldn't find specific information about that in the document. Try asking about revenue, expenses, profit, assets, or other financial terms."
    
    return answer

# Sidebar for file upload
with st.sidebar:
    st.header("📁 Upload Document")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Choose a PDF or Excel file",
        type=['pdf', 'xlsx', 'xls'],
        help="Upload financial statements like Income Statement, Balance Sheet, or Cash Flow"
    )
    
    # Process button
    if uploaded_file is not None:
        if st.button("Process Document", type="primary"):
            with st.spinner("Processing document..."):
                # Check file type and extract data
                if uploaded_file.type == "application/pdf":
                    text, tables = extract_pdf_data(uploaded_file)
                else:  # Excel file
                    text, tables = extract_excel_data(uploaded_file)
                
                if text:
                    st.session_state.document_text = text
                    st.session_state.extracted_data = tables
                    st.success("✅ Document processed successfully!")
                else:
                    st.error("Failed to process document")
    
    # Show document info if processed
    if st.session_state.document_text:
        st.divider()
        st.info(f"📄 Document loaded\n\nText length: {len(st.session_state.document_text)} characters")

# Main content area
if st.session_state.document_text:
    # Create two columns
    col1, col2 = st.columns([1, 1])
    
    # Left column - Display extracted data
    with col1:
        st.header("📋 Extracted Financial Data")
        
        # Show tables if available
        if st.session_state.extracted_data:
            for i, table in enumerate(st.session_state.extracted_data):
                if isinstance(table, pd.DataFrame) and not table.empty:
                    st.subheader(f"Table {i+1}")
                    # Display first 10 rows
                    st.dataframe(table.head(10), use_container_width=True)
                    
                    # Show info about the table
                    st.caption(f"Rows: {len(table)}, Columns: {len(table.columns)}")
        
        # Option to show raw text
        with st.expander("View Raw Text (First 2000 characters)"):
            st.text(st.session_state.document_text[:2000])
    
    # Right column - Q&A Interface
    with col2:
        st.header("💬 Ask Questions")
        
        # Example questions
        st.markdown("**Example questions:**")
        example_questions = [
            "What is the total revenue?",
            "Show me the expenses",
            "What are the profit details?",
            "What are the total assets?"
        ]
        for ex in example_questions:
            st.caption(f"• {ex}")
        
        # Question input
        user_question = st.text_input(
            "Enter your question:",
            placeholder="Ask about revenue, expenses, profit, etc."
        )
        
        # Submit button
        if st.button("Get Answer", type="primary"):
            if user_question:
                # Get answer
                with st.spinner("Finding answer..."):
                    answer = answer_question(user_question, st.session_state.document_text)
                
                # Add to chat history
                st.session_state.chat_history.append({
                    "question": user_question,
                    "answer": answer
                })
                
                # Clear the input (this doesn't work directly in Streamlit, but good practice)
                user_question = ""
        
        # Display chat history
        if st.session_state.chat_history:
            st.divider()
            st.subheader("Chat History")
            
            # Show latest first
            for i, chat in enumerate(reversed(st.session_state.chat_history)):
                with st.container():
                    # User question
                    st.markdown(f"**🙋 You:** {chat['question']}")
                    # Bot answer
                    st.markdown(f"**🤖 Assistant:** {chat['answer']}")
                    st.divider()

else:
    # Welcome message when no document is uploaded
    st.info("👈 Please upload a financial document (PDF or Excel) from the sidebar to get started!")
    
    # Instructions
    with st.expander("📖 How to use this app"):
        st.markdown("""
        1. **Upload Document**: Use the sidebar to upload a PDF or Excel file containing financial data
        2. **Process**: Click the 'Process Document' button to extract data
        3. **View Data**: Check the extracted tables and text on the left side
        4. **Ask Questions**: Type your questions about the financial data on the right side
        5. **Get Answers**: The system will search the document and provide relevant information
        
        **Supported Questions:**
        - Revenue and sales information
        - Expense details
        - Profit and earnings
        - Assets and liabilities
        - Cash flow information
        - Any other financial metrics in the document
        """)

# Footer
st.divider()
st.caption("💼 Financial Document Q&A Assistant - Created for Soothsayer Analytics Internship")
st.caption("Note: This is a simple keyword-based system. For production use, consider implementing advanced NLP models.")

# Placeholder for Ollama integration (for future enhancement)
# TODO: Integrate Ollama for better natural language understanding
# def query_ollama(question, context):
#     """Placeholder for Ollama integration"""
#     # This would connect to local Ollama instance
#     # ollama_url = "http://localhost:11434/api/generate"
#     # model = "llama2" or any other local model
#     pass