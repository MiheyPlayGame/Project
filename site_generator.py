"""
Site Generator using Hugging Face Models
Generates HTML pages from event descriptions using AI models
"""

from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import re
from templates import (
    TITLE_BLOCK, ABOUT_BLOCK, RULES_BLOCK, 
    REGISTRATION_FORM_BLOCK, HTML_PAGE_TEMPLATE
)


class SiteGenerator:
    def __init__(self, model_name="gpt2"):
        """
        Initialize the site generator with a Hugging Face model
        
        Args:
            model_name: Name of the Hugging Face model to use
        """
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
            HTML string with list items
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
        
        # Format as HTML list items
        rules_html = '\n'.join([f'<li>{rule}</li>' for rule in rules[:5]])
        return rules_html
    
    def generate_html_page(self, event_description):
        """
        Generate a complete HTML page from event description
        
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
        rules_content = self.generate_rules_content(event_description)
        
        # Fill in title block
        title_block = TITLE_BLOCK.format(
            title=event_info['title'],
            subtitle=event_info['subtitle'],
            date=event_info['date'],
            location=event_info['location']
        )
        
        # Fill in about block
        about_block = ABOUT_BLOCK.format(about_content=about_content)
        
        # Fill in rules block
        rules_block = RULES_BLOCK.format(rules_content=rules_content)
        
        # Fill in registration form
        registration_block = REGISTRATION_FORM_BLOCK.format(
            submit_button_text="Register Now"
        )
        
        # Combine everything
        html_page = HTML_PAGE_TEMPLATE.format(
            page_title=event_info['title'],
            title_block=title_block,
            about_block=about_block,
            rules_block=rules_block,
            registration_block=registration_block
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

