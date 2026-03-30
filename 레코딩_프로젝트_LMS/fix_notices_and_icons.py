import re

# 1. Update index.html (Sidebar icons & Materials view icons)
with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Replace missing image tags in materials with material-icons
html = re.sub(r'<img src="assets/icon_headphone\.png" alt="Audio icon" class="folder-icon-img">',
              r'<span class="material-icons-round text-accent" style="font-size: 48px; margin-bottom: 12px;">headphones</span>', html)
html = re.sub(r'<img src="assets/icon_video\.png" alt="Video icon" class="folder-icon-img">',
              r'<span class="material-icons-round text-accent" style="font-size: 48px; margin-bottom: 12px;">movie</span>', html)

# Change sidebar icons to recording equipment
html = re.sub(r'<span class="material-icons-round nav-icon">post_add</span>',
              r'<span class="material-icons-round nav-icon">mic</span>', html)
html = re.sub(r'<span class="material-icons-round nav-icon">library_music</span>',
              r'<span class="material-icons-round nav-icon">graphic_eq</span>', html)
html = re.sub(r'<span class="material-icons-round nav-icon">calendar_month</span>',
              r'<span class="material-icons-round nav-icon">album</span>', html)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html)

# 2. Update script.js (Weeks icons from PNG to Material Icons)
with open('script.js', 'r', encoding='utf-8') as f:
    js = f.read()

js_old_icons = r"const icons = \['icon_mic\.png', 'icon_headphone\.png', 'icon_mixer\.png', 'icon_speaker\.png'\];"
js_new_icons = r"const icons = ['mic', 'headphones', 'graphic_eq', 'speaker'];"
js = re.sub(js_old_icons, js_new_icons, js)

js_old_html = r'<img src="assets/\$\{iconFile\}" alt="Week icon" class="folder-icon-img">'
js_new_html = r'<span class="material-icons-round text-accent" style="font-size: 40px; margin-bottom: 10px;">${iconFile}</span>'
js = re.sub(js_old_html, js_new_html, js)

with open('script.js', 'w', encoding='utf-8') as f:
    f.write(js)

# 3. Update index.css (Notice table colors)
with open('index.css', 'r', encoding='utf-8') as f:
    css = f.read()

css = re.sub(r'\.notice-table th {\n    padding: 20px 15px;\n    background: rgba\(0, 0, 0, 0\.2\);\n    color: var\(--text-muted\);',
             r'.notice-table th {\n    padding: 20px 15px;\n    background: var(--bg-secondary);\n    color: var(--text-primary);', css)

css = re.sub(r'\.notice-search-wrap {\n    display: flex;\n    justify-content: flex-end;\n    margin-bottom: 25px;\n}',
             r'.notice-search-wrap {\n    display: flex;\n    justify-content: flex-end;\n    margin-bottom: 25px;\n}\n.notice-search-input {\n    background: #FFFFFF;\n    color: var(--text-primary);\n    border: 1px solid rgba(0,0,0,0.1);\n}\n.notice-select {\n    background: #FFFFFF;\n    color: var(--text-primary);\n    border: 1px solid rgba(0,0,0,0.1);\n}', css)

# Make sure highlight colors are legible on light background
css = re.sub(r'\.highlight-text {\n    color: #FF7E5F;\n    font-weight: 600;\n}', r'.highlight-text {\n    color: #E64A19;\n    font-weight: 700;\n}', css)
css = re.sub(r'\.highlight-red {\n    color: #FF4B4B;\n}', r'.highlight-red {\n    color: #D32F2F;\n    font-weight: 600;\n}', css)

with open('index.css', 'w', encoding='utf-8') as f:
    f.write(css)

print("Icons and Notices CSS updated.")
