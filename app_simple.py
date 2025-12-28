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
                text = extract_pdf_text(uploaded_file.read())
                if text.strip():
                    st.session_state.output_mdx = text
                    st.rerun()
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
            
            # Copy to clipboard - reads current value from widget (includes user edits)
            escaped = st.session_state.output_mdx.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
            components.html(f"""
                <button onclick="navigator.clipboard.writeText(`{escaped}`).then(() => this.innerText = '✅ Copied!')">
                    📋 Copy to Clipboard
                </button>
            """, height=40)
        else:
            st.info("Output will appear here after conversion")


if __name__ == "__main__":
    main()
