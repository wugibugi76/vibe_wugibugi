import os

def add_css_display_none(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        css = f.read()

    # Find the block and add display: none;
    target = """.admin-notice-form-container {
    background: rgba(0, 0, 0, 0.4);"""
    
    replacement = """.admin-notice-form-container {
    display: none;
    background: rgba(0, 0, 0, 0.4);"""
    
    if target in css:
        if "display: none;" not in css.split(target)[0][-20:]: # Check rough area
            css = css.replace(target, replacement)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(css)
                print(f"Added display: none to CSS in {filepath}")
    else:
        print(f"Target not found in {filepath}")

add_css_display_none('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/index.css')
add_css_display_none('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/index.css')
