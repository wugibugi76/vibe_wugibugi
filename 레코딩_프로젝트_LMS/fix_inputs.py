import re

with open('index.css', 'r', encoding='utf-8') as f:
    css = f.read()

# Fix Inputs globally where they have dark background `rgba(0, 0, 0, 0.x)`
# We will explicitly target them to be White Background with Dark text and soft shadows

replacements = [
    # 1. Login Inputs
    (r'.input-group input {\n    width: 100%;\n    background: rgba\(0, 0, 0, 0\.2\);\n    border: 1px solid rgba\(0, 0, 0, 0\.1\);',
     r'.input-group input {\n    width: 100%;\n    background: #FFFFFF;\n    border: 1px solid rgba(0, 0, 0, 0.1);'),
     
    # 2. General form wraps that used dark transparency
    (r'background: rgba\(0, 0, 0, 0\.15\);', r'background: rgba(0, 0, 0, 0.02);'),
    (r'background: rgba\(0, 0, 0, 0\.2\);', r'background: #FFFFFF;'),
    (r'background: rgba\(0, 0, 0, 0\.3\);', r'background: #FFFFFF;'),
    (r'border: 1px solid rgba\(255, 255, 255, 0\.08\);', r'border: 1px solid rgba(0, 0, 0, 0.1);'),
    (r'border: 1px solid rgba\(255, 255, 255, 0\.03\);', r'border: 1px solid rgba(0, 0, 0, 0.05);'),
    
    # 3. Focus state borders
    (r'border-color: rgba\(0, 229, 255, 0\.4\);', r'border-color: #FF7E5F;'),
    (r'border-color: rgba\(0, 229, 255, 0\.5\);', r'border-color: #FF7E5F;'),
    (r'box-shadow: 0 0 20px rgba\(0, 229, 255, 0\.1\);', r'box-shadow: 0 0 10px rgba(255, 126, 95, 0.2);'),
    (r'box-shadow: 0 0 15px rgba\(0, 229, 255, 0\.1\);', r'box-shadow: 0 0 10px rgba(255, 126, 95, 0.2);'),

    # 4. Auth btn (don't accidentally ruin its color, wait auth btn had specific replace early)
]

for old, new in replacements:
    css = re.sub(old, new, css)

# Make sure all input texts are dark
css = re.sub(r'color: rgba\(255, 255, 255, 0\.3\);', r'color: #A39B97;', css)

with open('index.css', 'w', encoding='utf-8') as f:
    f.write(css)

print("Inputs background and contrast fixed.")
