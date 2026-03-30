import os

def check_and_add_admin_login(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    # Find the login submit button
    target = '<button type="submit" class="auth-submit-btn">로그인</button>'
    
    admin_btn = """<button type="submit" class="auth-submit-btn">로그인</button>
                            <button type="button" id="btn-admin-auto-login" class="auth-submit-btn" style="background: transparent; margin-top: 10px; border: 1px dashed rgba(0,229,255,0.4); color: #00E5FF; font-size: 13px;">
                                <span class="material-icons-round" style="font-size: 16px; margin-right: 5px; vertical-align: middle;">admin_panel_settings</span>시스템 관리자 (교수/조교) 간편 로그인
                            </button>"""
                            
    if target in html and "btn-admin-auto-login" not in html:
        html = html.replace(target, admin_btn)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
            print(f"Added Admin Login HTML button to {filepath}")

    # Now add the JS binding to script.js
    js_path = filepath.replace('index.html', 'script.js')
    if os.path.exists(js_path):
        with open(js_path, 'r', encoding='utf-8') as f:
            js = f.read()
            
        js_hook = """
    // ==== ADMIN AUTO LOGIN BOUND ====
    const btnAdminAutoLogin = document.getElementById('btn-admin-auto-login');
    if (btnAdminAutoLogin) {
        btnAdminAutoLogin.addEventListener('click', () => {
            const idInput = document.getElementById('loginId');
            const pwInput = document.getElementById('loginPw');
            if(idInput) idInput.value = 'admin';
            if(pwInput) pwInput.value = '1234'; // Dummy password
            
            // Trigger form submission naturally
            const loginForm = document.querySelector('.login-form');
            if(loginForm) {
                // We dispatch a custom or manual submit event, or just click the native submit btn
                const submitEvent = new Event('submit', {
                    bubbles: true,
                    cancelable: true,
                });
                loginForm.dispatchEvent(submitEvent);
            }
        });
    }
    """
        
        target_js_hook = "    // Mobile Sync Modal Logic"
        if target_js_hook in js and "btn-admin-auto-login" not in js:
            js = js.replace(target_js_hook, js_hook + "\n" + target_js_hook)
            with open(js_path, 'w', encoding='utf-8') as f:
                f.write(js)
                print(f"Added Admin Login JS Hook to {js_path}")


check_and_add_admin_login('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/index.html')
check_and_add_admin_login('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/index.html')
