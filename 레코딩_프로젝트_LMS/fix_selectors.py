import os

def fix_form_selectors(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # Fix assignment form ID
    js = js.replace("document.getElementById('new-assignment-form')", "document.getElementById('assignment-upload-form')")

    # Fix login form selector
    js = js.replace("document.getElementById('login-form-local')", "document.querySelector('#card-login .login-form')")

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(js)
        print(f"Fixed selectors in {filepath}")

fix_form_selectors('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
fix_form_selectors('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
