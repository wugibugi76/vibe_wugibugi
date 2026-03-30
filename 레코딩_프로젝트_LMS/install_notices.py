import os
import re

def inject_notice_board(base_dir):
    html_file = os.path.join(base_dir, 'index.html')
    css_file = os.path.join(base_dir, 'index.css')
    js_file = os.path.join(base_dir, 'script.js')

    # ---- 1. INJECT HTML ----
    with open(html_file, 'r', encoding='utf-8') as f:
        html = f.read()

    notice_form_html = """
                    <!-- Admin Notice Form -->
                    <div class="admin-notice-form-container" style="display: none;">
                        <h3 style="color: #00E5FF; margin-bottom: 15px; font-size: 16px;"><span class="material-icons-round" style="vertical-align: middle;">campaign</span> 새 공지사항 작성 (관리자 전용)</h3>
                        <form id="new-notice-form" class="notice-form">
                            <div class="form-row">
                                <input type="text" id="notice-author" placeholder="작성자 (예: 담당교수, 조교)" required style="flex: 1;">
                                <input type="text" id="notice-title" placeholder="공지사항 제목" required style="flex: 3;">
                            </div>
                            <div class="form-row">
                                <textarea id="notice-content" placeholder="공지 내용을 입력하세요..." rows="4" required style="width: 100%;"></textarea>
                            </div>
                            <div style="text-align: right; margin-top: 10px;">
                                <button type="submit" class="post-btn" style="padding: 10px 20px; font-size: 14px;">공지 등록하기</button>
                            </div>
                        </form>
                    </div>
                    
                    <!-- Notice Table -->"""
    
    # Replace the existing <!-- Notice Table --> anchor with the new form
    if "Admin Notice Form" not in html:
        html = html.replace("                    <!-- Notice Table -->", notice_form_html)
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html)
            print(f"Patched HTML: {html_file}")

    # ---- 2. INJECT CSS ----
    with open(css_file, 'r', encoding='utf-8') as f:
        css = f.read()

    new_css = """
/* Admin Notice Form Styles */
.admin-notice-form-container {
    background: rgba(0, 0, 0, 0.4);
    border: 1px dashed rgba(0, 229, 255, 0.5);
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 20px;
}
body.is-admin .admin-notice-form-container {
    display: block !important;
}
.notice-form input, .notice-form textarea {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #fff;
    padding: 12px 15px;
    border-radius: 8px;
    font-family: inherit;
    font-size: 14px;
    transition: all 0.3s;
}
.notice-form input:focus, .notice-form textarea:focus {
    outline: none;
    border-color: #00E5FF;
    background: rgba(0, 229, 255, 0.05);
}
"""
    if "Admin Notice Form Styles" not in css:
        with open(css_file, 'a', encoding='utf-8') as f:
            f.write(new_css)
            print(f"Patched CSS: {css_file}")

    # ---- 3. INJECT JS ----
    with open(js_file, 'r', encoding='utf-8') as f:
        js = f.read()

    new_js = """
    // ==== RECOVERED NOTICE FORM LOGIC ====
    const noticeForm = document.getElementById('new-notice-form');
    if (noticeForm) {
        noticeForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const author = document.getElementById('notice-author').value.trim();
            const title = document.getElementById('notice-title').value.trim();
            const content = document.getElementById('notice-content').value.trim();
            
            if (author && title && content) {
                // Save to history
                window.lmsNotices = window.lmsNotices || [];
                window.lmsNotices.unshift({
                    author: author,
                    title: title,
                    content: content,
                    views: 0,
                    time: Date.now()
                });
                localStorage.setItem('lmsNotices', JSON.stringify(window.lmsNotices));
                if (window.renderNoticeBoard) window.renderNoticeBoard();

                if(window.sendSmartphoneNotification) {
                    window.sendSmartphoneNotification('새로운 공지사항 📢', `[${author}] ${title}`);
                }
                
                alert('공지사항이 성공적으로 등록되었습니다!');
                noticeForm.reset();
            }
        });
    }

    window.renderNoticeBoard = function() {
        const tbody = document.querySelector('.notice-table tbody');
        if(!tbody) return;
        
        // Remove dynamically added items by matching a specific class
        const dynamics = tbody.querySelectorAll('.dynamic-notice-row');
        dynamics.forEach(r => r.remove());
        
        if (window.lmsNotices && window.lmsNotices.length > 0) {
            // We append at the top after the highlight row, or just top if doing it simple
            // Actually let's just prepend to tbody so it appears at top
            window.lmsNotices.forEach((n, idx) => {
                const d = new Date(n.time);
                const dateStr = d.toLocaleDateString();
                
                const tr = document.createElement('tr');
                tr.className = 'dynamic-notice-row';
                
                let deleteBtnHTML = '';
                if (document.body.classList.contains('is-admin')) {
                    deleteBtnHTML = `<button class="btn-delete-item admin-only-btn" onclick="window.deleteNotice(${idx})" style="background: transparent; border: none; color: #ff6b6b; cursor: pointer; padding: 0 5px;">
                        <span class="material-icons-round" style="font-size:16px;">delete</span>
                    </button>`;
                }
                
                tr.innerHTML = `
                    <td class="col-num"><span style="color: #00E5FF; font-weight: bold;">New</span></td>
                    <td class="col-title" style="cursor: pointer;" onclick="alert('공지 내용:\\n${n.content.replace(/'/g, "\\'")}')">[공지] ${n.title} ${deleteBtnHTML}</td>
                    <td class="col-author">${n.author}</td>
                    <td class="col-date">${dateStr}</td>
                    <td class="col-views">${n.views}</td>
                `;
                tbody.insertBefore(tr, tbody.firstChild);
            });
        }
    };
    
    window.deleteNotice = function(idx) {
        if(confirm('이 공지사항을 삭제하시겠습니까?')) {
            window.lmsNotices.splice(idx, 1);
            localStorage.setItem('lmsNotices', JSON.stringify(window.lmsNotices));
            window.renderNoticeBoard();
        }
    };

    // Load notices on startup
    window.lmsNotices = JSON.parse(localStorage.getItem('lmsNotices')) || [];
    // ================================
"""

    if "RECOVERED NOTICE FORM LOGIC" not in js:
        target_hook = "    // ==== RECOVERED QNA FORM LOGIC ===="
        if target_hook in js:
            js = js.replace(target_hook, f"{new_js}\n{target_hook}")
        
        # Add render hook to mutation observer
        observer_target = "window.renderQnABoard();"
        observer_replacement = "window.renderQnABoard();\n                if(window.renderNoticeBoard) window.renderNoticeBoard();"
        if observer_replacement not in js:
            js = js.replace(observer_target, observer_replacement)
            
        with open(js_file, 'w', encoding='utf-8') as f:
            f.write(js)
            print(f"Patched JS: {js_file}")


inject_notice_board('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS')
inject_notice_board('/Users/changwookgil/Desktop/바이브코딩/데쉬보드')
