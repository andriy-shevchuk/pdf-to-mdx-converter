# PDF to MDX Converter 📄✨

An AI-powered web application that converts PDF documents to well-structured MDX (Markdown + JSX) format using OpenAI's GPT-4o-mini. Built with Streamlit and LangChain.

## 🌟 Features

- **PDF Upload & Extraction**: Upload PDF files and extract text with PyMuPDF for better formatting preservation
- **AI-Powered Conversion**: Convert extracted text to clean, well-structured MDX format with proper:
  - Frontmatter metadata
  - Hierarchical headings
  - Formatted lists and bullet points
  - Links and code blocks
  - Tables
- **AI-Powered Editing**: Refine converted documents with natural language instructions
- **Validation Guard**: Prevents unrelated requests from being processed
- **Rate Limiting**: 60-second cooldown between AI operations to prevent abuse
- **Copy to Clipboard**: Easy one-click copying of the converted MDX
- **Live Preview**: View converted MDX with syntax highlighting and line numbers

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key

### Local Installation

1. **Clone the repository**
   ```bash
   cd streamlit/pdf-to-mdx-converter
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your OpenAI API key**
   
   Create a `.env` file in the project root:
   ```bash
   OPENAI_API_KEY=sk-your-api-key-here
   ```
   
   Or export it as an environment variable:
   ```bash
   export OPENAI_API_KEY=sk-your-api-key-here
   ```

4. **Run the app**
   ```bash
   streamlit run app_simple.py
   ```

5. **Open in browser**
   
   The app will automatically open at `http://localhost:8501`

## 📦 Dependencies

- **streamlit** (>=1.28.0) - Web UI framework
- **langchain-community** (>=0.0.20) - Document loading
- **langchain-openai** (>=0.0.5) - OpenAI integration
- **langchain-core** (>=0.1.0) - Core LangChain utilities
- **pymupdf** (>=1.23.0) - PDF text extraction

## 🎯 Usage

### Converting a PDF

1. Click **"Browse files"** and select your PDF document
2. Click **"Convert PDF"** button
3. Wait for the AI to process and convert your document
4. View the converted MDX in the output panel with line numbers
5. Click **"Copy to Clipboard"** to copy the result

### Editing with AI

1. After converting a PDF, enter editing instructions in the text area
2. Examples:
   - "Make all section headings bold"
   - "Fix typos in the Web Platform section"
   - "Add more detail to macOS Fundamentals"
   - "Change the Engineering heading to level 2"
3. Click **"Update with AI"** button
4. The AI will apply only the requested changes while preserving the rest

### Rate Limiting

- Each AI operation (Convert or Update) has a 60-second cooldown
- If you try to use it too soon, you'll see a countdown message
- This prevents API abuse and manages costs

## 🔒 Security

- ✅ **No hardcoded secrets** - API keys are loaded from environment variables or secrets
- ✅ **Input validation** - AI validates edit requests to prevent misuse
- ✅ **XSS prevention** - Proper escaping of user content in HTML
- ✅ **Rate limiting** - Prevents abuse of AI operations
- ✅ **Iframe isolation** - Clipboard functionality runs in isolated context

## 🌐 Deploying to Streamlit Cloud

### Step 1: Prepare Your Repository

1. Create a GitHub repository
2. Push your code (make sure `.env` is in `.gitignore`)

### Step 2: Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io/)
2. Click **"New app"**
3. Connect your GitHub repository
4. Select `app_simple.py` as the main file path
5. Click **"Deploy"**

### Step 3: Add Secrets

1. In your deployed app settings, go to **"Secrets"**
2. Add your OpenAI API key:
   ```toml
   OPENAI_API_KEY = "sk-your-actual-key-here"
   ```
3. Save and your app will restart automatically

### Step 4: Share Your App

Your app will be available at:
```
https://your-username-app-name.streamlit.app
```

## 📝 MDX Output Format

The converter produces MDX files with:

```mdx
---
title: "Document Title"
description: "Brief description"
---

# Main Heading

Content with **bold** and *italic* formatting.

## Section Heading

- Bullet point 1
- Bullet point 2
  - Nested item

### Subsection

1. Numbered list
2. Another item

[Link text](https://example.com)

\`\`\`javascript
// Code blocks with syntax highlighting
const example = "code";
\`\`\`
```

## 🛠️ Technical Architecture

### Document Processing Pipeline

1. **PDF Upload** → Streamlit file uploader stores file in session
2. **Text Extraction** → PyMuPDFLoader extracts text with layout preservation
3. **AI Conversion** → GPT-4o-mini converts to MDX using structured prompt
4. **Display** → Streamlit code component shows formatted output
5. **Copy** → JavaScript clipboard API enables one-click copying

### AI Prompts

- **Conversion Prompt**: Detailed MDX formatting guidelines with examples
- **Validation Prompt**: Checks if edit requests are document-related
- **Update Prompt**: Surgical edits with preservation of unchanged content

### Rate Limiting

- Session-based tracking using Streamlit session state
- Separate limits for convert and update operations
- Real-time countdown feedback to users

## 🔧 Configuration

### Streamlit Configuration

Edit `.streamlit/config.toml` to customize:

```toml
[server]
maxUploadSize = 200  # Maximum PDF size in MB

[theme]
primaryColor = "#4CAF50"  # Customize colors
backgroundColor = "#FFFFFF"
```

### AI Model Configuration

In `app_simple.py`, you can adjust:

```python
llm = ChatOpenAI(
    model="gpt-4o-mini",  # or "gpt-4o" for better quality
    temperature=0.3,       # Lower = more consistent
)
```

## 📊 Cost Considerations

- **GPT-4o-mini**: ~$0.15 per 1M input tokens, ~$0.60 per 1M output tokens
- **Rate limiting**: Helps control costs (60s between operations)
- **Typical conversion**: ~$0.01-0.05 per medium-sized PDF


## 📄 License

This project is open source and available under the MIT License.

## 🐛 Troubleshooting

### "No extractable text found"
- Your PDF might be scanned images. Consider using OCR preprocessing.

### "Rate limit exceeded"
- Wait 60 seconds between AI operations.
- The countdown shows remaining time.

### "Error: API key not found"
- Make sure `OPENAI_API_KEY` is set in environment or Streamlit secrets.

### Slow conversion
- Large PDFs take longer to process.
- Consider upgrading to `gpt-4o` for better quality but slightly higher cost.

## 📧 Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

Made with ❤️ using Streamlit and OpenAI

