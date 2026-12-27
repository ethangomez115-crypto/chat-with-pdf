# Chat With PDF

A local-first Streamlit app that extracts text from a PDF and lets you ask questions about it using a locally running Ollama model.

## Features
- Upload PDF documents
- Extract text page by page with pypdf
- Ask questions grounded in extracted document text
- Uses Ollama locally; no hosted AI API key required
- Clear warning when the PDF contains no extractable text

## Requirements
- Python 3.10+
- Ollama installed and running
- A model downloaded in Ollama (example: `ollama pull llama3.2`)

## Run
```bash
ollama serve
ollama pull llama3.2
pip install -r requirements.txt
streamlit run app.py
``

Choose the same model name in the sidebar. Large PDFs are split into text chunks and only the most relevant chunks are sent with each question.

## Privacy
The app processes the PDF locally and sends selected extracted text to your local Ollama service. Do not upload confidential documents to a public hosting service.

## Limitations
Scanned image-only PDFs need OCR, which is not included. Model answers can be incorrect; verify important information against the source document.

## License
MIT