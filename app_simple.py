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
import time
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


def check_rate_limit(operation_name: str) -> tuple[bool, str]:
    """
    Check if enough time has passed since last AI operation.
    Returns (can_proceed, error_message)
    """
    RATE_LIMIT_SECONDS = 60
    
    # Initialize last operation time in session state
    if f"last_{operation_name}_time" not in st.session_state:
        return True, ""
    
    last_time = st.session_state[f"last_{operation_name}_time"]
    time_elapsed = time.time() - last_time
    
    if time_elapsed < RATE_LIMIT_SECONDS:
        remaining = int(RATE_LIMIT_SECONDS - time_elapsed)
        return False, f"⏳ Please wait {remaining} seconds before making another request."
    
    return True, ""


def record_operation(operation_name: str):
    """Record the timestamp of an AI operation."""
    st.session_state[f"last_{operation_name}_time"] = time.time()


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


def validate_edit_request(edit_instructions: str) -> tuple[bool, str]:
    """
    Validate if the edit request is related to document editing.
    Returns (is_valid, error_message)
    """
    if not edit_instructions.strip():
        return False, "Please provide editing instructions"
    
    # Use AI to validate the request
    validation_prompt = """You are a validator for document editing requests.

Your task is to determine if the user's request is related to editing, updating, or modifying a document.

VALID requests include:
- Formatting changes (add bold, change heading levels, adjust spacing, etc.)
- Content modifications (fix typos, rewrite sections, improve clarity, etc.)
- Structural changes (reorganize sections, adjust hierarchy, etc.)
- Style adjustments (make more concise, change tone, etc.)
- Section-specific edits (e.g., "update the Web Platform section", "fix links in Desktop Platform")

INVALID requests include:
- Unrelated questions (e.g., "What's the weather?", "Tell me a joke")
- General conversation attempts
- Requests to write completely new unrelated content
- Attempts to use this as a general chatbot

User request: {request}

Respond with ONLY "VALID" or "INVALID" followed by a brief reason.
Format: VALID|reason or INVALID|reason"""

    prompt = ChatPromptTemplate.from_template(validation_prompt)
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0,
    )
    
    chain = prompt | llm | StrOutputParser()
    result = chain.invoke({"request": edit_instructions})
    
    parts = result.split("|", 1)
    is_valid = parts[0].strip().upper() == "VALID"
    reason = parts[1].strip() if len(parts) > 1 else ""
    
    if not is_valid:
        return False, f"Your request is not related to updating the formatted document. {reason}"
    
    return True, ""


def update_mdx_with_ai(current_mdx: str, edit_instructions: str) -> str:
    """
    Update existing MDX content based on user instructions.
    Only modifies what the user asks for, preserving everything else.
    """
    
    prompt_template = """You are an expert technical editor working with MDX-formatted documentation.

Your task is to update the existing MDX document based on the user's specific request.

IMPORTANT INSTRUCTIONS:
1. Read the user's edit request carefully
2. Make ONLY the changes they requested
3. Keep all other content and formatting EXACTLY as is
4. Do NOT reformat or restructure parts of the document that weren't mentioned
5. Maintain proper MDX syntax and frontmatter
6. Preserve the document's overall structure and organization
7. If the user mentions a specific section, only modify that section

CURRENT MDX DOCUMENT:
{current_mdx}

USER'S EDIT REQUEST:
{edit_instructions}

OUTPUT:
Provide the complete updated MDX document with only the requested changes applied."""

    prompt = ChatPromptTemplate.from_template(prompt_template)
    
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0.2,  # Low temperature for consistent, focused edits
    )
    
    chain = prompt | llm | StrOutputParser()
    
    result = chain.invoke({
        "current_mdx": current_mdx,
        "edit_instructions": edit_instructions
    })
    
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
                # Check rate limit
                can_proceed, error_msg = check_rate_limit("convert")
                if not can_proceed:
                    st.warning(error_msg)
                else:
                    # Extract text from PDF
                    text = extract_pdf_text(uploaded_file.read())
                    if text.strip():
                        # Convert to MDX using AI
                        try:
                            mdx_output = convert_to_mdx(text)
                            st.session_state.output_mdx = mdx_output
                            record_operation("convert")  # Record the operation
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
            placeholder="e.g., Make all section headings bold, Fix typos in Web Platform section, Add more detail to macOS Fundamentals...",
            height=100,
            key="edit_instructions"
        )
        
        if st.button("Update with AI"):
            if not st.session_state.output_mdx:
                st.warning("Convert a PDF first")
            else:
                edit_instructions = st.session_state.get("edit_instructions", "")
                
                if not edit_instructions.strip():
                    st.warning("Please provide editing instructions")
                else:
                    # Check rate limit
                    can_proceed, error_msg = check_rate_limit("update")
                    if not can_proceed:
                        st.warning(error_msg)
                    else:
                        # Validate the request first
                        is_valid, validation_error = validate_edit_request(edit_instructions)
                        
                        if not is_valid:
                            st.error(validation_error)
                        else:
                            try:
                                # Perform the update
                                updated_mdx = update_mdx_with_ai(
                                    st.session_state.output_mdx,
                                    edit_instructions
                                )
                                st.session_state.output_mdx = updated_mdx
                                record_operation("update")  # Record the operation
                                st.success("✅ Document updated!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error during update: {str(e)}")
    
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
