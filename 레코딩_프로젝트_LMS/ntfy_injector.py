import re
import os

modal_html = """
<!-- Mobile Sync Modal -->
<div id="modal-mobile-sync" style="display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.8); z-index: 9999; justify-content: center; align-items: center; isolation: isolate;">
    <div style="background: #1A1120; padding: 30px; border-radius: 12px; width: 440px; text-align: center; border: 1px solid rgba(255,255,255,0.1); box-shadow: 0 20px 40px rgba(0,0,0,0.5);">
        <h2 style="margin-bottom: 15px; color: #fff;"><span class="material-icons-round" style="vertical-align: middle; color: #FF8E53;">phonelink_ring</span> 스마트폰 알림 연동 시스템</h2>
        <div style="color: #A39B97; margin-bottom: 25px; font-size: 14px; text-align: left; line-height: 1.6; background: rgba(0,0,0,0.3); padding: 15px; border-radius: 8px;">
            <strong style="color: #fff;">[ 연동 프로세싱 방법 ]</strong><br>
            1. 스마트폰(iPhone/안드로이드) 앱마켓에서 <b>'ntfy'</b> 앱(무료)을 다운받으세요.<br>
            2. 앱에서 우측 하단 <b>'+'</b> 버튼을 누르고, 남들이 모르는 나만의 <u>영문/숫자 아이디</u>(예: vibe_hong_26)를 입력하여 <b>Subscribe(구독)</b> 하세요.<br>
            3. 방금 스마트폰에 입력한 그 아이디를 아래 빈칸에 작성하세요.<br>
            4. 이제 홈페이지에 글(과제, Q&A)이 올라오면 내 폰으로 즉각 푸시 알람이 옵니다!
        </div>
        <input type="text" id="sync-topic-input" placeholder="예) vibe_hong_26" style="width: 100%; padding: 15px; margin-bottom: 15px; background: rgba(0,0,0,0.4); border: 1px solid rgba(255,255,255,0.2); color: #fff; border-radius: 8px; font-size: 16px;">
        <button id="btn-save-sync" style="background: linear-gradient(135deg, #FF6B6B, #FF8E53); color: #fff; font-weight: bold; border: none; padding: 15px 20px; border-radius: 8px; cursor: pointer; width: 100%; margin-bottom: 10px; transition: transform 0.2s;">연동 시작 및 테스트 알람 보내기 🚀</button>
        <button id="btn-close-sync" style="background: transparent; color: #A39B97; border: 1px solid rgba(255,255,255,0.1); padding: 12px 20px; border-radius: 8px; cursor: pointer; width: 100%; transition: background 0.2s;">닫기</button>
    </div>
</div>
"""

nav_button_html = """
                <li class="nav-item" id="nav-btn-mobile-sync" style="margin-top: auto; border-top: 1px solid rgba(255,255,255,0.05); padding-top: 15px; cursor: pointer;">
                    <span class="material-icons-round nav-icon" style="color: #FF8E53;">phonelink_ring</span>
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
            // 영문, 숫자 체크 (권장)
            if(!/^[a-zA-Z0-9_\-]+$/.test(val)) {
                alert('잘못된 형식입니다. 영문 알파벳과 숫자만 사용해주세요.');
                return;
            }
            localStorage.setItem('lmsNtfyTopic', val);
            
            // 테스트 전송
            window.sendSmartphoneNotification('LMS 알림 테스트 🔔', '성공적으로 스마트폰 앱과 연결되었습니다! 이제부터 알람이 발생하면 이곳으로 전송됩니다.');
            
            alert(`[연결 성공] 이제 스마트폰으로 알람이 옵니다.\\n만약 폰에서 알림이 울리지 않았다면 ntfy 앱에서 '${val}'채널을 구독했는지 확인하세요.`);
            modalSync.style.display = 'none';
        });
    }
"""

def inject_lms(target_dir):
    html_path = os.path.join(target_dir, 'index.html')
    js_path = os.path.join(target_dir, 'script.js')
    
    # Check if paths exist
    if not os.path.exists(html_path) or not os.path.exists(js_path):
        print(f"Skipping {target_dir}")
        return

    with open(html_path, 'r', encoding='utf-8') as f:
        html = f.read()
    with open(js_path, 'r', encoding='utf-8') as f:
        js = f.read()

    # 1. Inject UI elements into HTML if not present
    if "modal-mobile-sync" not in html:
        html = html.replace('</body>', modal_html + '\n</body>')
    
    if "nav-btn-mobile-sync" not in html:
        # insert right before </ul> of nav-menu
        html = html.replace('</ul>\n            </div>\n            \n            <!-- Dashboard Views -->', nav_button_html + '\n            </ul>\n            </div>\n            \n            <!-- Dashboard Views -->')

    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)

    # 2. Inject JS Hooks if not present
    if "sendSmartphoneNotification" not in js:
        # inject global logic just before `document.addEventListener` ends
        js = js.replace('});\n', js_logic + '\n});\n')
        
        # Inject hook into message post
        msg_hook = r"messageListContainer\.insertBefore\(newMessage, messageListContainer\.firstChild\);\n                \n                // Clear inputs"
        if re.search(msg_hook, js):
            js = re.sub(msg_hook, r"messageListContainer.insertBefore(newMessage, messageListContainer.firstChild);\n                \n                window.sendSmartphoneNotification('새로운 다정한 메시지 ✉️', `${author}님: ${content}`);\n                \n                // Clear inputs", js)

        # Inject hook into Assignment Upload
        assign_hook = r"alert\(`\[완료\] \$\{name\}\(\$\{studentId\}\)님의 \$\{week\}주차 과제가 성공적으로 제출되었습니다!\\n파일: \$\{fileInput\.files\[0\]\.name\}`\);"
        if re.search(assign_hook, js):
            js = re.sub(assign_hook, r"alert(`[완료] ${name}(${studentId})님의 ${week}주차 과제가 성공적으로 제출되었습니다!\\n파일: ${fileInput.files[0].name}`);\n            window.sendSmartphoneNotification('새로운 과제 업로드 📤', `${name}님의 ${week}주차 과제 (${fileInput.files[0].name}) 가 제출되었습니다.`);", js)

        # Inject hook into QnA Upload
        qna_hook = r"alert\('소중한 질문이 성공적으로 등록되었습니다!'\);"
        if re.search(qna_hook, js):
            js = re.sub(qna_hook, r"window.sendSmartphoneNotification('새로운 Q&A 질문 등록 ❓', `[${sanitizedTitle}] - ${sanitizedContent}`);\n                alert('소중한 질문이 성공적으로 등록되었습니다!');", js)

    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js)
    print(f"Successfully integrated mobile push system in {target_dir}")

inject_lms('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS')
inject_lms('/Users/changwookgil/Desktop/바이브코딩/데쉬보드')
