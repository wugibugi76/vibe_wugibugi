import os

def strip_inline_display_none(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    # Find the target div and remove style="display: none;"
    target = '<div class="admin-notice-form-container" style="display: none;">'
    replacement = '<div class="admin-notice-form-container">'
    
    if target in html:
        html = html.replace(target, replacement)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
            print(f"Removed hidden constraint in {filepath}")
    else:
        print(f"Target not found in {filepath} - perhaps already removed?")

strip_inline_display_none('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/index.html')
strip_inline_display_none('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/index.html')
