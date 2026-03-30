import os

def fix_auth_state(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # Find the success block we recently modified
    target = """                // Success
                window.currentUser = loginId;"""

    new_code = """                // Success
                window.currentUser = loginId;
                window.isLoggedIn = true;"""

    if target in js:
        js = js.replace(target, new_code)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(js)
            print(f"Fixed auth state in {filepath}")
    else:
        print(f"Target not found in {filepath}!!")

fix_auth_state('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
fix_auth_state('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
