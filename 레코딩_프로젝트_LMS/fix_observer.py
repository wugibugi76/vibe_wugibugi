import os

def replace_hook(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    target = """    // Re-render when auth changes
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
    };"""

    new_code = """    // Re-render when auth changes
    new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
            if (mutation.attributeName === 'class') {
                window.renderMessageBoard();
                window.renderQnABoard();
            }
        });
    }).observe(document.body, { attributes: true });"""

    if target in js:
        js = js.replace(target, new_code)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(js)
            print(f"Patched MutationObserver in {filepath}")

replace_hook('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
replace_hook('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
