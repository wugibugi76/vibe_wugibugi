import os
import re

def update_home_and_calendar(base_dir):
    html_file = os.path.join(base_dir, 'index.html')
    js_file = os.path.join(base_dir, 'script.js')

    if not os.path.exists(html_file) or not os.path.exists(js_file):
        return

    # ---- 1. INJECT HTML ----
    with open(html_file, 'r', encoding='utf-8') as f:
        html = f.read()

    # Add Flatpickr CDN to <head>
    head_injection = """
    <!-- Flatpickr Datepicker -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/flatpickr/dist/flatpickr.min.css">
    <link rel="stylesheet" type="text/css" href="https://npmcdn.com/flatpickr/dist/themes/dark.css">
    <script src="https://cdn.jsdelivr.net/npm/flatpickr"></script>
"""
    if "flatpickr.min.css" not in html:
        target_head = "</title>"
        if target_head in html:
            html = html.replace(target_head, target_head + "\n" + head_injection)

    # Add ID and inject fallback comments
    class_target = '<div class="assignments-list">'
    class_repl = '<div class="assignments-list" id="home-assignments-list">'
    if class_target in html and 'id="home-assignments-list"' not in html:
        html = html.replace(class_target, class_repl, 1) # Only the first one which is likely the home section

    # Also make sure the calendar input is actually recognizable
    date_target = 'id="assign-create-deadline" required style="'
    if date_target in html and 'cursor: pointer' not in html:
        html = html.replace(date_target, 'id="assign-create-deadline" required style="cursor: pointer; ')

    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(html)
        print(f"Patched HTML: {html_file}")


    # ---- 2. INJECT JS ----
    with open(js_file, 'r', encoding='utf-8') as f:
        js = f.read()

    new_js = """
    // ==== HOME ASSIGNMENTS AND CALENDAR LOGIC ====
    if(typeof flatpickr !== 'undefined' && document.getElementById('assign-create-deadline')) {
        flatpickr("#assign-create-deadline", {
            dateFormat: "Y-m-d",
            minDate: "today",
            theme: "dark"
        });
    }

    window.renderHomeAssignments = function() {
        const homeList = document.getElementById('home-assignments-list');
        if(!homeList) return;
        
        // Always empty out static data to sync exclusively with dynamic pool
        homeList.innerHTML = '';
        if (window.lmsActiveAssignments && window.lmsActiveAssignments.length > 0) {
            const recent = window.lmsActiveAssignments.slice(0, 3);
            recent.forEach(item => {
                const el = document.createElement('div');
                el.className = 'assignment-item';
                el.onclick = () => {
                    const viewAssignBtn = document.querySelector('[data-target="view-assignment"]');
                    if(viewAssignBtn) viewAssignBtn.click();
                };
                
                const deadlineDate = new Date(item.deadline);
                const today = new Date();
                today.setHours(0,0,0,0);
                deadlineDate.setHours(0,0,0,0);
                
                const diffTime = deadlineDate - today;
                const diffDays = Math.round(diffTime / (1000 * 60 * 60 * 24));
                
                let statusTag = '';
                if(diffDays < 0) {
                    statusTag = '<div class="assign-status tag-green">마감됨</div>';
                } else if(diffDays === 0) {
                    statusTag = '<div class="assign-status tag-red" style="background: rgba(255, 107, 107, 0.2); color: #FF6B6B;">D-Day</div>';
                } else {
                    statusTag = `<div class="assign-status tag-red">D-${diffDays} Days</div>`;
                }

                el.innerHTML = `
                    <div class="assign-icon-box" style="background: rgba(255, 107, 107, 0.15); border: 1px solid rgba(255, 107, 107, 0.3);"><span class="material-icons-round" style="color: #FF6B6B;">library_music</span></div>
                    <div class="assign-info">
                        <h4 style="color: #fff; margin-bottom: 3px;">[${item.week}주차] ${item.title}</h4>
                        <p style="color: #A39B97; font-size: 12px; margin:0;">기한: ${item.deadline}</p>
                    </div>
                    ${statusTag}
                    <span class="material-icons-round more-btn">chevron_right</span>
                `;
                homeList.appendChild(el);
            });
        } else {
            homeList.innerHTML = '<div style="padding: 25px; text-align: center; color: #646A85; font-size: 13px; width: 100%;">현재 진행 중인 공지 과제가 없습니다.</div>';
        }
    };
    """

    if "HOME ASSIGNMENTS AND CALENDAR LOGIC" not in js:
        target_hook = "    // ==== RECOVERED ADMIN ASSIGNMENT LOGIC ===="
        if target_hook in js:
            js = js.replace(target_hook, new_js + "\n" + target_hook)
            
            # Hook the home rendering into the global re-render loop
            render_target = "if (window.renderActiveAssignments) window.renderActiveAssignments();"
            render_repl = render_target + "\\n                if (window.renderHomeAssignments) window.renderHomeAssignments();"
            
            # Fix string replace
            js = js.replace("if(window.renderActiveAssignments) window.renderActiveAssignments();", 
                            "if(window.renderActiveAssignments) window.renderActiveAssignments();\n                if(window.renderHomeAssignments) window.renderHomeAssignments();")
            
            with open(js_file, 'w', encoding='utf-8') as f:
                f.write(js)
                print(f"Patched JS: {js_file}")

update_home_and_calendar('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS')
update_home_and_calendar('/Users/changwookgil/Desktop/바이브코딩/데쉬보드')
