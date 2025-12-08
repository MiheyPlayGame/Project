# HTML Site Generator using Hugging Face Models

A Python program that generates complete HTML event pages using Hugging Face language models. The program takes an event description as input and automatically creates a beautiful, styled HTML page with title, about section, rules, and registration form. The generated site includes a live web server that handles form submissions and provides an AI assistant to answer questions about the collected data.

## Features

- **HTML Template Blocks**: Pre-defined templates for title, about, rules, and registration form sections
- **Smart Content Generation**: Uses pattern matching first, then enhances with AI models for reliable, high-quality content
- **Automatic Information Extraction**: Intelligently extracts event title, subtitle, date, and location from descriptions
- **Text Quality Validation**: Built-in gibberish filtering and validation ensures clean, readable content
- **Beautiful Styling**: Modern, responsive design with gradient backgrounds and clean layouts
- **Automatic Browser Opening**: Opens the generated website in your default browser automatically
- **Form Submission Handling**: Live web server captures and stores form submissions in JSON format
- **AI Assistant**: Query the collected form data with natural language questions (e.g., "How many +1s are there?")
- **Real-time Data Analysis**: Get instant statistics and insights about registrations

## Installation

1. Install Python 3.8 or higher

2. Install required packages:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the program:

```bash
python site_generator.py
```

When prompted, enter a description of your event. For example:

```
Tech Conference 2024 - A two-day technology conference featuring
talks on AI, machine learning, and software development.
Date: 15/03/2024, Location: San Francisco Convention Center.
Join us for networking, workshops, and keynote speeches from industry leaders.
```

The program will:

1. Extract key information (title, date, location) using intelligent pattern matching
2. Generate about section content from your description with AI enhancement
3. Generate event rules with validation to ensure quality
4. Create a complete HTML page with all sections populated
5. Start a web server on `http://localhost:5000`
6. Automatically open the website in your browser

**Note**: The system uses a hybrid approach - it first extracts information using reliable pattern matching, then enhances it with AI when appropriate. All generated text is validated and filtered to ensure quality and readability.

The generated HTML file will be saved as `generated_site.html` in the current directory.

### Form Submissions

When visitors fill out the registration form on the website, their responses are automatically saved to `form_responses.json`. The form includes:

- Full Name
- Email Address
- Phone Number (optional)
- Additional Comments (optional)

### Querying the AI Assistant

Use the helper script to ask questions about the collected form data:

```bash
python query_assistant.py "How many +1s are there?"
python query_assistant.py "How many total registrations?"
python query_assistant.py "Who registered?"
python query_assistant.py "How many email addresses?"
```

Or use the API directly:

```bash
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "How many +1s are there?"}'
```

### API Endpoints

The web server provides the following endpoints:

- `GET /` - Serves the generated HTML page
- `POST /submit` - Handles form submissions
- `POST /api/query` - AI assistant endpoint for querying form data
- `GET /api/stats` - Get statistics and all form responses

## Project Structure

```
.
├── site_generator.py          # Main program with Hugging Face model integration
├── query_assistant.py         # Helper script to query the AI assistant
├── requirements.txt           # Python dependencies
├── generated_site.html        # Output file (generated after running)
├── form_responses.json        # Stored form submissions (generated after submissions)
├── constructor/               # Template files
│   ├── layout-template.html  # Main layout template
│   ├── base-styles.css       # Base CSS styles
│   └── blocks/               # Form field templates
│       ├── text-field.html
│       ├── email-field.html
│       ├── textarea-field.html
│       └── submit-row.html
└── README.md                 # This file
```

## Customization

### Changing the Model

You can modify the model used in `site_generator.py`:

```python
generator = SiteGenerator(model_name="gpt2")
```

Popular alternatives:

- `"distilgpt2"` - Smaller, faster model
- `"gpt2-medium"` - Larger, more capable model
- `"microsoft/DialoGPT-medium"` - Better for conversational content

### Modifying Templates

Edit the templates in the `constructor/` folder to customize the HTML structure and styling:

