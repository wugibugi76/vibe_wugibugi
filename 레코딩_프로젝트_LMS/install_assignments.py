import os
import re

def add_admin_assignments(base_dir):
    html_file = os.path.join(base_dir, 'index.html')
    css_file = os.path.join(base_dir, 'index.css')
    js_file = os.path.join(base_dir, 'script.js')

    # ---- 1. INJECT HTML ----
    with open(html_file, 'r', encoding='utf-8') as f:
        html = f.read()

    # Admin Form & Button to place UNDER the assignment-header-bar
    assignment_form_html = """
                    <!-- Admin Assignment Create Button and Form -->
                    <div style="text-align: right; margin-bottom: 20px;" class="admin-assignment-btn-wrapper">
                        <button id="btn-show-assignment-form" class="post-btn admin-only-btn" style="background: #FF6B6B; color: #fff; font-weight: bold; border-radius: 8px; padding: 10px 20px; font-size: 14px; display: none;">
                            <span class="material-icons-round" style="vertical-align: bottom; font-size: 18px;">assignment_add</span> 과제 출제하기
                        </button>
                    </div>

                    <div class="admin-assignment-form-container" style="display: none; background: rgba(0, 0, 0, 0.4); border: 1px dashed rgba(255, 107, 107, 0.5); border-radius: 12px; padding: 20px; margin-bottom: 25px;">
                        <h3 style="color: #FF6B6B; margin-bottom: 15px; font-size: 16px;"><span class="material-icons-round" style="vertical-align: middle;">assignment</span> 주차별 신규 과제 등록 (관리자 전용)</h3>
                        <form id="new-assignment-create-form" class="notice-form">
                            <div class="form-row">
                                <select id="assign-create-week" required style="flex: 1; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); color: #fff; padding: 12px; border-radius: 8px;">
                                    <option value="" disabled selected>주차 선택</option>
                                    <option value="1">1주차</option>
                                    <option value="2">2주차</option>
                                    <option value="3">3주차</option>
                                    <option value="4">4주차</option>
                                    <option value="5">5주차</option>
                                    <option value="6">6주차</option>
                                    <option value="7">7주차</option>
                                    <option value="8">8주차 (중간평가)</option>
                                </select>
                                <input type="text" id="assign-create-title" placeholder="출제할 과제 제목" required style="flex: 3; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); color: #fff; padding: 12px; border-radius: 8px;">
                                <input type="date" id="assign-create-deadline" required style="flex: 2; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); color: #fff; padding: 12px; border-radius: 8px;">
                            </div>
                            <div class="form-row" style="margin-top: 10px;">
                                <textarea id="assign-create-content" placeholder="과제 상세 가이드라인 및 설명..." rows="4" required style="width: 100%; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); color: #fff; padding: 12px; border-radius: 8px;"></textarea>
                            </div>
                            <div style="text-align: right; margin-top: 10px;">
                                <button type="submit" class="post-btn" style="background: #FF6B6B; padding: 10px 20px; font-size: 14px;">출제 확정 및 학생 알람 보내기</button>
                            </div>
                        </form>
                    </div>
                    """
    
    # Render Container for Issued Assignments (left column)
    active_assignments_html = """
                            <div class="assignment-history" id="active-assignments-container" style="margin-bottom: 25px;">
                                <h4 style="color: #FF6B6B; display:flex; align-items:center; gap:5px;"><span class="material-icons-round">campaign</span> 현재 출제된 제출 과제</h4>
                                <div id="active-assign-list">
                                    <!-- Dynamic items -->
                                    <div style="color:#646A85; padding: 10px; font-size:13px; text-align:center;">현재 등록된 신규 과제가 없습니다.</div>
                                </div>
                            </div>
                            """

    if "admin-assignment-btn-wrapper" not in html:
        # Inject below <div class="assignment-header-bar">...</div>
        target_pattern = r"(<div class=\"assignment-header-bar\">[\s\S]*?</div>)"
        new_html = re.sub(target_pattern, r"\1\n" + assignment_form_html, html)
        
        # Inject above <div class="assignment-history">최근 내 제출 내역
        history_target = r'(<div class="assignment-history">\s*<h4>최근 내 제출 내역</h4>)'
        new_html2 = re.sub(history_target, active_assignments_html + r"\n                            \1", new_html)
        
        if new_html2 != html:
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(new_html2)
                print(f"Patched HTML: {html_file}")

    # ---- 2. INJECT CSS ----
    with open(css_file, 'r', encoding='utf-8') as f:
        css = f.read()

    new_css = """
/* Admin Assignment Security */
body:not(.is-admin) #btn-show-assignment-form {
    display: none !important;
}
.active-assign-card {
    background: rgba(255, 107, 107, 0.05);
    border: 1px solid rgba(255, 107, 107, 0.2);
    border-radius: 8px;
    padding: 12px 15px;
    margin-bottom: 10px;
}
.active-assign-card:hover {
    border-color: rgba(255, 107, 107, 0.5);
    background: rgba(255, 107, 107, 0.1);
}
"""
    if "Admin Assignment Security" not in css:
        with open(css_file, 'a', encoding='utf-8') as f:
            f.write(new_css)
            print(f"Patched CSS: {css_file}")

    # ---- 3. INJECT JS ----
    with open(js_file, 'r', encoding='utf-8') as f:
        js = f.read()

    new_js = """
    // ==== RECOVERED ADMIN ASSIGNMENT LOGIC ====
    const btnShowAssignForm = document.getElementById('btn-show-assignment-form');
    if (btnShowAssignForm) {
        btnShowAssignForm.addEventListener('click', () => {
            const formContainer = document.querySelector('.admin-assignment-form-container');
            if (formContainer) {
                formContainer.style.display = formContainer.style.display === 'none' ? 'block' : 'none';
            }
        });
    }

    const createAssignForm = document.getElementById('new-assignment-create-form');
    if (createAssignForm) {
        createAssignForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const week = document.getElementById('assign-create-week').value;
            const title = document.getElementById('assign-create-title').value.trim();
            const deadline = document.getElementById('assign-create-deadline').value;
            const content = document.getElementById('assign-create-content').value.trim();
            
            if (week && title && deadline && content) {
                window.lmsActiveAssignments = window.lmsActiveAssignments || [];
                window.lmsActiveAssignments.unshift({
                    week, title, deadline, content, time: Date.now()
                });
                localStorage.setItem('lmsActiveAssignments', JSON.stringify(window.lmsActiveAssignments));
                
                if (window.renderActiveAssignments) window.renderActiveAssignments();

                if(window.sendSmartphoneNotification) {
                    window.sendSmartphoneNotification('새로운 실습 과제 출제 🔔', `[${week}주차] ${title} (마감: ${deadline})`);
                }
                
                alert('과제가 성공적으로 학생들에게 배포되었습니다!');
                createAssignForm.reset();
                document.querySelector('.admin-assignment-form-container').style.display = 'none';
            }
        });
    }

    window.renderActiveAssignments = function() {
        const listDiv = document.getElementById('active-assign-list');
        if(!listDiv) return;
        
        listDiv.innerHTML = '';
        if (window.lmsActiveAssignments && window.lmsActiveAssignments.length > 0) {
            window.lmsActiveAssignments.forEach((item, idx) => {
                const el = document.createElement('div');
                el.className = 'active-assign-card';
                
                let adminDeleteHTML = '';
                if(document.body.classList.contains('is-admin')) {
                    adminDeleteHTML = `<button onclick="window.deleteActiveAssignment(${idx}); event.stopPropagation();" style="float:right; background:transparent; border:none; color:#FF6B6B; cursor:pointer;" title="과제 취소(삭제)"><span class="material-icons-round" style="font-size:16px;">delete</span></button>`;
                }
                
                el.innerHTML = `
                    <div style="display:flex; justify-content:space-between; margin-bottom: 5px;">
                        <strong style="color:#FF6B6B; font-size:14px;">[${item.week}주차] ${item.title}</strong>
                        ${adminDeleteHTML}
                    </div>
                    <div style="color:var(--text-secondary); font-size:13px; margin-bottom: 8px;">마감기한: ${item.deadline}</div>
                    <div style="background:rgba(0,0,0,0.3); padding:8px; border-radius:6px; font-size:13px; color:#A39B97; max-height: 60px; overflow-y: auto;">
                        ${item.content}
                    </div>
                `;
                listDiv.appendChild(el);
            });
        } else {
            listDiv.innerHTML = '<div style="color:#646A85; padding: 10px; font-size:13px; text-align:center;">현재 등록된 신규 과제가 없습니다.</div>';
        }
    };

    window.deleteActiveAssignment = function(idx) {
        if(confirm('정말 이 출제 과제를 삭제하시겠습니까? 학생들에게 혼란을 줄 수 있습니다.')) {
            window.lmsActiveAssignments.splice(idx, 1);
            localStorage.setItem('lmsActiveAssignments', JSON.stringify(window.lmsActiveAssignments));
            window.renderActiveAssignments();
        }
    };

    window.lmsActiveAssignments = JSON.parse(localStorage.getItem('lmsActiveAssignments')) || [];
    // ==========================================
"""

    if "RECOVERED ADMIN ASSIGNMENT LOGIC" not in js:
        # hook right after NOTICE WRITE BUTTON LOGIC or QnA LOGIC
        target_hook = "    // ==== NOTICE WRITE BUTTON LOGIC ===="
        if target_hook not in js:
            target_hook = "    // ==== RECOVERED QNA FORM LOGIC ===="
        
        if target_hook in js:
            js = js.replace(target_hook, new_js + "\n" + target_hook)
            
            # Show the button properly upon login
            force_target = "const adminNoticeForm = document.querySelector('.admin-notice-form-container');"
            force_repl = "const btnAssign = document.getElementById('btn-show-assignment-form');\n                    if(btnAssign) btnAssign.style.display = 'inline-block';\n                    " + force_target
            if force_repl not in js:
                js = js.replace(force_target, force_repl)
                
            # Add to render loop
            render_target = "if(window.renderNoticeBoard) window.renderNoticeBoard();"
            render_repl = render_target + "\n                if(window.renderActiveAssignments) window.renderActiveAssignments();"
            js = js.replace(render_target, render_repl)
            
            with open(js_file, 'w', encoding='utf-8') as f:
                f.write(js)
                print(f"Patched JS: {js_file}")


add_admin_assignments('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS')
add_admin_assignments('/Users/changwookgil/Desktop/바이브코딩/데쉬보드')
