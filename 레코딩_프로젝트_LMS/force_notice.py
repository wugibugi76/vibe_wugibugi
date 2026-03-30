import os

def force_show_notice_form(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    target = "document.body.classList.add('is-admin');"
    
    new_code = """document.body.classList.add('is-admin');
                    // Forcefully display forms ignoring CSS cache
                    const adminNoticeForm = document.querySelector('.admin-notice-form-container');
                    if(adminNoticeForm) adminNoticeForm.style.display = 'block';
                    const adminMsgList = document.querySelector('#message-list-container');
                    if(adminMsgList) adminMsgList.style.display = 'block';"""

    if target in js:
        if "// Forcefully display forms" not in js:
            js = js.replace(target, new_code)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(js)
                print(f"Added JS cache-bypass unhide to {filepath}")
    else:
        print(f"Could not find target in {filepath}")

force_show_notice_form('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
force_show_notice_form('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
