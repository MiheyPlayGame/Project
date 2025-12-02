"""
Site Generator using Hugging Face Models
Generates HTML pages from event descriptions using AI models
Uses templates from the constructor folder
"""

from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import re
from pathlib import Path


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
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                truncation=True
            )
            generated_text = result[0]['generated_text']
            # Remove the original prompt from the generated text
            if generated_text.startswith(prompt):
                generated_text = generated_text[len(prompt):].strip()
            return generated_text
        except Exception as e:
            print(f"Error generating text: {e}")
            return f"Generated content based on: {prompt}"
    
    def extract_event_info(self, event_description):
        """
        Extract key information from event description using the model
        
        Args:
            event_description: Description of the event
            
        Returns:
            Dictionary with extracted information
        """
        # Generate title
        title_prompt = f"Event description: {event_description}\n\nEvent title:"
        title = self.generate_text(title_prompt, max_new_tokens=30)
        title = title.split('\n')[0].strip()
        title = re.sub(r'[^\w\s-]', '', title)[:60]  # Clean and limit length
        
        # Generate subtitle
        subtitle_prompt = f"Event description: {event_description}\n\nShort subtitle:"
        subtitle = self.generate_text(subtitle_prompt, max_new_tokens=40)
        subtitle = subtitle.split('\n')[0].strip()
        subtitle = re.sub(r'[^\w\s-]', '', subtitle)[:100]
        
        # Extract date and location (simple extraction)
        date_match = re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', event_description)
        date = date_match.group(0) if date_match else "TBA"
        
        location_keywords = ['at', 'in', 'location', 'venue', 'place']
        location = "TBA"
        for keyword in location_keywords:
            if keyword in event_description.lower():
                parts = event_description.lower().split(keyword)
                if len(parts) > 1:
                    location = parts[1].split('.')[0].split(',')[0].strip()[:50]
                    if location:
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
        prompt = f"Write a detailed description about this event: {event_description}\n\nDescription:"
        content = self.generate_text(prompt, max_new_tokens=120)
        # Clean up the content
        content = content.split('\n\n')[0]  # Take first paragraph
        content = re.sub(r'\n+', ' ', content)  # Remove extra newlines
        return content.strip() or f"This is an exciting event: {event_description}"
    
    def generate_rules_content(self, event_description):
        """
        Generate rules list items
        
        Args:
            event_description: Description of the event
            
        Returns:
            List of rule strings
        """
        prompt = f"List 5 important rules for this event: {event_description}\n\nRules:\n1."
        content = self.generate_text(prompt, max_new_tokens=150)
        
        # Extract rules (numbered list)
        rules = []
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            # Look for numbered items
            match = re.match(r'^\d+[\.\)]\s*(.+)', line)
            if match:
                rules.append(match.group(1))
            elif line and len(rules) < 5:
                # If no number, take as a rule if it's substantial
                if len(line) > 10:
                    rules.append(line)
        
        # If we didn't get enough rules, add some defaults
        default_rules = [
            "All participants must register before the event",
            "Please arrive on time",
            "Follow all safety guidelines",
            "Respect other participants",
            "Have fun and enjoy the event!"
        ]
        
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
          <form class="form-shell" id="registration-form" action="#" method="post">
          {registration_form}
          </form>
        </div>
      </section>'''
        
        rsvp_pattern = r'<section id="rsvp" class="section">.*?</section>'
        html_page = re.sub(rsvp_pattern, rsvp_section, html_page, flags=re.DOTALL)
        
        # Update footer
        html_page = html_page.replace(
            '© <span id="year"></span> Your Names · All rights reserved',
            f'© <span id="year"></span> {event_info["title"]} · All rights reserved'
        )
        
        return html_page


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
    print(f"\nOpen {output_file} in your browser to view the generated site.")


if __name__ == "__main__":
    main()

