import re

with open('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/index.css', 'r', encoding='utf-8') as f:
    css = f.read()

# Make the similar but slightly different dark theme!
# Original --bg-main: #06080F; -> New: #120A14; (Deep Violet/Warm Dark)
# Original --gradient-cyan-purple: linear-gradient(135deg, #00E5FF, #7000FF); -> New: linear-gradient(135deg, #FF6B6B, #FF8E53); (Sunset)
# Original --accent-cyan: #00E5FF; -> New: #FF8E53;
# Original --accent-purple: #7000FF; -> New: #FF6B6B;
# Original rgba(0, 229, 255, 0.x) -> rgba(255, 142, 83, 0.x)
# Original rgba(112, 0, 255, 0.x) -> rgba(255, 107, 107, 0.x)

css = css.replace('#06080F', '#0D0811') # Background
css = css.replace('#101424', '#1A1120') # Card background/gradients
css = css.replace('linear-gradient(135deg, #00E5FF, #7000FF)', 'linear-gradient(135deg, #FF6B6B, #FF8E53)')
css = css.replace('linear-gradient(to right, #00E5FF, #7000FF)', 'linear-gradient(to right, #FF6B6B, #FF8E53)')
css = css.replace('--accent-cyan: #00E5FF;', '--accent-cyan: #FF8E53;')
css = css.replace('--accent-purple: #7000FF;', '--accent-purple: #FF6B6B;')

# Swap rgba for glowing/shadows
css = css.replace('0, 229, 255', '255, 142, 83') # Cyan to Orange
css = css.replace('112, 0, 255', '255, 107, 107') # Purple to Red/Pink

# Ensure text contrast in inputs
css = re.sub(r'\.input-group input {\n    width: 100%;\n    background: rgba\(0, 0, 0, 0\.2\);\n    border: 1px solid rgba\(255, 255, 255, 0\.08\);\n    border-radius: var\(--radius-md\);\n    padding: 18px;\n    padding-left: 55px;\n    color: var\(--text-primary\);', 
             r'.input-group input {\n    width: 100%;\n    background: rgba(0, 0, 0, 0.4);\n    border: 1px solid rgba(255, 255, 255, 0.15);\n    border-radius: var(--radius-md);\n    padding: 18px;\n    padding-left: 55px;\n    color: #FFFFFF;\n    font-size: 16px;', css)

css = css.replace('color: var(--text-primary);', 'color: #FFFFFF;') # Make sure main inputs use solid white text
# Wait, replacing all var(--text-primary) to #FFFFFF might ruin other things, but text-primary is already white!
# Let's just make sure input group placeholders are visible
css = css.replace('::placeholder {\n    color: rgba(255, 255, 255, 0.3);\n}', '::placeholder {\n    color: rgba(255, 255, 255, 0.6);\n}')

# Form text areas for messages
css = re.sub(r'\.message-form textarea \{[^\}]+\}', 
             r'.message-form textarea {\n    width: 100%;\n    background: rgba(0, 0, 0, 0.4);\n    border: 1px solid rgba(255, 255, 255, 0.15);\n    border-radius: var(--radius-md);\n    padding: 20px;\n    color: #FFFFFF;\n    font-family: inherit;\n    font-size: 16px;\n    line-height: 1.6;\n    resize: vertical;\n    outline: none;\n    transition: all 0.3s ease;\n}', css)

with open('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/index.css', 'w', encoding='utf-8') as f:
    f.write(css)

print("Restored base dark CSS and generated unique warm-sunset variation!")
