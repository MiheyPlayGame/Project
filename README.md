# HTML Site Generator using Hugging Face Models

A Python program that generates complete HTML event pages using Hugging Face language models. The program takes an event description as input and automatically creates a beautiful, styled HTML page with title, about section, rules, and registration form.

## Features

- **HTML Template Blocks**: Pre-defined templates for title, about, rules, and registration form sections
- **AI-Powered Content Generation**: Uses Hugging Face models to generate content based on event descriptions
- **Automatic Information Extraction**: Extracts event title, subtitle, date, and location from descriptions
- **Beautiful Styling**: Modern, responsive design with gradient backgrounds and clean layouts

## Installation

1. Install Python 3.8 or higher

2. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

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
1. Extract key information (title, date, location)
2. Generate about section content
3. Generate event rules
4. Create a complete HTML page

The generated HTML file will be saved as `generated_site.html` in the current directory.

## Project Structure

- `templates.py` - Contains all HTML template blocks
- `site_generator.py` - Main program with Hugging Face model integration
- `requirements.txt` - Python dependencies
- `generated_site.html` - Output file (generated after running)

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

Edit the templates in `templates.py` to customize the HTML structure and styling.

## Requirements

- Python 3.8+
- transformers library
- torch (PyTorch)
- accelerate

## Notes

- The first run will download the model (can be several hundred MB)
- Generation may take a few moments depending on your hardware
- For better performance, consider using a GPU (modify `device=-1` to `device=0` in the code)

