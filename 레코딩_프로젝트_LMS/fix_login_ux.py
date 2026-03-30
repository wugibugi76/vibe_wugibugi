import os

def fix_login_ui(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # Fix login button selector and add automatic redirect
    target = """                // Close modal
                const modal = document.getElementById('login-modal');
                if (modal) modal.style.display = 'none';
                
                // Update UI elements
                const loginBtn = document.querySelector('.header-login-btn');
                if (loginBtn) {
                    loginBtn.innerHTML = `<span class="material-icons-round">account_circle</span> ${loginId}`;
                    loginBtn.classList.add('logged-in');
                }"""

    new_code = """                // Switch to HOME view
                const homeNavBtn = document.querySelector('[data-target="view-home"]');
                if (homeNavBtn) homeNavBtn.click();
                
                // Update UI elements
                const loginBtn = document.getElementById('header-login-btn');
                if (loginBtn) {
                    loginBtn.innerHTML = `<span class="material-icons-round">account_circle</span> ${loginId}`;
                    loginBtn.classList.add('logged-in');
                }"""

    if target in js:
        js = js.replace(target, new_code)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(js)
            print(f"Fixed login UI behavior in {filepath}")
    else:
        print(f"Target not found in {filepath}!!")

fix_login_ui('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
fix_login_ui('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
