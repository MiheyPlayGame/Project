"""
Site Generator using Hugging Face Models
Generates HTML pages from event descriptions using AI models
Uses templates from the constructor folder
"""

from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import re
from pathlib import Path
import webbrowser
import threading
import json
import os
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
import time


class SiteGenerator:
    def __init__(self, model_name="gpt2", constructor_path="constructor"):
        """
        Initialize the site generator with a Hugging Face model
        
        Args:
            model_name: Name of the Hugging Face model to use
            constructor_path: Path to the constructor folder with templates
        """
        self.constructor_path = Path(constructor_path)
        self._load_templates()
        
        print(f"Loading model: {model_name}...")
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(model_name)
            self.generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=-1  # Use CPU (change to 0 for GPU if available)
            )
            # Set pad_token if not present
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
        except Exception as e:
            print(f"Error loading model {model_name}: {e}")
            print("Falling back to a simpler approach...")
            self.generator = None
    
    def _load_templates(self):
        """Load templates from the constructor folder"""
        try:
            # Load layout template
            layout_path = self.constructor_path / "layout-template.html"
            with open(layout_path, 'r', encoding='utf-8') as f:
                self.layout_template = f.read()
            
            # Load base styles
            styles_path = self.constructor_path / "base-styles.css"
            with open(styles_path, 'r', encoding='utf-8') as f:
                self.base_styles = f.read()
            
            # Load form blocks
            blocks_path = self.constructor_path / "blocks"
            self.form_blocks = {}
            for block_file in blocks_path.glob("*.html"):
                with open(block_file, 'r', encoding='utf-8') as f:
                    block_name = block_file.stem
                    self.form_blocks[block_name] = f.read()
            
            print(f"Loaded templates from {self.constructor_path}")
        except Exception as e:
            print(f"Error loading templates: {e}")
            raise
    
    def _clean_generated_text(self, text):
        """Clean and validate generated text to remove gibberish"""
        if not text:
            return ""
        
        # Remove common GPT-2 artifacts and gibberish patterns
        # Remove sequences of repeated characters (more than 3)
        text = re.sub(r'(.)\1{3,}', r'\1', text)
        
        # Remove text with too many special characters in a row
        text = re.sub(r'[^\w\s]{4,}', ' ', text)
        
        # Remove lines that are mostly punctuation or numbers
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # Skip lines that are mostly non-alphabetic
            alpha_ratio = sum(1 for c in line if c.isalpha()) / len(line) if line else 0
            if alpha_ratio < 0.3 and len(line) > 5:
                continue
            # Skip lines that are too short or too long
            if 3 <= len(line) <= 200:
                cleaned_lines.append(line)
        
        text = ' '.join(cleaned_lines)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def generate_text(self, prompt, max_new_tokens=100, num_return_sequences=1):
        """
        Generate text using the Hugging Face model
        
        Args:
            prompt: Input prompt for generation
            max_new_tokens: Maximum number of new tokens to generate (not including prompt)
            num_return_sequences: Number of sequences to generate
            
        Returns:
            Generated text
        """
        if self.generator is None:
            # Fallback: return a simple response
            return f"Generated content based on: {prompt}"
        
        try:
            result = self.generator(
                prompt,
                max_new_tokens=max_new_tokens,
                num_return_sequences=num_return_sequences,
                temperature=0.8,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                truncation=True,
                repetition_penalty=1.2
            )
            generated_text = result[0]['generated_text']
            # Remove the original prompt from the generated text
            if generated_text.startswith(prompt):
                generated_text = generated_text[len(prompt):].strip()
            
            # Clean the generated text
            generated_text = self._clean_generated_text(generated_text)
            
            return generated_text
        except Exception as e:
            print(f"Error generating text: {e}")
            return f"Generated content based on: {prompt}"
    
    def extract_event_info(self, event_description):
        """
        Extract key information from event description using pattern matching and AI enhancement
        
        Args:
            event_description: Description of the event
            
        Returns:
            Dictionary with extracted information
        """
        # First, try to extract title from the description directly
        title = "Event Title"
        lines = event_description.strip().split('\n')
        first_line = lines[0].strip() if lines else ""
        
        # Look for title patterns: first line ending with dash, colon, or first sentence
        if first_line:
            # Remove common prefixes
            title_candidates = [
                first_line.split('-')[0].strip(),
                first_line.split(':')[0].strip(),
                first_line.split('.')[0].strip()
            ]
            for candidate in title_candidates:
                if 5 <= len(candidate) <= 60 and candidate:
                    title = candidate
                    break
        
        # Try AI generation as enhancement, but validate it
        if self.generator:
            try:
                title_prompt = f"{event_description}\n\nTitle:"
                ai_title = self.generate_text(title_prompt, max_new_tokens=20)
                ai_title = ai_title.split('\n')[0].split('.')[0].strip()
                ai_title = re.sub(r'[^\w\s-]', '', ai_title)[:60]
                # Use AI title if it's reasonable (not gibberish)
                if ai_title and 5 <= len(ai_title) <= 60 and not re.search(r'[^\w\s-]{3,}', ai_title):
                    title = ai_title
            except:
                pass
        
        # Extract subtitle - use a descriptive part of the description
        subtitle = "Join us for an amazing event"
        desc_clean = re.sub(r'\s+', ' ', event_description.strip())
        # Take first meaningful sentence
        sentences = re.split(r'[.!?]\s+', desc_clean)
        for sentence in sentences:
            if 20 <= len(sentence) <= 100:
                subtitle = sentence[:100]
                break
        
        # Try AI enhancement for subtitle
        if self.generator:
            try:
                subtitle_prompt = f"{event_description}\n\nSubtitle:"
                ai_subtitle = self.generate_text(subtitle_prompt, max_new_tokens=30)
                ai_subtitle = ai_subtitle.split('\n')[0].split('.')[0].strip()
                ai_subtitle = re.sub(r'[^\w\s-]', '', ai_subtitle)[:100]
                if ai_subtitle and 10 <= len(ai_subtitle) <= 100:
                    subtitle = ai_subtitle
            except:
                pass
        
        # Extract date and location (pattern-based extraction)
        date_match = re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', event_description)
        date = date_match.group(0) if date_match else "TBA"
        
        # Also look for date patterns like "Date: ..."
        date_patterns = [
            r'date[:\s]+([^,\n]+)',
            r'when[:\s]+([^,\n]+)',
            r'(\d{1,2}\s+\w+\s+\d{4})',  # "15 March 2024"
        ]
        for pattern in date_patterns:
            match = re.search(pattern, event_description, re.IGNORECASE)
            if match:
                date = match.group(1).strip()[:30]
                break
        
        location_keywords = ['location', 'venue', 'place', 'at', 'in']
        location = "TBA"
        for keyword in location_keywords:
            pattern = rf'{keyword}[:\s]+([^,\n.]+)'
            match = re.search(pattern, event_description, re.IGNORECASE)
            if match:
                location = match.group(1).strip()[:50]
                if location and len(location) > 3:
                    break
        
        return {
            'title': title or "Event Title",
            'subtitle': subtitle or "Join us for an amazing event",
            'date': date,
            'location': location or "TBA"
        }
    
    def generate_about_content(self, event_description):
        """
        Generate about section content
        
        Args:
            event_description: Description of the event
            
        Returns:
            Generated about content
        """
        # Start with cleaned description as base
        desc_clean = re.sub(r'\s+', ' ', event_description.strip())
        
        # Use description directly if it's reasonable length
        if 50 <= len(desc_clean) <= 500:
            content = desc_clean
        else:
            # Take first meaningful paragraph
            paragraphs = desc_clean.split('. ')
            content = '. '.join(paragraphs[:2]) if len(paragraphs) > 1 else desc_clean[:300]
        
        # Try AI enhancement if generator is available
        if self.generator:
            try:
                prompt = f"{event_description}\n\nDescription:"
                ai_content = self.generate_text(prompt, max_new_tokens=80)
                # Validate AI content - use it only if it's reasonable
                if ai_content and len(ai_content) > 20:
                    # Check if it has reasonable word structure
                    words = ai_content.split()
                    if len(words) >= 5 and all(len(w) < 30 for w in words[:10]):
                        # Combine with original description
                        content = f"{desc_clean[:200]}. {ai_content[:200]}"
            except:
                pass
        
        # Final cleanup
        content = re.sub(r'\s+', ' ', content).strip()
        return content[:500] or f"This is an exciting event: {event_description[:200]}"
    
    def generate_rules_content(self, event_description):
        """
        Generate rules list items
        
        Args:
            event_description: Description of the event
            
        Returns:
            List of rule strings
        """
        # Start with sensible default rules
        default_rules = [
            "All participants must register before the event",
            "Please arrive on time",
            "Follow all safety guidelines",
            "Respect other participants",
            "Have fun and enjoy the event!"
        ]
        
        rules = []
        
        # Try AI generation if available
        if self.generator:
            try:
                prompt = f"{event_description}\n\nRules:\n1."
                content = self.generate_text(prompt, max_new_tokens=100)
                
                # Extract rules (numbered list)
                lines = content.split('\n')
                for line in lines:
                    line = line.strip()
                    # Look for numbered items
                    match = re.match(r'^\d+[\.\)]\s*(.+)', line)
                    if match:
                        rule_text = match.group(1).strip()
                        # Validate rule - must be reasonable length and not gibberish
                        if 10 <= len(rule_text) <= 150:
                            # Check for reasonable word structure
                            words = rule_text.split()
                            if len(words) >= 3 and all(len(w) < 25 for w in words):
                                rules.append(rule_text)
                                if len(rules) >= 5:
                                    break
            except:
                pass
        
        # Fill with defaults if we don't have enough rules
        while len(rules) < 5:
            rules.append(default_rules[len(rules) % len(default_rules)])
        
        return rules[:5]
    
    def build_registration_form(self):
        """
        Build registration form using constructor blocks
        
        Returns:
            HTML string with complete registration form
        """
        form_parts = []
        
        # Name fields (inline)
        name_field = self.form_blocks.get('text-field', '')
        name_field = name_field.replace('First name', 'Full Name')
        name_field = name_field.replace('name="firstName"', 'name="name"')
        name_field = name_field.replace('placeholder="Ada"', 'placeholder="John Doe"')
        name_field = name_field.replace('autocomplete="given-name"', 'autocomplete="name"')
        
        # Email field
        email_field = self.form_blocks.get('email-field', '')
        
        # Phone field (based on text-field)
        phone_field = name_field.replace('Full Name', 'Phone Number')
        phone_field = phone_field.replace('name="name"', 'name="phone"')
        phone_field = phone_field.replace('type="text"', 'type="tel"')
        phone_field = phone_field.replace('placeholder="John Doe"', 'placeholder="+1 (555) 123-4567"')
        phone_field = phone_field.replace('autocomplete="name"', 'autocomplete="tel"')
        phone_field = phone_field.replace('required', '')
        phone_field = phone_field.replace('<small class="field-description">Change label, name, placeholder as needed.</small>', '')
        
        # Comments/Notes (textarea)
        comments_field = self.form_blocks.get('textarea-field', '')
        comments_field = comments_field.replace('Notes (dietary, accessibility, etc.)', 'Additional Comments')
        comments_field = comments_field.replace('name="notes"', 'name="comments"')
        comments_field = comments_field.replace('placeholder="Let us know if you have anything we should prepare for"', 'placeholder="Any additional information you\'d like to share"')
        
        # Submit row
        submit_row = self.form_blocks.get('submit-row', '')
        submit_row = submit_row.replace('Submit registration', 'Register Now')
        
        # Assemble form
        form_parts.append('<div class="inline-fields">')
        form_parts.append(name_field)
        form_parts.append(phone_field)
        form_parts.append('</div>')
        form_parts.append(email_field)
        form_parts.append(comments_field)
        form_parts.append(submit_row)
        
        return '\n          '.join(form_parts)
    
    def generate_html_page(self, event_description):
        """
        Generate a complete HTML page from event description using constructor templates
        
        Args:
            event_description: Description of the event
            
        Returns:
            Complete HTML page as string
        """
        print("Extracting event information...")
        event_info = self.extract_event_info(event_description)
        
        print("Generating about content...")
        about_content = self.generate_about_content(event_description)
        
        print("Generating rules...")
        rules = self.generate_rules_content(event_description)
        
        print("Building registration form...")
        registration_form = self.build_registration_form()
        
        # Replace CSS link with embedded styles
        html_page = self.layout_template.replace(
            '<link rel="stylesheet" href="./base-styles.css" />',
            f'<style>\n{self.base_styles}\n</style>'
        )
        
        # Replace page title
        html_page = html_page.replace(
            '<title>Invitation Layout Template</title>',
            f'<title>{event_info["title"]}</title>'
        )
        
        # Replace logo/event name
        html_page = html_page.replace('EventName', event_info['title'])
        
        # Replace hero section
        hero_subtitle = f"{event_info['date']} · {event_info['location']}"
        hero_title = event_info['title']
        hero_description = event_info['subtitle']
        
        hero_section = f'''      <section id="home" class="hero">
        <div class="container">
          <p class="hero-subtitle">{hero_subtitle}</p>
          <h1 class="hero-title">{hero_title}</h1>
          <p>{hero_description}</p>
          <div class="cta-row">
            <a class="btn btn-primary" href="#rsvp">Reserve a Spot</a>
            <a class="btn btn-ghost" href="#schedule">Explore</a>
          </div>
        </div>
      </section>'''
        
        # Find and replace hero section
        hero_pattern = r'<section id="home" class="hero">.*?</section>'
        html_page = re.sub(hero_pattern, hero_section, html_page, flags=re.DOTALL)
        
        # Replace about section
        about_section = f'''      <section id="about" class="section">
        <div class="container">
          <h2 class="section-title">About the Event</h2>
          <div class="highlights">
            <article class="card">
              <h3>What</h3>
              <p>{about_content}</p>
            </article>
            <article class="card">
              <h3>When</h3>
              <p>{event_info['date']}</p>
            </article>
            <article class="card">
              <h3>Where</h3>
              <p>{event_info['location']}</p>
            </article>
          </div>
        </div>
      </section>'''
        
        about_pattern = r'<section id="about" class="section">.*?</section>'
        html_page = re.sub(about_pattern, about_section, html_page, flags=re.DOTALL)
        
        # Replace FAQ section with rules
        faq_items = '\n          '.join([
            f'<details>\n            <summary>{rule}</summary>\n            <p>Please follow this guideline to ensure a smooth experience for all participants.</p>\n          </details>'
            for rule in rules
        ])
        
        faq_section = f'''      <section id="faq" class="section section-alt">
        <div class="container faq">
          <h2 class="section-title">Event Guidelines</h2>
          {faq_items}
        </div>
      </section>'''
        
        faq_pattern = r'<section id="faq" class="section section-alt">.*?</section>'
        html_page = re.sub(faq_pattern, faq_section, html_page, flags=re.DOTALL)
        
        # Replace RSVP section with registration form
        rsvp_section = f'''      <section id="rsvp" class="section">
        <div class="container">
          <h2 class="section-title">RSVP</h2>
          <p style="text-align: center">
            Please fill out the form below to register for the event.
          </p>
          <form class="form-shell" id="registration-form" action="/submit" method="post">
          {registration_form}
          </form>
          <div id="form-message" style="margin-top: 1rem; text-align: center; display: none;"></div>
        </div>
      </section>'''
        
        rsvp_pattern = r'<section id="rsvp" class="section">.*?</section>'
        html_page = re.sub(rsvp_pattern, rsvp_section, html_page, flags=re.DOTALL)
        
        # Update footer
        html_page = html_page.replace(
            '© <span id="year"></span> Your Names · All rights reserved',
            f'© <span id="year"></span> {event_info["title"]} · All rights reserved'
        )
        
        # Add JavaScript to handle form submission
        form_script = '''
      <script>
        document.getElementById('registration-form').addEventListener('submit', async function(e) {
          e.preventDefault();
          const form = e.target;
          const formData = new FormData(form);
          const messageDiv = document.getElementById('form-message');
          
          try {
            const response = await fetch('/submit', {
              method: 'POST',
              body: formData
            });
            
            const result = await response.json();
            messageDiv.style.display = 'block';
            if (result.success) {
              messageDiv.style.color = 'green';
              messageDiv.textContent = 'Thank you! Your registration has been submitted successfully.';
              form.reset();
            } else {
              messageDiv.style.color = 'red';
              messageDiv.textContent = 'Error: ' + (result.error || 'Failed to submit registration');
            }
          } catch (error) {
            messageDiv.style.display = 'block';
            messageDiv.style.color = 'red';
            messageDiv.textContent = 'Error: Failed to submit registration. Please try again.';
          }
        });
      </script>'''
        
        # Insert script before closing body tag
        html_page = html_page.replace('</body>', form_script + '\n</body>')
        
        return html_page


