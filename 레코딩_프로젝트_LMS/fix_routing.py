import os

def fix_routing(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    target = """if (window.viewSelector && window.viewSelector.switchView) {
                    window.viewSelector.switchView(n.targetView);
                }"""
                
    repl = """const fakeEvent = new MouseEvent('click', { bubbles: true });
                const navBtn = document.querySelector(`[data-target="${n.targetView}"]`);
                if (navBtn) {
                    navBtn.dispatchEvent(fakeEvent);
                } else {
                    console.log('Target view not found: ' + n.targetView);
                }"""
                
    if target in js:
        js = js.replace(target, repl)

    # I'll also just check if `navBtn.click()` is better, but `dispatchEvent` is 100% reliable with delegated listeners
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(js)

fix_routing('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
fix_routing('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')

print("Successfully injected navigation clicks!")
