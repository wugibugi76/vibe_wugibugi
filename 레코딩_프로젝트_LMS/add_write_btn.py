import os
import re

def create_write_button(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Insert the [작성하기] button right after notice-table-container
    button_html = """                    <!-- Notice Form Toggle Button (Admin Only) -->
                    <div style="text-align: right; margin-top: 15px;" class="admin-write-btn-wrapper">
                        <button id="btn-show-notice-form" class="post-btn" style="display: none; background: #00E5FF; color: #000; font-weight: bold; border-radius: 8px; padding: 10px 20px; font-size: 14px;">
                            <span class="material-icons-round" style="vertical-align: bottom; font-size: 18px;">edit</span> 작성하기
                        </button>
                    </div>"""
    
    # After the notice-table-container closing div
    if "admin-write-btn-wrapper" not in html:
        # Find exactly where to put it
        # notice-table-container ends after </tbody></table></div>
        target_pattern = r"(<div class=\"notice-table-container\">[\s\S]*?</table>\n                    </div>)"
        new_html = re.sub(target_pattern, r"\1\n" + button_html, html)
        if new_html != html:
            html = new_html
            print(f"Added Write Button to {filepath}")

    # 2. Modify script.js to control this button
    js_path = filepath.replace('index.html', 'script.js')
    with open(js_path, 'r', encoding='utf-8') as f:
        js = f.read()

    # Force the write button to show instead of the form directly
    target_force = """const adminNoticeForm = document.querySelector('.admin-notice-form-container');
                    if(adminNoticeForm) adminNoticeForm.style.display = 'block';"""
    replacement_force = """const adminWriteBtn = document.getElementById('btn-show-notice-form');
                    if(adminWriteBtn) adminWriteBtn.style.display = 'inline-block';
                    
                    const adminNoticeForm = document.querySelector('.admin-notice-form-container');
                    if(adminNoticeForm) adminNoticeForm.style.display = 'none';""" # start hidden
    
    if target_force in js:
        js = js.replace(target_force, replacement_force)
        
    # Bind the button
    btn_logic = """
    // ==== NOTICE WRITE BUTTON LOGIC ====
    const btnShowNoticeForm = document.getElementById('btn-show-notice-form');
    if (btnShowNoticeForm) {
        btnShowNoticeForm.addEventListener('click', () => {
            const formContainer = document.querySelector('.admin-notice-form-container');
            if (formContainer) {
                formContainer.style.display = formContainer.style.display === 'none' ? 'block' : 'none';
            }
        });
    }
    """
    
    if "NOTICE WRITE BUTTON LOGIC" not in js:
        target_hook = "    // ==== RECOVERED NOTICE FORM LOGIC ===="
        if target_hook in js:
            js = js.replace(target_hook, btn_logic + "\n" + target_hook)

    # Make form reset correctly hide the form again
    reset_target = "noticeForm.reset();"
    reset_repl = "noticeForm.reset();\n                document.querySelector('.admin-notice-form-container').style.display = 'none';"
    if reset_repl not in js:
        js = js.replace(reset_target, reset_repl)

    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)
        print(f"Patched JS and HTML for {filepath}")

create_write_button('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/index.html')
create_write_button('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/index.html')
