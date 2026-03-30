import os
import re

JS_INJECT = """
    // ---------------- Message / QnA History ----------------
    window.lmsMessages = JSON.parse(localStorage.getItem('lmsMessages')) || [];
    window.lmsQnA = JSON.parse(localStorage.getItem('lmsQnA')) || [];

    window.deleteMessage = function(idx) {
        if(confirm("정말 이 삭제하시겠습니까?")) {
            window.lmsMessages.splice(idx, 1);
            localStorage.setItem('lmsMessages', JSON.stringify(window.lmsMessages));
            window.renderMessageBoard();
        }
    };

    window.deleteQnA = function(idx) {
        if(confirm("정말 이 질문을 삭제하시겠습니까?")) {
            window.lmsQnA.splice(idx, 1);
            localStorage.setItem('lmsQnA', JSON.stringify(window.lmsQnA));
            window.renderQnABoard();
        }
    };

    window.renderMessageBoard = function() {
        const listContainer = document.getElementById('message-list-container');
        if (!listContainer) return;
        listContainer.innerHTML = '';
        
        if (window.lmsMessages.length === 0) {
            listContainer.innerHTML = '<div style="text-align:center; padding: 40px; color: #646A85;">등록된 메시지가 없습니다.</div>';
            return;
        }
        
        window.lmsMessages.forEach((msg, idx) => {
            const d = new Date(msg.time);
            const dateStr = d.toLocaleDateString() + ' ' + d.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
            
            const card = document.createElement('div');
            card.className = 'message-card';
            
            let deleteBtnHTML = '';
            // Only admin can see and use this delete button!
            if (document.body.classList.contains('is-admin')) {
                deleteBtnHTML = `<button class="btn-delete-item admin-only-btn" onclick="window.deleteMessage(${idx})">
                    <span class="material-icons-round" style="font-size:18px;">delete</span>
                </button>`;
            }
            
            card.innerHTML = `
                <div class="message-card-header">
                    <div class="message-author">
                        <span class="material-icons-round" style="color:var(--primary-color);">face</span> ${msg.author}
                    </div>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span class="message-date">${dateStr}</span>
                        ${deleteBtnHTML}
                    </div>
                </div>
                <div class="message-body">${msg.content}</div>
            `;
            listContainer.appendChild(card);
        });
    };

    window.renderQnABoard = function() {
        const qnaContainer = document.getElementById('qna-list-container');
        if(!qnaContainer) return;
        
        let dynamicList = document.getElementById('qna-dynamic-list');
        if (!dynamicList) {
            dynamicList = document.createElement('div');
            dynamicList.id = 'qna-dynamic-list';
            qnaContainer.insertBefore(dynamicList, qnaContainer.firstChild);
        }
        
        dynamicList.innerHTML = '';
        
        window.lmsQnA.forEach((q, idx) => {
            const d = new Date(q.time);
            const dateStr = d.toLocaleDateString() + ' ' + d.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
            
            const details = document.createElement('details');
            details.className = 'qna-item';
            
            let deleteBtnHTML = '';
            if (document.body.classList.contains('is-admin')) {
                deleteBtnHTML = `<button class="btn-delete-item admin-only-btn qna-delete-btn" onclick="window.deleteQnA(${idx})">
                    <span class="material-icons-round" style="font-size:18px;">delete</span>
                </button>`;
            }
            
            let qTitleHTML = `<div class="q-title">${q.title}</div>`;
            let aTextHTML = q.content;
            
            if (q.isPrivate) {
                if(document.body.classList.contains('is-admin') || true) {
                    qTitleHTML = `<div class="q-title text-muted"><span class="material-icons-round lock-icon" style="font-size:16px;">lock</span> [비밀글] ${q.title}</div>`;
                    aTextHTML = `[비밀글 내용]<br>` + q.content;
                } else {
                    qTitleHTML = `<div class="q-title text-muted"><span class="material-icons-round lock-icon" style="font-size:16px;">lock</span> 비밀글입니다.</div>`;
                    aTextHTML = `작성자와 관리자만 볼 수 있습니다.`;
                }
            }
            
            details.innerHTML = `
                <summary class="qna-summary">
                    <div class="q-icon" style="color:var(--primary-color);">Q</div>
                    ${qTitleHTML}
                    ${deleteBtnHTML}
                    <span class="material-icons-round expand-icon">expand_more</span>
                </summary>
                <div class="qna-answer">
                    <div class="a-icon" style="background:var(--bg-lighter);">👤</div>
                    <div class="a-text">
                        <strong>${q.author}</strong> <span class="a-date">${dateStr}</span><br><br>
                        ${aTextHTML}
                    </div>
                </div>
            `;
            dynamicList.appendChild(details);
        });
    };

    // Re-render when auth changes
    const originalAdminHook = document.body.classList.add;
    document.body.classList.add = function() {
        originalAdminHook.apply(this, arguments);
        if(arguments[0] === 'is-admin') {
            window.renderMessageBoard();
            window.renderQnABoard();
        }
    };
    const originalAdminHookRm = document.body.classList.remove;
    document.body.classList.remove = function() {
        originalAdminHookRm.apply(this, arguments);
        if(arguments[0] === 'is-admin') {
            window.renderMessageBoard();
            window.renderQnABoard();
        }
    };
    
    // Initial Render
    setTimeout(() => {
        window.renderMessageBoard();
        window.renderQnABoard();
    }, 100);
    // ---------------------------------
"""

