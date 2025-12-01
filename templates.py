"""
HTML template blocks for site generation
"""

# Title block template
TITLE_BLOCK = """
<div class="title-block">
    <h1 class="event-title">{title}</h1>
    <p class="event-subtitle">{subtitle}</p>
    <div class="event-date">{date}</div>
    <div class="event-location">{location}</div>
</div>
"""

# About block template
ABOUT_BLOCK = """
<div class="about-block">
    <h2>About the Event</h2>
    <div class="about-content">
        {about_content}
    </div>
</div>
"""

# Rules block template
RULES_BLOCK = """
<div class="rules-block">
    <h2>Event Rules</h2>
    <ul class="rules-list">
        {rules_content}
    </ul>
</div>
"""

# Registration form block template
REGISTRATION_FORM_BLOCK = """
<div class="registration-block">
    <h2>Registration</h2>
    <form class="registration-form" action="#" method="post">
        <div class="form-group">
            <label for="name">Full Name *</label>
            <input type="text" id="name" name="name" required>
        </div>
        <div class="form-group">
            <label for="email">Email Address *</label>
            <input type="email" id="email" name="email" required>
        </div>
        <div class="form-group">
            <label for="phone">Phone Number</label>
            <input type="tel" id="phone" name="phone">
        </div>
        <div class="form-group">
            <label for="comments">Additional Comments</label>
            <textarea id="comments" name="comments" rows="4"></textarea>
        </div>
        <button type="submit" class="submit-btn">{submit_button_text}</button>
    </form>
</div>
"""

# Complete HTML page template
HTML_PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{page_title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        
        .title-block {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 60px 40px;
            text-align: center;
        }}
        
        .event-title {{
            font-size: 3em;
            margin-bottom: 15px;
            font-weight: 700;
        }}
        
        .event-subtitle {{
            font-size: 1.3em;
            margin-bottom: 20px;
            opacity: 0.95;
        }}
        
        .event-date, .event-location {{
            font-size: 1.1em;
            margin: 10px 0;
            display: inline-block;
            margin-right: 20px;
        }}
        
        .about-block, .rules-block, .registration-block {{
            padding: 40px;
            border-bottom: 1px solid #eee;
        }}
        
        .about-block:last-child, .rules-block:last-child, .registration-block:last-child {{
            border-bottom: none;
        }}
        
        h2 {{
            color: #667eea;
            margin-bottom: 20px;
            font-size: 2em;
        }}
        
        .about-content {{
            font-size: 1.1em;
            line-height: 1.8;
            color: #555;
        }}
        
        .rules-list {{
            list-style: none;
            padding-left: 0;
        }}
        
        .rules-list li {{
            padding: 15px;
            margin: 10px 0;
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            border-radius: 5px;
            font-size: 1.05em;
        }}
        
        .registration-form {{
            max-width: 600px;
        }}
        
        .form-group {{
            margin-bottom: 20px;
        }}
        
        .form-group label {{
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #555;
        }}
        
        .form-group input,
        .form-group textarea {{
            width: 100%;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 1em;
            font-family: inherit;
            transition: border-color 0.3s;
        }}
        
        .form-group input:focus,
        .form-group textarea:focus {{
            outline: none;
            border-color: #667eea;
        }}
        
        .submit-btn {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 40px;
            border: none;
            border-radius: 8px;
            font-size: 1.1em;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        
        .submit-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }}
        
        @media (max-width: 768px) {{
            .event-title {{
                font-size: 2em;
            }}
            
            .title-block, .about-block, .rules-block, .registration-block {{
                padding: 30px 20px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        {title_block}
        {about_block}
        {rules_block}
        {registration_block}
    </div>
</body>
</html>
"""

