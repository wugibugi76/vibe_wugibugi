import os

def inject_qna_form_logic(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    new_qna_logic = """
    // ==== RECOVERED QNA FORM LOGIC ====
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
                if(window.sendSmartphoneNotification) {
                    window.sendSmartphoneNotification('새로운 Q&A 등록 📝', `${author}님: ${msgBody}`);
                }
                
                if (window.addInAppNotification) {
                    window.addInAppNotification(`새로운 Q&A 📝`, `${author}님이 질문을 작성했습니다.`, 'view-qna');
                }
                
                alert('질문이 성공적으로 등록되었습니다! 조교나 교수님이 곧 확인합니다.');
                qnaForm.reset();
            }
        });
    }
    // ================================
"""

    if "qnaForm.addEventListener('submit'" not in js:
        target_hook = "    // Message Board Logic"
        if target_hook in js:
            js = js.replace(target_hook, f"{new_qna_logic}\n{target_hook}")
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(js)
                print(f"Injected QnA Form Logic into {filepath}")
        else:
            print(f"Hook not found in {filepath}!")

inject_qna_form_logic('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
inject_qna_form_logic('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