# Flask server for handling form submissions and AI assistant
app = Flask(__name__, static_folder='.', static_url_path='')
RESPONSES_FILE = 'form_responses.json'

def load_responses():
    """Load form responses from JSON file"""
    if os.path.exists(RESPONSES_FILE):
        with open(RESPONSES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_response(response_data):
    """Save a form response to JSON file"""
    responses = load_responses()
    response_data['timestamp'] = datetime.now().isoformat()
    responses.append(response_data)
    with open(RESPONSES_FILE, 'w', encoding='utf-8') as f:
        json.dump(responses, f, indent=2, ensure_ascii=False)
    return responses

def analyze_data(query, responses):
    """Use AI to answer questions about the form data"""
    if not responses:
        return "No form responses have been submitted yet."
    
    # Count total responses
    total_responses = len(responses)
    
    # Extract key information
    names = [r.get('name', 'Unknown') for r in responses]
    emails = [r.get('email', '') for r in responses]
    phones = [r.get('phone', '') for r in responses]
    
    # Count +1s (guests) - look for patterns in comments
    plus_ones = 0
    for response in responses:
        comments = response.get('comments', '').lower()
        # Look for mentions of +1, guest, bring, companion, etc.
        if any(keyword in comments for keyword in ['+1', '+ 1', 'guest', 'bring', 'companion', 'partner', 'spouse', 'with']):
            plus_ones += 1
        # Also check if they explicitly mention bringing someone
        if 'bringing' in comments or 'will bring' in comments:
            plus_ones += 1
    
    query_lower = query.lower()
    
    # Answer specific questions
    if 'how many' in query_lower or 'total' in query_lower:
        if '+1' in query_lower or 'guest' in query_lower:
            return f"Based on the form responses, there are approximately {plus_ones} +1s (guests) indicated."
        return f"Total number of registrations: {total_responses}"
    
    elif 'who' in query_lower or 'name' in query_lower:
        if total_responses > 10:
            return f"There are {total_responses} registrations. Some names include: {', '.join(names[:5])}..."
        return f"Registered participants: {', '.join(names)}"
    
    elif 'email' in query_lower:
        return f"Total email addresses collected: {len([e for e in emails if e])}"
    
    elif 'phone' in query_lower:
        return f"Total phone numbers collected: {len([p for p in phones if p])}"
    
    # General analysis
    return f"""Analysis of form responses:
- Total registrations: {total_responses}
- Estimated +1s/guests: {plus_ones}
- Total participants (including +1s): approximately {total_responses + plus_ones}
- Email addresses: {len([e for e in emails if e])}
- Phone numbers: {len([p for p in phones if p])}

Recent registrations: {', '.join(names[-5:]) if len(names) >= 5 else ', '.join(names)}"""

@app.route('/')
def index():
    """Serve the generated HTML file"""
    return send_from_directory('.', 'generated_site.html')

@app.route('/submit', methods=['POST'])
def submit_form():
    """Handle form submission"""
    try:
        response_data = {
            'name': request.form.get('name', ''),
            'email': request.form.get('email', ''),
            'phone': request.form.get('phone', ''),
            'comments': request.form.get('comments', '')
        }
        save_response(response_data)
        return jsonify({'success': True, 'message': 'Registration submitted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/query', methods=['POST'])
def query_data():
    """AI assistant endpoint to answer questions about form data"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        responses = load_responses()
        answer = analyze_data(query, responses)
        return jsonify({'answer': answer})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get statistics about form responses"""
    responses = load_responses()
    return jsonify({
        'total_responses': len(responses),
        'responses': responses
    })

def start_server(port=5000):
    """Start the Flask server"""
    print(f"\nStarting server on http://localhost:{port}")
    print("Server is running in the background...")
    app.run(host='127.0.0.1', port=port, debug=False, use_reloader=False)


def main():
    """
    Main function to run the site generator
    """
    print("=" * 60)
    print("HTML Site Generator using Hugging Face Models")
    print("=" * 60)
    print()
    
    # Initialize generator
    # You can change the model name here (e.g., "gpt2", "distilgpt2", "microsoft/DialoGPT-medium")
    generator = SiteGenerator(model_name="gpt2")
    
    # Get event description from user
    print("Enter the event description (or press Enter to use example):")
    event_description = input().strip()
    
    if not event_description:
        event_description = """
        Tech Conference 2024 - A two-day technology conference featuring 
        talks on AI, machine learning, and software development. 
        Date: 15/03/2024, Location: San Francisco Convention Center.
        Join us for networking, workshops, and keynote speeches from industry leaders.
        """
        print(f"\nUsing example event description:\n{event_description}\n")
    
    # Generate HTML page
    print("\nGenerating HTML page...")
    html_page = generator.generate_html_page(event_description)
    
    # Save to file
    output_file = "generated_site.html"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_page)
    
    print(f"\n✓ HTML page generated successfully!")
    print(f"✓ Saved to: {output_file}")
    
    # Start Flask server in a separate thread
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Wait a moment for server to start
    time.sleep(1.5)
    
    # Open browser
    url = "http://localhost:5000"
    print(f"\n✓ Opening browser at {url}...")
    webbrowser.open(url)
    
    print(f"\n✓ Server is running!")
    print(f"✓ Form responses will be saved to: {RESPONSES_FILE}")
    print(f"✓ AI assistant endpoint: http://localhost:5000/api/query")
    print(f"✓ Statistics endpoint: http://localhost:5000/api/stats")
    print(f"\nPress Ctrl+C to stop the server.")
    
    # Keep the main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nShutting down server...")


if __name__ == "__main__":
    main()

