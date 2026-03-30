import os

RECOVERY_JS = """
    // ==== RECOVERED LOGIC BEGIN ====
    
    // Assignment Board Logic
    const assignmentForm = document.getElementById('new-assignment-form');
    if (assignmentForm) {
        assignmentForm.addEventListener('submit', (e) => {
            e.preventDefault();
            alert('과제가 성공적으로 제출되었습니다.');
            if (window.sendSmartphoneNotification) {
                window.sendSmartphoneNotification('과제 제출 알림 📌', '새로운 과제가 제출되었습니다.');
            }
            assignmentForm.reset();
        });
    }

    // Modal UI Toggles
    const showSetPwBtn = document.getElementById('show-set-pw');
    const showLoginFromSetBtn = document.getElementById('show-login-from-set');
    const showResetPwBtn = document.getElementById('show-reset-pw');
    const showLoginFromResetBtn = document.getElementById('show-login-from-reset');
    
    const cardLogin = document.getElementById('card-login');
    const cardSetPassword = document.getElementById('card-set-password');
    const cardResetPassword = document.getElementById('card-reset-password');
    let failedLoginCount = 0;

    if (showSetPwBtn && showLoginFromSetBtn && cardLogin && cardSetPassword) {
        showSetPwBtn.addEventListener('click', (e) => {
            e.preventDefault();
            cardLogin.style.display = 'none';
            if (cardResetPassword) cardResetPassword.style.display = 'none';
            cardSetPassword.style.display = 'block';
        });
        
        showLoginFromSetBtn.addEventListener('click', (e) => {
            e.preventDefault();
            cardSetPassword.style.display = 'none';
            if (cardResetPassword) cardResetPassword.style.display = 'none';
            cardLogin.style.display = 'block';
            failedLoginCount = 0;
        });
    }

    if (showResetPwBtn && showLoginFromResetBtn && cardLogin && cardResetPassword) {
        showResetPwBtn.addEventListener('click', (e) => {
            e.preventDefault();
            cardLogin.style.display = 'none';
            if (cardSetPassword) cardSetPassword.style.display = 'none';
            cardResetPassword.style.display = 'block';
        });

        showLoginFromResetBtn.addEventListener('click', (e) => {
            e.preventDefault();
            cardResetPassword.style.display = 'none';
            if (cardSetPassword) cardSetPassword.style.display = 'none';
            cardLogin.style.display = 'block';
            failedLoginCount = 0;
        });
    }

    // Set Password Logic
    const setPwForm = document.getElementById('set-pw-form');
    if (setPwForm) {
        setPwForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const inputs = setPwForm.querySelectorAll('input');
            const uid = inputs[0].value.trim();
            const pw = inputs[1].value;
            const pwConfirm = inputs[2].value;
            
            if (pw !== pwConfirm) {
                alert('비밀번호가 일치하지 않습니다.');
                return;
            }
            
            localStorage.setItem('lmsUserId', uid);
            localStorage.setItem('lmsUserPw', pw);
            alert('비밀번호가 성공적으로 설정되었습니다. 이제 로그인해주세요.');
            
            if(cardSetPassword && cardLogin) {
                cardSetPassword.style.display = 'none';
                cardLogin.style.display = 'block';
            }
        });
    }
    
    // Reset Password Logic
    const resetPwForm = document.getElementById('reset-pw-form');
    if (resetPwForm) {
        resetPwForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const inputs = resetPwForm.querySelectorAll('input');
            const uid = inputs[0].value.trim();
            
            const storedId = localStorage.getItem('lmsUserId');
            if (uid !== storedId && uid !== 'admin') {
                alert('해당 학번/교번으로 등록된 계정을 찾을 수 없습니다.');
                return;
            }
            
            const newPw = inputs[1].value;
            const pwConfirm = inputs[2].value;
            
            if(newPw !== pwConfirm) {
                alert('새 비밀번호가 일치하지 않습니다.');
                return;
            }
            
            localStorage.setItem('lmsUserPw', newPw);
            alert('비밀번호가 성공적으로 재발급되었습니다. 새로운 비밀번호로 로그인해주세요.');
            
            if(cardResetPassword && cardLogin) {
                cardResetPassword.style.display = 'none';
                cardLogin.style.display = 'block';
            }
        });
    }

    // Main Login Logic
    const loginFormLocal = document.getElementById('login-form-local');
    if (loginFormLocal) {
        loginFormLocal.addEventListener('submit', (e) => {
            e.preventDefault();
            
            const inputs = loginFormLocal.querySelectorAll('input');
            const loginId = inputs[0].value.trim();
            const loginPw = inputs[1].value;
            
            const storedId = localStorage.getItem('lmsUserId');
            const storedPw = localStorage.getItem('lmsUserPw');
            
            if (loginId === 'admin' || (loginId === storedId && loginPw === storedPw)) {
                // Success
                window.currentUser = loginId;
                
                // Close modal
                const modal = document.getElementById('login-modal');
                if (modal) modal.style.display = 'none';
                
                // Update UI elements
                const loginBtn = document.querySelector('.header-login-btn');
                if (loginBtn) {
                    loginBtn.innerHTML = `<span class="material-icons-round">account_circle</span> ${loginId}`;
                    loginBtn.classList.add('logged-in');
                }
                
                // Admin mode toggle
                if (loginId === 'admin' || loginId === '교수') {
                    document.body.classList.add('is-admin');
                    alert('관리자 모드로 로그인되었습니다.');
                } else {
                    document.body.classList.remove('is-admin');
                    document.body.classList.add('is-student');
                    alert('로그인되었습니다!');
                }
                
                failedLoginCount = 0;
            } else {
                if (!storedId) {
                    alert('등록된 사용자가 아닙니다. 하단의 [비밀번호 설정]을 눌러 학번/교번 및 비밀번호를 먼저 등록해 주세요.');
                    return;
                }
                failedLoginCount++;
                if (failedLoginCount >= 5) {
                    alert('비밀번호를 5회 이상 틀렸습니다. 하단의 "비밀번호 재발급" 버튼을 이용해 주세요.');
                    const pFindBtn = document.querySelector('.login-links .link:last-child');
                    if (pFindBtn) {
                        pFindBtn.style.color = '#ff6b6b';
                        pFindBtn.style.fontWeight = 'bold';
                    }
                } else {
                    alert(`학번/교번 또는 비밀번호가 올바르지 않습니다. (실패: ${failedLoginCount}회)`);
                }
            }
        });
    }

    // Mobile Sync Modal Logic
    const mobileSyncBtn = document.getElementById('mobile-sync-menu');
    const mobileSyncModal = document.getElementById('mobile-sync-modal');
    const closeMobileSync = document.getElementById('close-mobile-sync');
    const sendTestPushBtn = document.getElementById('send-test-push');
    
    if (mobileSyncBtn && mobileSyncModal) {
        mobileSyncBtn.addEventListener('click', (e) => {
            e.preventDefault();
            mobileSyncModal.style.display = 'flex';
        });
    }
    if (closeMobileSync && mobileSyncModal) {
        closeMobileSync.addEventListener('click', () => {
            mobileSyncModal.style.display = 'none';
        });
    }
    if (mobileSyncModal) {
        window.addEventListener('click', (e) => {
            if (e.target === mobileSyncModal) mobileSyncModal.style.display = 'none';
        });
    }
    if (sendTestPushBtn) {
        sendTestPushBtn.addEventListener('click', () => {
             if(window.sendSmartphoneNotification) {
                 window.sendSmartphoneNotification('스마트폰 알림 연동 테스트 발송 🔔', '성공적으로 스마트폰 앱과 연결되었습니다!');
             }
             alert('스마트폰으로 테스트 알림을 발송했습니다.');
        });
    }
    // ==== RECOVERED LOGIC END ====
"""

def restore_js(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # Prepend RECOVERY_JS right before the Re-render when auth changes hook
    target_hook = r"    // Re-render when auth changes"
    if "RECOVERED LOGIC BEGIN" not in js and target_hook in js:
        js = js.replace(target_hook, f"{RECOVERY_JS}\n{target_hook}")
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(js)
            print(f"Restored file: {filepath}")

restore_js('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
restore_js('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
