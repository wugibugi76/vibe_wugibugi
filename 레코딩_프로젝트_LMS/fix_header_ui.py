import os

def fix_header_ui(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # Target the UI update part in the recovered login logic
    target = """                // Update UI elements
                const loginBtn = document.getElementById('header-login-btn');
                if (loginBtn) {
                    loginBtn.innerHTML = `<span class="material-icons-round">account_circle</span> ${loginId}`;
                    loginBtn.classList.add('logged-in');
                }"""

    new_code = """                // Update UI elements
                const headerLoginBtn = document.getElementById('header-login-btn');
                const headerUserProfile = document.getElementById('header-user-profile');
                const headerUserId = document.getElementById('header-user-id');
                
                if (headerLoginBtn) headerLoginBtn.style.display = 'none';
                if (headerUserProfile) headerUserProfile.style.display = 'flex';
                if (headerUserId) headerUserId.textContent = `[${loginId}] 님`;"""

    if target in js:
        js = js.replace(target, new_code)
        
        # Add Logout listener
        logout_logic = """
    // Logout Logic
    const logoutBtn = document.getElementById('header-logout-btn');
    if (logoutBtn && !logoutBtn.dataset.bound) {
        logoutBtn.dataset.bound = 'true';
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            window.isLoggedIn = false;
            window.currentUser = null;
            document.body.classList.remove('is-admin');
            document.body.classList.remove('is-student');
            
            const headerLoginBtn = document.getElementById('header-login-btn');
            const headerUserProfile = document.getElementById('header-user-profile');
            if (headerLoginBtn) {
                headerLoginBtn.style.display = 'flex';
                headerLoginBtn.innerHTML = `<span class="material-icons-round">login</span> 로그인`;
                headerLoginBtn.classList.remove('logged-in');
            }
            if (headerUserProfile) headerUserProfile.style.display = 'none';
            
            // Switch back to home
            const homeNavBtn = document.querySelector('[data-target="view-home"]');
            if (homeNavBtn) homeNavBtn.click();
            
            alert('로그아웃 되었습니다.');
        });
    }
"""
        target_hook = "    // Mobile Sync Modal Logic"
        if target_hook in js:
            js = js.replace(target_hook, f"{logout_logic}\n{target_hook}")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(js)
            print(f"Fixed header UI and logout in {filepath}")
    else:
        print(f"Target not found in {filepath}!!")

fix_header_ui('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
fix_header_ui('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
