import os
import re

def fix_html_modal_dashboard(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    target_original_modal = r'<div class="modal-overlay" id="modal-mobile-sync" style="display: none;">.*?</div>\s*</div>\s*</div>'
    
    new_modal = """<div class="modal-overlay" id="modal-mobile-sync" style="display: none;">
        <div class="modal-content glass-panel" style="max-width: 400px; text-align: center;">
            <div class="modal-header">
                <h2>📱 스마트폰 PUSH 설정</h2>
                <button class="icon-btn" id="btn-close-sync">
                    <span class="material-icons-round">close</span>
                </button>
            </div>
            <div class="modal-body">
                <p style="margin-bottom: 20px; color: var(--text-secondary); line-height: 1.5;">
                    학생들이 메시지나 답변을 남길 때 내 스마트폰으로 실시간 무료 알림을 받습니다.<br><br>
                    1. 안드로이드/아이폰에서 <strong>Ntfy</strong> 앱을 설치하세요.<br>
                    2. 앱에서 아래의 고정 채널명을 <strong>구독(Subscribe)</strong>만 하시면 됩니다!
                </p>
                
                <div class="form-group" style="text-align: left;">
                    <label>고정 알림 채널명 (수정 불가)</label>
                    <input type="text" id="sync-topic-input" class="form-control" autocomplete="off" placeholder="자동 할당됨" readonly style="background: rgba(255,255,255,0.05); color: #00E5FF; font-weight: bold; text-align: center;">
                </div>
                
                <button class="btn btn-primary" id="btn-save-sync" style="width: 100%; justify-content: center; margin-top: 15px;">
                    테스트 푸시 발송하기 🔔
                </button>
            </div>
        </div>
    </div>"""
    
    if re.search(target_original_modal, html, re.DOTALL):
        html = re.sub(target_original_modal, new_modal, html, flags=re.DOTALL)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)

fix_html_modal_dashboard('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/index.html')
print("Dashboard HTML modal updated.")
