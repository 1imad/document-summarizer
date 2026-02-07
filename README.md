# Doc Summarizer

Doc Summarizer is a Python application for converting PDF documents to Markdown and JSON, then summarizing their content using advanced chunking and LLM-based techniques. It is designed to help users quickly extract and understand key information from large documents.

## Features
- Convert PDFs to Markdown and JSON formats
- Summarize document content using LLMs (Ollama integration)
- Custom chunking and prompt engineering for improved summaries
- Upload and process documents via the `uploads` directory

## Folder Structure
```
app.py
requirements.txt
uploads/
utils/
  converter/
    pdf_to_markdown_grobid.py
    pdf-json.py
    pdf-markdown.py
  summarizer/
    chunking.py
    config.py
    ollama.py
    prompts.py
    service.py
    text.py
```

## Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/doc-summarizer.git
   cd doc-summarizer
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure environment variables:
   - Copy `.env.example` to `.env` and update as needed.

## Usage
Run the main application:
```bash
uvicorn app:app --reload
```

## Requirements
- Python 3.13+
- See `requirements.txt` for dependencies

## Contributing
Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## License
This project is licensed under the MIT License.
