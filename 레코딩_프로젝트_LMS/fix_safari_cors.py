import os
import re

def fix_smart_push(filepath, topic):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    target_method = r"window\.sendSmartphoneNotification = function\(title, message\) \{[\s\S]*?\}\)\.catch\(err => console\.log\('Notification failed:', err\)\);\n    \};"

    new_method = f"""window.sendSmartphoneNotification = function(title, message) {{
        fetch('https://ntfy.sh/', {{
            method: 'POST',
            body: JSON.stringify({{
                topic: '{topic}',
                title: title,
                message: message,
                tags: ['bell']
            }})
            // IMPORTANT: Purposefully omitting 'Content-Type: application/json' 
            // to trick mobile browsers into sending it as text/plain, bypassing CORS preflights
        }}).catch(err => console.log('Notification failed:', err));
    }};"""

    if re.search(target_method, js):
        js = re.sub(target_method, new_method, js)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(js)
            print(f"Fixed Push API for {filepath}")
    else:
        print(f"Target pattern not found in {filepath}")

fix_smart_push('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js', 'vibe_rec_project_alert')
fix_smart_push('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js', 'vibe_music_class_alert')