- `layout-template.html` - Main page structure
- `base-styles.css` - CSS styling
- `blocks/*.html` - Individual form field templates

### Changing Server Port

To change the server port, modify the `start_server()` function call in `main()`:

```python
server_thread = threading.Thread(target=start_server, args=(8080,), daemon=True)
```

## Used Technologies

### Core Technologies

- **Python 3.8+** - Programming language
- **Hugging Face Transformers** - AI model library for text generation
- **PyTorch** - Deep learning framework (backend for transformers)
- **Flask** - Lightweight web framework for handling form submissions and API endpoints

### Libraries & Tools

- **transformers** - Hugging Face library for loading and using pre-trained language models
- **torch** - PyTorch for neural network operations
- **accelerate** - Library for optimizing model loading and inference
- **sentencepiece** - Text tokenization library
- **flask** - Web server framework for handling HTTP requests
- **requests** - HTTP library for API calls (used in query_assistant.py)
- **webbrowser** - Python standard library for opening URLs in the browser
- **threading** - Python standard library for running the server in parallel
- **json** - Python standard library for data serialization

### AI/ML Components

- **GPT-2** (default model) - Pre-trained language model for text generation
- **AutoTokenizer** - Automatic tokenizer selection from Hugging Face
- **AutoModelForCausalLM** - Automatic model loading for causal language modeling

### Web Technologies

- **HTML5** - Markup language for page structure
- **CSS3** - Styling and responsive design
- **JavaScript** - Client-side form submission handling (AJAX/Fetch API)

## Requirements

- Python 3.8+
- transformers library (>=4.30.0)
- torch (PyTorch) (>=2.0.0)
- accelerate (>=0.20.0)
- sentencepiece (>=0.1.99)
- flask (>=2.3.0)
- requests (>=2.31.0)

## How It Works

### Content Generation Strategy

The site generator uses a **hybrid approach** to ensure reliable, high-quality content:

1. **Pattern Matching First**: Extracts information directly from your event description using regex patterns and text analysis
2. **AI Enhancement**: Optionally enhances extracted content using Hugging Face models when appropriate
3. **Quality Validation**: All generated text is filtered and validated to remove gibberish, repeated characters, and nonsensical patterns
4. **Fallback Mechanisms**: Falls back to sensible defaults if AI generation fails or produces low-quality output

This approach ensures that:

- Content is always readable and meaningful
- The system works even if AI models fail or produce gibberish
- Generated content is relevant to your event description
- Text quality is maintained through multiple validation layers

## Notes

- The first run will download the model (can be several hundred MB)
- Generation may take a few moments depending on your hardware
- For better performance, consider using a GPU (modify `device=-1` to `device=0` in the code)
- The web server runs in the background and will continue until you press Ctrl+C
- Form responses are stored in `form_responses.json` in JSON format
- The AI assistant analyzes form data to answer questions about registrations, +1s, and statistics
- Text generation includes built-in gibberish filtering to ensure quality output

## Troubleshooting

### Server won't start

- Make sure port 5000 is not already in use
- Check that Flask is installed: `pip install flask`

### Browser doesn't open

- The website will still be accessible at `http://localhost:5000`
- Manually open the URL in your browser

### AI assistant returns errors

- Make sure the server is running
- Check that `form_responses.json` exists and contains valid JSON
- Verify the query format matches the expected patterns

### Generated content seems off or contains gibberish

- The system includes built-in gibberish filtering, but if you encounter issues:
  - Try providing a more detailed event description
  - Check that your event description includes clear information (title, date, location)
  - The system prioritizes pattern matching, so well-structured descriptions work best
  - If AI enhancement produces poor results, the system automatically falls back to pattern-matched content

### Model loading issues

- If the model fails to load, the system will fall back to pattern-based extraction
- Ensure you have sufficient disk space (models can be several hundred MB)
- Check your internet connection for the initial model download
- Consider using a smaller model like `"distilgpt2"` if you have limited resources
