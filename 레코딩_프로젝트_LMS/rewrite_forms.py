import os
import re

def rewrite_forms(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # Find the message form block
    target_msg = r"    // Message Board Logic\n    const messageForm = document\.getElementById\('new-message-form'\);\n    const messageListContainer = document\.getElementById\('message-list-container'\);\n    \n    if \(messageForm && messageListContainer\) \{\n        messageForm\.addEventListener\('submit', \(e\) => \{[\s\S]*?\n        \}\);\n    \}"
    
    new_msg = """    // Message Board Logic
    const messageForm = document.getElementById('new-message-form');
    if (messageForm) {
        messageForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const author = document.getElementById('msg-author').value.trim();
            const content = document.getElementById('msg-content').value.trim();
            
            if (author && content) {
                // Save to history
                window.lmsMessages = window.lmsMessages || [];
                window.lmsMessages.unshift({
                    author: author,
                    content: content,
                    time: Date.now()
                });
                localStorage.setItem('lmsMessages', JSON.stringify(window.lmsMessages));
                if (window.renderMessageBoard) window.renderMessageBoard();

                window.sendSmartphoneNotification('새로운 다정한 메시지 ✉️', `${author}님: ${content}`);
                if (window.addInAppNotification) {
                    window.addInAppNotification(`새 다정한 메시지 ✉️`, `${author}님이 메시지를 남겼습니다.`, 'view-messages');
                }
                alert('메시지가 성공적으로 전달 및 등록되었습니다!');
                messageForm.reset();
            }
        });
    }"""
    
    js = re.sub(target_msg, new_msg, js)
    
    
    # Find the QnA form block
    target_qna = r"    // Q&A Board Logic\n    const qnaForm = document\.getElementById\('new-qna-form'\);\n    const qnaListContainer = document\.getElementById\('qna-list-container'\);\n    \n    if \(qnaForm && qnaListContainer\) \{\n        qnaForm\.addEventListener\('submit', \(e\) => \{[\s\S]*?\n        \}\);\n    \}"

    new_qna = """    // Q&A Board Logic
    const qnaForm = document.getElementById('new-qna-form');
    if (qnaForm) {
        qnaForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const author = document.getElementById('qna-author').value.trim();
            const title = document.getElementById('qna-title').value.trim();
            const content = document.getElementById('qna-content').value.trim();
            const privateCheckbox = document.getElementById('qna-private');
            const isPrivate = privateCheckbox ? privateCheckbox.checked : false;
            
            if (author && title && content) {
                // Save to history
                window.lmsQnA = window.lmsQnA || [];
                window.lmsQnA.unshift({
                    author: author,
                    title: title,
                    content: content,
                    isPrivate: isPrivate,
                    time: Date.now()
                });
                localStorage.setItem('lmsQnA', JSON.stringify(window.lmsQnA));
                if (window.renderQnABoard) window.renderQnABoard();

                const msgBody = isPrivate ? `[비밀글] ${title}` : `[질문] ${title}`;
                window.sendSmartphoneNotification('새로운 Q&A 등록 📝', `${author}님: ${msgBody}`);
                
                if (window.addInAppNotification) {
                    window.addInAppNotification(`새로운 Q&A 📝`, `${author}님이 질문을 작성했습니다.`, 'view-qna');
                }
                
                alert('질문이 성공적으로 등록되었습니다! 조교나 교수님이 곧 확인합니다.');
                qnaForm.reset();
            }
        });
    }"""
    
    js = re.sub(target_qna, new_qna, js)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(js)
        print(f"Patched {filepath}")

rewrite_forms('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
rewrite_forms('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
