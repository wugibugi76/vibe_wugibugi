import os

def clean_touch(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # 1. We remove `touchstart` from `notification-item` so they can scroll the list on mobile without accidental routing.
    # We will rely purely on `click`, which works on iOS because `.notification-item` has `cursor: pointer` in CSS.
    target_item_touch = "item.addEventListener('touchstart', routeHandler, {passive: false});"
    js = js.replace(target_item_touch, "// Removed touchstart to allow native scrolling")
    
    # Also remove preventDefault from routeHandler so it doesn't block standard click semantics if any.
    target_prevent = "e.preventDefault();\n                e.stopPropagation();\n                inAppNotifs[idx]"
    repl_prevent = "e.stopPropagation();\n                inAppNotifs[idx]"
    js = js.replace(target_prevent, repl_prevent)
    
    # 2. Keep `touchstart` on `notifIcon` (the bell icon) because they don't scroll the bell icon, but remove preventDefault so it acts normally
    target_bell_prevent = "const toggleBell = (e) => {\n            e.preventDefault();\n            e.stopPropagation();"
    repl_bell_prevent = "const toggleBell = (e) => {\n            e.stopPropagation();"
    js = js.replace(target_bell_prevent, repl_bell_prevent)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(js)

clean_touch('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
clean_touch('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')

print("Cleaned up touch events to allow mobile scrolling!")