def patch_script(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # 1. We inject JS_INJECT at the bottom of DOMContentLoaded
    target_end = "});\n\n// Add missing ViewSelector functionality"
    if target_end in js and "window.renderMessageBoard = function()" not in js:
        js = js.replace(target_end, f"{JS_INJECT}\n{target_end}")
    elif "window.renderMessageBoard" not in js:
        # Fallback if target_end is not exactly matched
        js = re.sub(r'\}\);\s*$', f"{JS_INJECT}\n}});\n", js)

    # 2. We patch the MESSAGE form submit listener
    target_msg_submit = """const newMsgForm = document.getElementById('new-message-form');
    if (newMsgForm) {
        newMsgForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const author = document.getElementById('msg-author').value;
            const content = document.getElementById('msg-content').value;
            window.sendSmartphoneNotification('새로운 다정한 메시지 ✉️', `${author}님: ${content}`);
            if (window.addInAppNotification) {
                window.addInAppNotification(`새 다정한 메시지 ✉️`, `${author}님이 메시지를 남겼습니다.`, 'view-messages');
            }
            alert('메시지가 성공적으로 전달되었습니다!');
            newMsgForm.reset();
        });
    }"""
    
    new_msg_submit = """const newMsgForm = document.getElementById('new-message-form');
    if (newMsgForm) {
        newMsgForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const author = document.getElementById('msg-author').value;
            const content = document.getElementById('msg-content').value;
            
            // Save to history
            window.lmsMessages.unshift({
                author: author,
                content: content,
                time: Date.now()
            });
            localStorage.setItem('lmsMessages', JSON.stringify(window.lmsMessages));
            window.renderMessageBoard();

            window.sendSmartphoneNotification('새로운 다정한 메시지 ✉️', `${author}님: ${content}`);
            if (window.addInAppNotification) {
                window.addInAppNotification(`새 다정한 메시지 ✉️`, `${author}님이 메시지를 남겼습니다.`, 'view-messages');
            }
            alert('메시지가 성공적으로 전달 및 등록되었습니다!');
            newMsgForm.reset();
        });
    }"""
    
    js = js.replace(target_msg_submit, new_msg_submit)

    # 3. We patch the QNA form submit listener
    target_qna_submit = """const newQnaForm = document.getElementById('new-qna-form');
    if (newQnaForm) {
        newQnaForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const author = document.getElementById('qna-author').value;
            const title = document.getElementById('qna-title').value;
            const isPrivate = document.getElementById('qna-private').checked;
            
            const msgBody = isPrivate ? `[비밀글] ${title}` : `[질문] ${title}`;
            window.sendSmartphoneNotification('새로운 Q&A 등록 📝', `${author}님: ${msgBody}`);
            
            if (window.addInAppNotification) {
                window.addInAppNotification(`새로운 Q&A 📝`, `${author}님이 질문을 작성했습니다.`, 'view-qna');
            }
            
            alert('질문이 성공적으로 등록되었습니다! 조교나 관리자가 곧 확인합니다.');
            newQnaForm.reset();
        });
    }"""
    
    new_qna_submit = """const newQnaForm = document.getElementById('new-qna-form');
    if (newQnaForm) {
        newQnaForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const author = document.getElementById('qna-author').value;
            const title = document.getElementById('qna-title').value;
            const content = document.getElementById('qna-content').value || '(내용 없음)';
            const isPrivate = document.getElementById('qna-private').checked;
            
            // Save to history
            window.lmsQnA.unshift({
                author: author,
                title: title,
                content: content,
                isPrivate: isPrivate,
                time: Date.now()
            });
            localStorage.setItem('lmsQnA', JSON.stringify(window.lmsQnA));
            window.renderQnABoard();

            const msgBody = isPrivate ? `[비밀글] ${title}` : `[질문] ${title}`;
            window.sendSmartphoneNotification('새로운 Q&A 등록 📝', `${author}님: ${msgBody}`);
            
            if (window.addInAppNotification) {
                window.addInAppNotification(`새로운 Q&A 📝`, `${author}님이 질문을 작성했습니다.`, 'view-qna');
            }
            
            alert('질문이 성공적으로 등록되었습니다! 조교나 교수님이 곧 확인합니다.');
            newQnaForm.reset();
        });
    }"""
    
    js = js.replace(target_qna_submit, new_qna_submit)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(js)
        print(f"Patched {filepath}")

patch_script('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
patch_script('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
