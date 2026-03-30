import os
import re

def inject_notification_system(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # 1. Add notification state and dropdown toggle logic to DOMContentLoaded start
    core_logic = """
    // --- [내부 알림 센터 로직] ---
    const notifContainer = document.getElementById('header-notification');
    const notifIcon = document.getElementById('notification-icon');
    const notifDropdown = document.getElementById('notification-dropdown');
    const notifBadge = document.getElementById('notification-badge');
    const notifList = document.getElementById('notification-list');
    const btnClearNotif = document.getElementById('btn-clear-notifications');

    let inAppNotifs = JSON.parse(localStorage.getItem('lmsInAppNotifs')) || [];

    function renderNotifications() {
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
            
            item.addEventListener('click', () => {
                inAppNotifs[idx].read = true;
                localStorage.setItem('lmsInAppNotifs', JSON.stringify(inAppNotifs));
                renderNotifications();
                notifDropdown.classList.remove('active');
                if (window.viewSelector && window.viewSelector.switchView) {
                    window.viewSelector.switchView(n.targetView);
                }
            });
            notifList.appendChild(item);
        });

        if (unreadCount > 0) {
            notifBadge.style.display = 'flex';
            notifBadge.textContent = unreadCount;
        } else {
            notifBadge.style.display = 'none';
        }
    }

    if (notifIcon && notifDropdown) {
        notifIcon.addEventListener('click', (e) => {
            e.stopPropagation();
            notifDropdown.classList.toggle('active');
        });

        document.addEventListener('click', (e) => {
            if (!notifContainer.contains(e.target)) {
                notifDropdown.classList.remove('active');
            }
        });
        
        btnClearNotif.addEventListener('click', (e) => {
            e.stopPropagation();
            inAppNotifs = [];
            localStorage.setItem('lmsInAppNotifs', JSON.stringify(inAppNotifs));
            renderNotifications();
        });
    }

    window.addInAppNotification = function(title, text, targetView) {
        inAppNotifs.unshift({
            title: title,
            text: text,
            targetView: targetView,
            time: Date.now(),
            read: false
        });
        if (inAppNotifs.length > 20) inAppNotifs.pop(); // Keep max 20
        localStorage.setItem('lmsInAppNotifs', JSON.stringify(inAppNotifs));
        renderNotifications();
    };

    renderNotifications();
    // ---------------------------------
"""
    # Insert right after DOMContentLoaded
    if "window.sendSmartphoneNotification" in js and "내부 알림 센터 로직" not in js:
        js = js.replace("window.sendSmartphoneNotification = function(title, message) {", core_logic + "\n    window.sendSmartphoneNotification = function(title, message) {")

    # 2. Hook into Message Submission
    msg_hook = r"window.sendSmartphoneNotification\('새로운 다정한 메시지 ✉️', `${author}님: ${content}`\);"
    if "addInAppNotification('새로운 메시지'" not in js:
        js = re.sub(msg_hook, r"window.addInAppNotification('새로운 메시지 ✉️', `${author}님이 메시지를 남겼습니다.`, 'view-messages');\n                \g<0>", js)

    # 3. Hook into Q&A Submission
    qna_hook = r"window.sendSmartphoneNotification\('새로운 Q&A 질문 등록 ❓', `\[${sanitizedTitle}\] - ${sanitizedContent}`\);"
    if "addInAppNotification('새로운 Q&A'" not in js:
        js = re.sub(qna_hook, r"window.addInAppNotification('새로운 Q&A 질문 ❓', `[${sanitizedTitle}] 질문이 등록되었습니다.`, 'view-qna');\n                \g<0>", js)

    # 4. Hook into Assignment Submission
    assn_hook = r"window.sendSmartphoneNotification\('새로운 과제 업로드 📤', `${name}님의 ${week}주차 과제 \(${fileInput\.files\[0\]\.name}\) 가 제출되었습니다.`\);"
    if "addInAppNotification('과제 제출'" not in js:
        js = re.sub(assn_hook, r"window.addInAppNotification('과제 제출 📤', `${name}님이 ${week}주차 과제를 제출했습니다.`, 'view-assignment');\n            \g<0>", js)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(js)

print("Patching Recording LMS...")
inject_notification_system('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')

print("Patching Dashboard LMS...")
inject_notification_system('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')

print("Done integrating In-App Notifications!")
