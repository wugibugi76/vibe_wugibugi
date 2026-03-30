import re
import os

modal_html = """
<!-- Mobile Sync Modal -->
<div id="modal-mobile-sync" style="display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.8); z-index: 9999; justify-content: center; align-items: center; isolation: isolate;">
    <div style="background: #1A1120; padding: 30px; border-radius: 12px; width: 440px; text-align: center; border: 1px solid rgba(255,255,255,0.1); box-shadow: 0 20px 40px rgba(0,0,0,0.5);">
        <h2 style="margin-bottom: 15px; color: #fff;"><span class="material-icons-round" style="vertical-align: middle; color: #FF8E53;">phonelink_ring</span> 스마트폰 연동</h2>
        <div style="color: #A39B97; margin-bottom: 25px; font-size: 14px; text-align: left; line-height: 1.6; background: rgba(0,0,0,0.3); padding: 15px; border-radius: 8px;">
            1. <b>'ntfy'</b> 앱(무료) 다운로드<br>
            2. <b>'+'</b> 버튼 누르고 나만의 <u>영문/숫자 아이디</u> 로 <b>Subscribe(구독)</b><br>
            3. 방금 스마트폰에 입력한 그 아이디를 아래 빈칸에 작성하세요.
        </div>
        <input type="text" id="sync-topic-input" placeholder="예) vibe_hong_26" style="width: 100%; padding: 15px; margin-bottom: 15px; background: rgba(0,0,0,0.4); border: 1px solid rgba(255,255,255,0.2); color: #fff; border-radius: 8px; font-size: 16px;">
        <button id="btn-save-sync" style="background: linear-gradient(135deg, #FF6B6B, #FF8E53); color: #fff; font-weight: bold; border: none; padding: 15px 20px; border-radius: 8px; cursor: pointer; width: 100%; margin-bottom: 10px; transition: transform 0.2s;">연동 시작 및 알람 테스트 🚀</button>
        <button id="btn-close-sync" style="background: transparent; color: #A39B97; border: 1px solid rgba(255,255,255,0.1); padding: 12px 20px; border-radius: 8px; cursor: pointer; width: 100%; transition: background 0.2s;">닫기</button>
    </div>
</div>
"""

nav_button_html = """
                <li class="nav-item" id="nav-btn-mobile-sync" style="margin-top: auto; border-top: 1px solid rgba(255,255,255,0.05); padding-top: 15px; cursor: pointer;">
                    <span class="material-icons-round nav-icon text-accent">phonelink_ring</span>
                    <span class="nav-text" style="color: #fff; font-weight: bold;">앱 연동 (알람 설정)</span>
                </li>
"""

js_logic = """
// --- [스마트폰 연동 ntfy.sh 기능] ---
window.sendSmartphoneNotification = function(title, message) {
    const topic = localStorage.getItem('lmsNtfyTopic');
    if (!topic) return; // 연동 안되어있으면 무시
    
    fetch(`https://ntfy.sh/${topic}`, {
        method: 'POST',
        body: message,
        headers: {
            'Title': title,
            'Tags': 'bell,loudspeaker'
        }
    }).catch(err => console.log('Notification failed:', err));
};

document.addEventListener('DOMContentLoaded', () => {
    const modalSync = document.getElementById('modal-mobile-sync');
    const btnSyncMenu = document.getElementById('nav-btn-mobile-sync');
    const btnCloseSync = document.getElementById('btn-close-sync');
    const btnSaveSync = document.getElementById('btn-save-sync');
    const inputTopic = document.getElementById('sync-topic-input');

    if (modalSync && btnSyncMenu) {
        btnSyncMenu.addEventListener('click', () => {
            const currentTopic = localStorage.getItem('lmsNtfyTopic');
            if (currentTopic) inputTopic.value = currentTopic;
            modalSync.style.display = 'flex';
        });

        btnCloseSync.addEventListener('click', () => {
            modalSync.style.display = 'none';
        });

        btnSaveSync.addEventListener('click', () => {
            const val = inputTopic.value.trim();
            if(!val) {
                alert('연동할 앱 아이디를 입력해주세요!');
                return;
            }
            if(!/^[a-zA-Z0-9_\-]+$/.test(val)) {
                alert('잘못된 형식입니다. 영문 알파벳과 숫자만 사용해주세요.');
                return;
            }
            localStorage.setItem('lmsNtfyTopic', val);
            
            window.sendSmartphoneNotification('LMS 알림 테스트 🔔', '성공적으로 스마트폰 앱과 연결되었습니다!');
            
            alert(`[연결 성공] 이제 스마트폰으로 알람이 옵니다.\\n만약 폰에서 알림이 울리지 않았다면 ntfy 앱에서 '${val}'채널을 구독했는지 확인하세요.`);
            modalSync.style.display = 'none';
        });
    }
});
// ---------------------------------
"""

def repair_lms(target_dir):
    html_path = os.path.join(target_dir, 'index.html')
    js_path = os.path.join(target_dir, 'script.js')
    
    if not os.path.exists(html_path) or not os.path.exists(js_path): return

    with open(js_path, 'r', encoding='utf-8') as f:
        js = f.read()
    
    # 1. Strip ALL broken JS injections globally
    pattern = re.compile(r'\s*// --- \[스마트폰 연동 ntfy\.sh 기능\] ---.*?modalSync\.style\.display = \'none\';\n        \}\);\n    \}', re.DOTALL)
    js = re.sub(pattern, '', js)
    js = js.replace('// ---------------------------------', '')
    
    # 2. Re-inject completely safely at the TOP of the file (or bottom, outside DOMContentLoaded)
    if 'window.sendSmartphoneNotification' not in js:
        js = js_logic + '\n' + js
        
    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js)
        
    # 3. HTML Navbar injection
    with open(html_path, 'r', encoding='utf-8') as f:
        html = f.read()
        
    # Find sidebar </ul> and insert the nav item
    nav_pattern = re.compile(r'(<li class="nav-item" id="nav-btn-logout".*?</li>\s*)(</ul>)', re.DOTALL)
    if 'nav-btn-mobile-sync' not in html:
        html = re.sub(nav_pattern, r'\1' + nav_button_html + r'\n            \2', html)
    
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)
        
    print(f"Repaired {target_dir}")

repair_lms('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS')
repair_lms('/Users/changwookgil/Desktop/바이브코딩/데쉬보드')
