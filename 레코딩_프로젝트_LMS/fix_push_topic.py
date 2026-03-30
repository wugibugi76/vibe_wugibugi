import os
import re

def fix_global_push(filepath, global_topic, app_name):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # 1. Update window.sendSmartphoneNotification to use the global topic
    target_send = r"window\.sendSmartphoneNotification = function\(title, message\) \{(.*?)\};"
    
    new_send = f"""window.sendSmartphoneNotification = function(title, message) {{
        const topic = '{global_topic}';
        fetch(`https://ntfy.sh/`, {{
            method: 'POST',
            body: JSON.stringify({{
                topic: topic,
                title: title,
                message: message,
                tags: ['bell']
            }}),
            headers: {{
                'Content-Type': 'application/json'
            }}
        }}).catch(err => console.log('Notification failed:', err));
    }};"""
    
    # We use regex substitution targeting the function body
    js = re.sub(target_send, new_send, js, flags=re.DOTALL)
    
    # 2. Update the sync modal JS logic
    # Find btnSaveSync event listener and btnSyncMenu event listener
    # Actually, we can just rewrite the entire block for modalSync
    modal_logic_pattern = r"const modalSync = document\.getElementById\('modal-mobile-sync'\);(.*?)// ---------------------------------"
    
    new_modal_logic = f"""const modalSync = document.getElementById('modal-mobile-sync');
    const btnSyncMenu = document.getElementById('nav-btn-mobile-sync');
    const btnCloseSync = document.getElementById('btn-close-sync');
    const btnSaveSync = document.getElementById('btn-save-sync');
    const inputTopic = document.getElementById('sync-topic-input');

    if (modalSync && btnSyncMenu) {{
        btnSyncMenu.addEventListener('click', (e) => {{
            e.preventDefault();
            if (inputTopic) inputTopic.value = '{global_topic}';
            if (inputTopic) inputTopic.readOnly = true;
            modalSync.style.display = 'flex';
        }});

        btnCloseSync.addEventListener('click', () => {{
            modalSync.style.display = 'none';
        }});

        btnSaveSync.addEventListener('click', () => {{
            window.sendSmartphoneNotification('{app_name} 알림 테스트 🔔', '성공적으로 스마트폰 앱과 연결되었습니다!');
            alert(`[테스트 발송 성공]\\n스마트폰 ntfy 앱에서 '{global_topic}' 채널을 구독했다면 방금 알림이 울렸을 것입니다.`);
            modalSync.style.display = 'none';
        }});
    }}
    // ---------------------------------"""
    
    js = re.sub(modal_logic_pattern, new_modal_logic, js, flags=re.DOTALL)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(js)

# Fix Dashboard LMS
fix_global_push('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js', 'vibe_music_class_alert', '음악제작실습')
# Fix Recording Project LMS
fix_global_push('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js', 'vibe_rec_project_alert', '레코딩 프로젝트')

print("Global push configured for both LMS!")
