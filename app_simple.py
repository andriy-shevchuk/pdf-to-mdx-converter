"""
AI Documentation Migration Prototype
=====================================
A simple Streamlit UI prototype for converting PDF to MDX format.

Run with: streamlit run app.py
"""

import streamlit as st
import streamlit.components.v1 as components
import tempfile
import os
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


def extract_pdf_text(file_bytes: bytes) -> str:
    """Extract text from PDF bytes using LangChain's PyMuPDFLoader."""
    # PyMuPDFLoader requires a file path, so we need to create a temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
        tmp_file.write(file_bytes)
        tmp_path = tmp_file.name
    
    try:
        # PyMuPDFLoader often has better text extraction and formatting preservation
        loader = PyMuPDFLoader(tmp_path)
        documents = loader.load()
        
        # Extract text from all pages
        # Each document has .page_content and .metadata (with page number)
        text_parts = [doc.page_content for doc in documents]
        return "\n\n".join(text_parts)
    finally:
        # Clean up temporary file
        os.unlink(tmp_path)


def convert_to_mdx(pdf_text: str) -> str:
    """Convert PDF text to MDX format using OpenAI."""
    
    prompt_template = """You are an expert technical writer specializing in converting documentation to MDX format.

Your task is to convert the following PDF text into well-structured MDX (Markdown + JSX) format.

MDX FORMATTING GUIDELINES:
1. Use proper Markdown headings (# for h1, ## for h2, etc.)
2. Preserve all hierarchical structure with proper indentation
3. Convert bullet points to proper Markdown lists (-, *, or numbered)
4. Format links as [text](url)
5. Use code blocks with language identifiers where appropriate
6. Add frontmatter with metadata at the top:
   ---
   title: "Document Title"
   description: "Brief description"
   ---
7. Use **bold** for emphasis and *italic* for secondary emphasis
8. Preserve any tables using Markdown table syntax
9. Keep the content clear, readable, and well-organized
10. Remove any PDF artifacts or formatting issues

PDF TEXT:
{pdf_text}

OUTPUT:
Convert the above text to clean, well-structured MDX format. Ensure all lists, headings, and content hierarchy are properly formatted."""

    prompt = ChatPromptTemplate.from_template(prompt_template)
    
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0.3,
    )
    
    chain = prompt | llm | StrOutputParser()
    
    result = chain.invoke({"pdf_text": pdf_text})
    
    return result


def main():
    st.set_page_config(page_title="PDF → MDX Migration", layout="wide")

    # Make code blocks scrollable
    st.markdown("""
        <style>
        div[data-testid="stCode"] {
            max-height: 600px;
            overflow-y: auto;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Initialize session state (use widget key directly)
    if "output_mdx" not in st.session_state:
        st.session_state.output_mdx = ""
    
    # Header
    st.title("📄 PDF → MDX Migration Prototype")
    st.caption("Convert Confluence PDF exports to MDX format. This is a UI prototype.")
    
    # Two columns layout
    col_left, col_right = st.columns([3, 7])
    
    # LEFT: Upload & Extract
    with col_left:
        st.subheader("1. Upload PDF")
        uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])
        
        if st.button("Convert PDF", type="primary"):
            if uploaded_file:
                # Extract text from PDF
                text = extract_pdf_text(uploaded_file.read())
                if text.strip():
                    # Convert to MDX using AI
                    try:
                        mdx_output = convert_to_mdx(text)
                        st.session_state.output_mdx = mdx_output
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
                else:
                    st.warning("No extractable text found (might be scanned)")
            else:
                st.warning("Please upload a PDF first")
        
        st.divider()
        st.subheader("2. Edit Instructions")
        st.text_area(
            "Describe edits for AI",
            placeholder="e.g., Fix formatting, add code blocks...",
            height=100,
        )
        
        if st.button("Update with AI"):
            if st.session_state.output_mdx:
                st.session_state.output_mdx += "\n\nUpdated successfully"
                st.rerun()
            else:
                st.warning("Convert a PDF first")
    
    # RIGHT: Output
    with col_right:
        st.subheader("3. Output MDX")
        
        if st.session_state.output_mdx:
            # Editable output area - widget key syncs with session state automatically
            st.code(
                st.session_state.output_mdx,
                language="markdown",
                line_numbers=True
            )
            
            # Copy to clipboard - with proper escaping for security
            import json
            content_json = json.dumps(st.session_state.output_mdx)
            # Prevent script injection by escaping closing script tags
            content_json = content_json.replace('</', '<\\/')
            components.html(f"""
<button id="copyBtn" onclick="copyText()">📋 Copy to Clipboard</button>
<script>
const textToCopy = {content_json};
function copyText() {{
    navigator.clipboard.writeText(textToCopy).then(() => {{
        document.getElementById('copyBtn').innerText = '✅ Copied!';
        setTimeout(() => {{
            document.getElementById('copyBtn').innerText = '📋 Copy to Clipboard';
        }}, 1500);
    }});
}}
</script>
            """, height=40)
        else:
            st.info("Output will appear here after conversion")


if __name__ == "__main__":
    main()
