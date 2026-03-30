import os

def fix_mobile_clicks(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # Replace `navBtn.dispatchEvent` with `navBtn.click()`
    target1 = """const fakeEvent = new MouseEvent('click', { bubbles: true });
                const navBtn = document.querySelector(`[data-target="${n.targetView}"]`);
                if (navBtn) {
                    navBtn.dispatchEvent(fakeEvent);
                } else {"""
    repl1 = """const navBtn = document.querySelector(`[data-target="${n.targetView}"]`);
                if (navBtn) {
                    navBtn.click();
                } else {"""
    js = js.replace(target1, repl1)
    
    # Alternatively if the exact whitespace doesn't match, let's just do a regex
    import re
    js = re.sub(r"const fakeEvent = new MouseEvent\('click', \{ bubbles: true \}\);\s*const navBtn = document\.querySelector\(`\[data-target=\"\$\{n\.targetView\}\"\]`\);\s*if \(navBtn\) \{\s*navBtn\.dispatchEvent\(fakeEvent\);",
                r"const navBtn = document.querySelector(`[data-target=\"${n.targetView}\"]`);\n                if (navBtn) { navBtn.click();", js)

    # 2. Add pointer-events to notification items
    # Also I will bind 'touchstart' besides 'click' in the script!
    
    # Patch the event listener generation for notification items:
    target_item_click = """item.addEventListener('click', () => {"""
    repl_item_click = """const routeHandler = (e) => {
                e.preventDefault();
                inAppNotifs[idx].read = true;
                localStorage.setItem('lmsInAppNotifs', JSON.stringify(inAppNotifs));
                renderNotifications();
                notifDropdown.classList.remove('active');
                
                const navBtn = document.querySelector(`[data-target="${n.targetView}"]`);
                if (navBtn) {
                    navBtn.click();
                } else {
                    console.log('Target view not found: ' + n.targetView);
                }
            };
            item.addEventListener('click', routeHandler);
            item.addEventListener('touchstart', routeHandler);
            // Ignore previous inline body"""
            
    # Wait, instead of complicated regex, I'll just rewrite the whole renderNotifications core if it exists.
    # It's better to just replace the whole function.

    function_def = re.search(r'function renderNotifications\(\) \{.*?\n    \}', js, re.DOTALL)
    if function_def:
        orig_func = function_def.group(0)
        # We know exactly how it looks
        new_func = """function renderNotifications() {
        if (!notifList || !notifBadge) return;
        
        notifList.innerHTML = '';
        let unreadCount = 0;

        if (inAppNotifs.length === 0) {
            notifList.innerHTML = '<div style="padding: 20px; text-align: center; color: #646A85; font-size: 13px;">새로운 알림이 없습니다.</div>';
            notifBadge.style.display = 'none';
            return;
        }

        inAppNotifs.forEach((n, idx) => {
            if (!n.read) unreadCount++;
            
            const item = document.createElement('div');
            item.className = 'notification-item' + (n.read ? '' : ' unread');
            item.innerHTML = `
                <div class="notification-item-title">${n.title}</div>
                <div class="notification-item-text">${n.text}</div>
                <div class="notification-item-time">${new Date(n.time).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</div>
            `;
            
            const routeHandler = (e) => {
                e.preventDefault();
                e.stopPropagation();
                inAppNotifs[idx].read = true;
                localStorage.setItem('lmsInAppNotifs', JSON.stringify(inAppNotifs));
                renderNotifications();
                notifDropdown.classList.remove('active');
                
                setTimeout(() => {
                    const navBtn = document.querySelector(`[data-target="${n.targetView}"]`);
                    if (navBtn) {
                        navBtn.click();
                    } else {
                        console.log('Target view not found: ' + n.targetView);
                    }
                }, 10);
            };
            
            item.addEventListener('click', routeHandler);
            item.addEventListener('touchstart', routeHandler, {passive: false});
            notifList.appendChild(item);
        });

        if (unreadCount > 0) {
            notifBadge.style.display = 'flex';
            notifBadge.textContent = unreadCount;
        } else {
            notifBadge.style.display = 'none';
        }
    }"""
        js = js.replace(orig_func, new_func)

    # 3. Patch the Bell Icon to accept touchstart too
    target_bell = """notifIcon.addEventListener('click', (e) => {
            e.stopPropagation();
            notifDropdown.classList.toggle('active');
        });"""
    repl_bell = """const toggleBell = (e) => {
            e.preventDefault();
            e.stopPropagation();
            notifDropdown.classList.toggle('active');
        };
        notifIcon.addEventListener('click', toggleBell);
        notifIcon.addEventListener('touchstart', toggleBell, {passive: false});"""
    if target_bell in js:
        js = js.replace(target_bell, repl_bell)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(js)

fix_mobile_clicks('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
fix_mobile_clicks('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')

print("Mobile Touch Handlers Patched for Both Platforms!")
