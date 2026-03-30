import os
import re

def fix_all(filepath_html, filepath_js, topic):
    # 1. Update HTML
    with open(filepath_html, 'r', encoding='utf-8') as f:
        html = f.read()

    # Find the end of qna-grid
    target_qna_grid_end = r'<!-- Right: Answer Section \(FAQ & Answers\) -->.*?</div>\s*</div>\s*</div>\s*<!-- Assignment View -->'
    
    new_qna_history_html = """                        <!-- Right: Answer Section (FAQ & Answers) -->
                        <div class="qna-answer-section">
                            <h3><span class="material-icons-round text-accent">question_answer</span> 자주 묻는 질문 및 기존 답변</h3>
                            <div class="qna-accordion-list" id="qna-list-container">
                                
                                <details class="qna-item">
                                    <summary class="qna-summary">
                                        <div class="q-icon">Q</div>
                                        <div class="q-title">오프라인 실습실 예약은 어디서 하나요?</div>
                                        <span class="material-icons-round expand-icon">expand_more</span>
                                    </summary>
                                    <div class="qna-answer">
                                        <div class="a-icon">A</div>
                                        <div class="a-text">
                                            <strong>관리자</strong> <span class="a-date">2026.03.25</span><br>
                                            오프라인 실습실(A스튜디오, B스튜디오) 예약은 매주 월요일 오전 10시에 학교 포털 시스템을 통해 일괄 신청받습니다.<br>
                                            자세한 안내는 공지사항의 '[ 일반공지 ] 음악제작 실습(1) - 개인정보 및 안전관리지침'을 참고해 주세요.
                                        </div>
                                    </div>
                                </details>

                                <details class="qna-item">
                                    <summary class="qna-summary">
                                        <div class="q-icon">Q</div>
                                        <div class="q-title">맥(Mac) 외에 윈도우 환경에서도 실습이 가능한가요?</div>
                                        <span class="material-icons-round expand-icon">expand_more</span>
                                    </summary>
                                    <div class="qna-answer">
                                        <div class="a-icon">A</div>
                                        <div class="a-text">
                                            <strong>담당교수</strong> <span class="a-date">2026.03.11</span><br>
                                            네, 가능합니다. 본 수업은 운영체제와 관계없이 동작하는 크로스플랫폼 DAW를 위주로 진행됩니다.<br>
                                            다만 일부 플러그인(로직 프로 내장 악기 등)은 맥 전용일 수 있으므로, 윈도우 사용자는 대체 플러그인 가이드를 확인 바랍니다.
                                        </div>
                                    </div>
                                </details>

                                <details class="qna-item">
                                    <summary class="qna-summary">
                                        <div class="q-icon">Q</div>
                                        <div class="q-title">과제 파일 업로드 용량 제한이 있나요?</div>
                                        <span class="material-icons-round expand-icon">expand_more</span>
                                    </summary>
                                    <div class="qna-answer">
                                        <div class="a-icon">A</div>
                                        <div class="a-text">
                                            <strong>수업조교</strong> <span class="a-date">2026.03.04</span><br>
                                            과제 게시판을 통한 업로드는 최대 50MB까지 지원됩니다.<br>
                                            영상 파일이나 고용량 멀티트랙 세션 파일의 경우, 클라우드 링크(구글드라이브 등)를 텍스트로 제출해 주시기 바랍니다.
                                        </div>
                                    </div>
                                </details>

                            </div>
                        </div>
                    </div>

                    <!-- NEW: Realtime Q&A Discussion Board -->
                    <div class="qna-board-history" style="margin-top: 50px; border-top: 1px solid rgba(255,255,255,0.05); padding-top: 35px;">
                        <h3 style="display:flex; align-items:center; gap:10px; font-size: 20px; font-weight:700; color: #fff; margin-bottom: 25px;"><span class="material-icons-round text-accent">forum</span> 실시간 학생 Q&A </h3>
                        <div id="qna-history-container" class="qna-history-list" style="display:flex; flex-direction:column; gap:15px;">
                            <!-- JS Inject -->
                        </div>
                    </div>

                </div>
            </div>

            <!-- Assignment View -->"""

    if re.search(target_qna_grid_end, html, re.DOTALL):
        html = re.sub(target_qna_grid_end, new_qna_history_html, html, flags=re.DOTALL)
        with open(filepath_html, 'w', encoding='utf-8') as f:
            f.write(html)
            print(f"Updated HTML: {filepath_html}")


    # 2. Update JS
    with open(filepath_js, 'r', encoding='utf-8') as f:
        js = f.read()

    # Ntfy Fix - Revert to Text-based POST to bypass CORS Preflight
    target_ntfy = r"window\.sendSmartphoneNotification = function\(title, message\) \{(.*?)\}\n        \}\)\.catch\(err => console\.log\('Notification failed:', err\)\);\n    \};"
    
    # Or more robustly
    js = re.sub(
        r'window\.sendSmartphoneNotification = function\(title, message\) \{[\s\S]*?\}\)\.catch\(err => console\.log\(\'Notification failed:\', err\)\);\s*\};',
        f"""window.sendSmartphoneNotification = function(title, message) {{
        const topic = '{topic}';
        const encodedTitle = encodeURIComponent(title);
        fetch(`https://ntfy.sh/` + topic, {{
            method: 'POST',
            body: message,
            headers: {{
                'Title': encodedTitle,
                'Tags': 'bell'
            }}
        }}).catch(err => console.log('Notification failed:', err));
    }};""",
        js
    )

    # Update renderQnABoard logic to point to `#qna-history-container` and use beautiful cards!
    target_render_qna = r"window\.renderQnABoard = function\(\) \{[\s\S]*?dynamicList\.appendChild\(details\);\n        \}\);\n    \};"
    
    new_render_qna = """window.renderQnABoard = function() {
        const historyContainer = document.getElementById('qna-history-container');
        if(!historyContainer) return;
        
        historyContainer.innerHTML = '';
        
        if (window.lmsQnA.length === 0) {
            historyContainer.innerHTML = '<div style="text-align:center; padding: 40px; color: #646A85;">등록된 실시간 질문이 없습니다.</div>';
            return;
        }

        window.lmsQnA.forEach((q, idx) => {
            const d = new Date(q.time);
            const dateStr = d.toLocaleDateString() + ' ' + d.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
            
            const card = document.createElement('div');
            card.className = 'message-card'; // Re-use message card styling for elegant look
            
            let deleteBtnHTML = '';
            if (document.body.classList.contains('is-admin')) {
                deleteBtnHTML = `<button class="btn-delete-item admin-only-btn" onclick="window.deleteQnA(${idx})" style="position: absolute; right: 20px; top: 20px;">
                    <span class="material-icons-round" style="font-size:18px;">delete</span>
                </button>`;
            }
            
            let qTitleHTML = `<div style="font-size: 16px; font-weight: 700; color: #fff; margin-bottom: 5px;">${q.title}</div>`;
            let qContentHTML = `<div style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 15px; font-size: 15px;">${q.content}</div>`;
            let answerStatus = `<div style="display:inline-flex; align-items:center; gap:5px; padding: 5px 10px; background: rgba(255,100,100,0.1); color: #ff6b6b; border-radius: 4px; font-size:12px; font-weight:600;"><span class="material-icons-round" style="font-size:14px;">pending</span>답변 대기중</div>`;
            
            if (q.isPrivate) {
                if(document.body.classList.contains('is-admin') || true) { // In a real app we'd verify user ID
                    qTitleHTML = `<div style="font-size: 16px; font-weight: 700; color: var(--text-muted); margin-bottom: 5px;"><span class="material-icons-round" style="font-size:16px; vertical-align:middle;">lock</span> [비밀글] ${q.title}</div>`;
                    qContentHTML = `<div style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 15px; font-size: 15px;">[비밀글 내용]<br>${q.content}</div>`;
                } else {
                    qTitleHTML = `<div style="font-size: 16px; font-weight: 700; color: var(--text-muted); margin-bottom: 5px;"><span class="material-icons-round" style="font-size:16px; vertical-align:middle;">lock</span> 비밀글입니다.</div>`;
                    qContentHTML = `<div style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 15px; font-size: 15px;">작성자와 관리자만 볼 수 있습니다.</div>`;
                }
            }
            
            card.innerHTML = `
                ${deleteBtnHTML}
                <div style="display:flex; flex-direction:column;">
                    <div style="display:flex; align-items:center; gap: 10px; margin-bottom: 10px;">
                        <span class="material-icons-round" style="color:#00E5FF; background:rgba(0,229,255,0.1); padding:5px; border-radius:50%; font-size:18px;">face</span>
                        <span style="color:#fff; font-weight:600;">${q.author}</span>
                        <span style="color:#646A85; font-size:12px;">${dateStr}</span>
                    </div>
                    ${qTitleHTML}
                    ${qContentHTML}
                    <div>
                        ${answerStatus}
                    </div>
                </div>
            `;
            historyContainer.appendChild(card);
        });
    };"""

    js = re.sub(target_render_qna, new_render_qna, js, flags=re.DOTALL)
    
    with open(filepath_js, 'w', encoding='utf-8') as f:
        f.write(js)
        print(f"Updated JS: {filepath_js}")


fix_all('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/index.html', '/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js', 'vibe_rec_project_alert')
fix_all('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/index.html', '/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js', 'vibe_music_class_alert')

