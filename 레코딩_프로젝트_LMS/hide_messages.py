import os

def hide_messages_from_students(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        css = f.read()

    new_css = """
/* Admin Only - Message Board Visibility */
body:not(.is-admin) #message-list-container {
    display: none !important;
}

body:not(.is-admin) #new-message-form {
    border-bottom: none;
    padding-bottom: 0;
}
"""
    if "Admin Only - Message Board Visibility" not in css:
        with open(filepath, 'a', encoding='utf-8') as f:
            f.write(new_css)
            print(f"Added Admin Only CSS to {filepath}")

hide_messages_from_students('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/index.css')
hide_messages_from_students('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/index.css')
