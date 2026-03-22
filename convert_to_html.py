import markdown
import os

md_path = r'C:\Users\P RAHUL\.gemini\antigravity\brain\e4602d54-0e6d-4966-bdc5-c8ee39c038ff\comprehensive_documentation.md'
html_path = r'C:\Users\P RAHUL\.gemini\antigravity\brain\e4602d54-0e6d-4966-bdc5-c8ee39c038ff\comprehensive_documentation.html'

with open(md_path, 'r', encoding='utf-8') as f:
    text = f.read()

html = markdown.markdown(text, extensions=['extra', 'toc'])

template = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Comprehensive Project Documentation</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 40px;
            background: #fff;
        }}
        h1, h2, h3 {{
            color: #2c3e50;
            border-bottom: 1px solid #eee;
            padding-bottom: 10px;
        }}
        code {{
            background: #f8f9fa;
            padding: 2px 4px;
            border-radius: 4px;
            font-family: Consolas, monospace;
        }}
        ul, ol {{ margin-bottom: 20px; }}
        li {{ margin-bottom: 8px; }}
        @media print {{
            body {{ padding: 0; }}
            @page {{ margin: 2cm; }}
        }}
    </style>
</head>
<body>
    {html}
</body>
</html>
"""

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(template)

print("HTML generated successfully.")
