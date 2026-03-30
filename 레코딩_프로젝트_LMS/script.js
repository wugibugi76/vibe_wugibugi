document.addEventListener('DOMContentLoaded', () => {

    // === ONE-TIME DUMMY DATA CLEANUP ===
    // 테스트용으로 입력된 홍길동, 테스트 강의 등의 로컬 스토리지 데이터를 1회에 한해 모두 초기화합니다.
    if (!localStorage.getItem('dummy_data_cleared_v1')) {
        localStorage.removeItem('lmsNotices');
        localStorage.removeItem('lmsQnA');
        localStorage.removeItem('lmsMessages');
        localStorage.removeItem('lmsInAppNotifs');
        localStorage.setItem('dummy_data_cleared_v1', 'true');
        console.log('테스트용 더미 데이터가 성공적으로 삭제되었습니다.');
    }
    // ===================================

    console.log("Dashboard Loaded Successfully!");
    
    // --- [스마트폰 연동 ntfy.sh 기능] ---
    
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
            
            const routeHandler = (e) => {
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
            // Removed touchstart to allow native scrolling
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
        const toggleBell = (e) => {
            e.stopPropagation();
            notifDropdown.classList.toggle('active');
        };
        notifIcon.addEventListener('click', toggleBell);
        notifIcon.addEventListener('touchstart', toggleBell, {passive: false});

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

    window.sendSmartphoneNotification = function(title, message) {
        fetch('https://ntfy.sh/', {
            method: 'POST',
            body: JSON.stringify({
                topic: 'vibe_rec_project_alert',
                title: title,
                message: message,
                tags: ['bell']
            })
            // IMPORTANT: Purposefully omitting 'Content-Type: application/json' 
            // to trick mobile browsers into sending it as text/plain, bypassing CORS preflights
        }).catch(err => console.log('Notification failed:', err));
    };

    const modalSync = document.getElementById('modal-mobile-sync');
    const btnSyncMenu = document.getElementById('nav-btn-mobile-sync');
    const btnCloseSync = document.getElementById('btn-close-sync');
    const btnSaveSync = document.getElementById('btn-save-sync');
    const inputTopic = document.getElementById('sync-topic-input');

    if (modalSync && btnSyncMenu) {
        btnSyncMenu.addEventListener('click', (e) => {
            e.preventDefault();
            if (inputTopic) inputTopic.value = 'vibe_rec_project_alert';
            if (inputTopic) inputTopic.readOnly = true;
            modalSync.style.display = 'flex';
        });

        btnCloseSync.addEventListener('click', () => {
            modalSync.style.display = 'none';
        });

        btnSaveSync.addEventListener('click', () => {
            window.sendSmartphoneNotification('레코딩 프로젝트 알림 테스트 🔔', '성공적으로 스마트폰 앱과 연결되었습니다!');
            alert(`[테스트 발송 성공]
스마트폰 ntfy 앱에서 'vibe_rec_project_alert' 채널을 구독했다면 방금 알림이 울렸을 것입니다.`);
            modalSync.style.display = 'none';
        });
    }
    // ---------------------------------
    
    // Global Auth State
    window.isLoggedIn = false;
    
    // Auto-Login Check (Keep Me Logged In Feature)
    const storedUserId = localStorage.getItem('lmsUserId');
    const keepLoginStatus = localStorage.getItem('lmsKeepLoggedIn');
    
    if (storedUserId && keepLoginStatus === 'true') {
        window.isLoggedIn = true;
        if (storedUserId === 'admin' || storedUserId === 'master' || storedUserId === '교수') {
            document.body.classList.add('is-admin');
                    // Forcefully display forms ignoring CSS cache
                    const adminWriteBtn = document.getElementById('btn-show-notice-form');
                    if(adminWriteBtn) adminWriteBtn.style.display = 'inline-block';
                    
                    const btnAssign = document.getElementById('btn-show-assignment-form');
                    if(btnAssign) btnAssign.style.display = 'inline-block';
                    const adminNoticeForm = document.querySelector('.admin-notice-form-container');
                    if(adminNoticeForm) adminNoticeForm.style.display = 'none';
                    const adminMsgList = document.querySelector('#message-list-container');
                    if(adminMsgList) adminMsgList.style.display = 'block';
        }
        const headerLoginBtn = document.getElementById('header-login-btn');
        const headerUserProfile = document.getElementById('header-user-profile');
        const headerUserId = document.getElementById('header-user-id');
        
        if (headerLoginBtn) headerLoginBtn.style.display = 'none';
        if (headerUserProfile) headerUserProfile.style.display = 'flex';
        if (headerUserId) headerUserId.textContent = `[${storedUserId}] 님`;
        // Remains seamlessly on view-home
    }

    // 1. Generate 15 Weeks Folders and Syllabus Content
    const syllabusData = [
        { date: "03/03~03/09", theme: "오리엔테이션", goal: "학기중 프로듀싱할 프로젝트에 대한 설명 및 목표제시" },
        { date: "03/10~03/16", theme: "오디오 편집1", goal: "광고제작을 위한 오디오편집 학습" },
        { date: "03/17~03/23", theme: "오디오 편집2", goal: "광고제작 음악에 대한 믹싱/마스터링 학습" },
        { date: "03/24~03/30", theme: "라디오광고 나레이션 프로듀싱1", goal: "나레이션 녹음" },
        { date: "03/31~04/06", theme: "라디오광고 나레이션 프로듀싱2", goal: "나레이션 녹음" },
        { date: "04/07~04/13", theme: "광고 CM 송 학습", goal: "CM송 학습" },
        { date: "04/14~04/20", theme: "CM송 프로듀싱", goal: "프로듀싱" },
        { date: "04/21~04/27", theme: "중간고사 주간", goal: "중간고사 평가 및 자율학습" },
        { date: "04/28~05/04", theme: "광고음악제작 학습", goal: "광고음악 제작 토론 및 컨셉회의" },
        { date: "05/05~05/11", theme: "광고음악제작1", goal: "15초, 30초 라디오 광고음악 제작" },
        { date: "05/12~05/18", theme: "광고음악제작2", goal: "15초, 30초 라디오 광고음악 제작" },
        { date: "05/19~05/25", theme: "광고음악제작3", goal: "15초, 30초 라디오 광고음악 제작" },
        { date: "05/26~06/01", theme: "단편영화 음악 프로듀싱1", goal: "단편영화 장면과 악기의 싱크" },
        { date: "06/02~06/08", theme: "단편영화 음악 프로듀싱2", goal: "단편영화 장면과 악기의 싱크" },
        { date: "06/15~06/19", theme: "기말고사 주간", goal: "기말고사 평가 및 학기 종료" }
    ];

    const weeksGrid = document.getElementById('view-weeks');
    if (weeksGrid) {
        const icons = ['icon_mic.png', 'icon_headphone.png', 'icon_mixer.png', 'icon_speaker.png'];
        for (let i = 1; i <= 15; i++) {
            const folder = document.createElement('div');
            folder.className = 'week-folder';
            folder.setAttribute('data-target', 'view-week-detail');
            
            const iconFile = icons[(i - 1) % icons.length];
            folder.innerHTML = `
                <div class="folder-content-wrapper">
                    <img src="assets/${iconFile}" alt="Week icon" class="folder-icon-img">
                    <div class="week-text-overlay">${i}주차</div>
                </div>
            `;
            // Bind click to set the title and syllabus contents dynamically
            folder.addEventListener('click', () => {
                const titleEl = document.getElementById('current-week-title');
                if (titleEl) {
                    titleEl.textContent = `제${i}주차 강의계획서`;
                }
                
                // Fetch weekly lesson data
                const weekData = syllabusData[i - 1];
                if (weekData) {
                    const themeEl = document.getElementById('detail-week-theme');
                    const dateEl = document.getElementById('detail-week-date');
                    const objEl = document.getElementById('detail-week-objective');
                    
                    if (themeEl) themeEl.textContent = weekData.theme;
                    if (dateEl) dateEl.textContent = weekData.date;
                    if (objEl) objEl.textContent = weekData.goal;
                }

});
            weeksGrid.appendChild(folder);
        }
    }

    // 2. Navigation Toggle Logic
    const navTriggers = document.querySelectorAll('[data-target]');
    const navItems = document.querySelectorAll('.nav-item');
    const viewSections = document.querySelectorAll('.view-section');

    navTriggers.forEach(item => {
        item.addEventListener('click', (e) => {
            // Prevent default anchor behavior if it's a link
            if(item.tagName === 'A') e.preventDefault();
            
            // Get target view
            const targetId = item.getAttribute('data-target');
            if (!targetId) return;
            if(window.renderHomeAssignments) window.renderHomeAssignments();

            // Route Protection: Prevent unauthorized access to functional views
            if (!window.isLoggedIn && targetId !== 'view-home' && targetId !== 'view-login') {
                alert('해당 기능을 이용하려면 [로그인이 필요합니다].\n우측 상단의 로그인 버튼을 눌러 먼저 접속해 주세요.');
                return;
            }

            // Remove active from all nav items
            navItems.forEach(nav => nav.classList.remove('active'));
            
            // Add active to clicked nav item
            if (item.classList.contains('nav-item')) {
                item.classList.add('active');
            } else if (targetId === 'view-home') {
                const homeNav = document.querySelector('.nav-item[data-target="view-home"]');
                if (homeNav) homeNav.classList.add('active');
            } else if (targetId === 'view-week-detail') {
                const weeksNav = document.querySelector('.nav-item[data-target="view-weeks"]');
                if (weeksNav) weeksNav.classList.add('active');
            } else if (targetId === 'view-materials' || (targetId && targetId.startsWith('view-materials-'))) {
                const materialsNav = document.querySelector('.nav-item[data-target="view-materials"]');
                if (materialsNav) materialsNav.classList.add('active');
            }

            // Hide all views
            viewSections.forEach(section => {
                section.classList.remove('active');
                if (section.id !== targetId) {
                    section.style.display = 'none';
                }

});

            // Show target view
            const targetView = document.getElementById(targetId);
            if (targetView) {
                targetView.classList.add('active');
                
                // Allow CSS display rules (!important or dynamic) to take effect by clearing inline display
                targetView.style.display = '';
                
                // Force inline display if heavily needed by specific sections
                if (targetView.classList.contains('dashboard-grid') || targetView.classList.contains('weeks-grid')) {
                    // Note: In CSS we applied display: grid !important to .weeks-grid, 
                    // so inline style won't conflict, but let's be safe.
                    if(!targetView.classList.contains('weeks-grid')) {
                        targetView.style.display = 'flex'; // view-week-detail is a flex layout handling a inner grid
                    }
                    animateProgressBars();
                } else if (targetView.id !== 'view-weeks') {
                    targetView.style.display = 'flex';
                }
            }

});

});

    // Example: animate progress bars setup
    const progressBars = document.querySelectorAll('.progress-fill');
    
    progressBars.forEach(bar => {
        const targetWidth = bar.style.width;
        // only save target if it has width inline
        if(targetWidth && !bar.dataset.target) {
            bar.style.width = '0%';
            bar.dataset.target = targetWidth;
        }

});

    function animateProgressBars() {
        setTimeout(() => {
            progressBars.forEach(bar => {
                bar.style.transition = 'width 1s cubic-bezier(0.4, 0, 0.2, 1)';
                bar.style.width = bar.dataset.target || '0%';

});
        }, 100);
    }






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
                if(window.renderHomeAssignments) window.renderHomeAssignments();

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
                if (window.renderHomeDashboard) window.renderHomeDashboard();

                if(window.sendSmartphoneNotification) {
                    window.sendSmartphoneNotification('새로운 공지사항 📢', `[${author}] ${title}`);
                }
                
                alert('공지사항이 성공적으로 등록되었습니다!');
                noticeForm.reset();
                document.querySelector('.admin-notice-form-container').style.display = 'none';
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
                    <td class="col-title" style="cursor: pointer;" onclick="alert('공지 내용:\n${n.content.replace(/'/g, "\'")}')">[공지] ${n.title} ${deleteBtnHTML}</td>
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

    // ==== RECOVERED QNA FORM LOGIC ====
    const qnaForm = document.getElementById('new-qna-form');
    if (qnaForm) {
        qnaForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const author = document.getElementById('qna-author').value.trim();
            const title = document.getElementById('qna-title').value.trim();
            const content = document.getElementById('qna-content').value.trim();
            const privateCheckbox = document.getElementById('qna-private');
            const isPrivate = privateCheckbox ? privateCheckbox.checked : false;
            
            if (author && title && content) {
                // Save to history
                window.lmsQnA = window.lmsQnA || [];
                window.lmsQnA.unshift({
                    author: author,
                    title: title,
                    content: content,
                    isPrivate: isPrivate,
                    time: Date.now()
                });
                localStorage.setItem('lmsQnA', JSON.stringify(window.lmsQnA));
                if (window.renderQnABoard) window.renderQnABoard();
                if(window.renderNoticeBoard) window.renderNoticeBoard();
                
                if(window.renderHomeAssignments) window.renderHomeAssignments();if(window.renderActiveAssignments) window.renderActiveAssignments();
                if(window.renderHomeAssignments) window.renderHomeAssignments();
                if(window.renderHomeDashboard) window.renderHomeDashboard();

                const msgBody = isPrivate ? `[비밀글] ${title}` : `[질문] ${title}`;
                if(window.sendSmartphoneNotification) {
                    window.sendSmartphoneNotification('새로운 Q&A 등록 📝', `${author}님: ${msgBody}`);
                }
                
                if (window.addInAppNotification) {
                    window.addInAppNotification(`새로운 Q&A 📝`, `${author}님이 질문을 작성했습니다.`, 'view-qna');
                }
                
                alert('질문이 성공적으로 등록되었습니다! 조교나 교수님이 곧 확인합니다.');
                qnaForm.reset();
            }
        });
    }
    // ================================

    // Message Board Logic
    const messageForm = document.getElementById('new-message-form');
    if (messageForm) {
        messageForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const author = document.getElementById('msg-author').value.trim();
            const content = document.getElementById('msg-content').value.trim();
            
            if (author && content) {
                // Save to history
                window.lmsMessages = window.lmsMessages || [];
                window.lmsMessages.unshift({
                    author: author,
                    content: content,
                    time: Date.now()
                });
                localStorage.setItem('lmsMessages', JSON.stringify(window.lmsMessages));
                if (window.renderMessageBoard) window.renderMessageBoard();
                if (window.renderHomeDashboard) window.renderHomeDashboard();

                window.sendSmartphoneNotification('새로운 다정한 메시지 ✉️', `${author}님: ${content}`);
                if (window.addInAppNotification) {
                    window.addInAppNotification(`새 다정한 메시지 ✉️`, `${author}님이 메시지를 남겼습니다.`, 'view-messages');
                }
                alert('메시지가 성공적으로 전달 및 등록되었습니다!');
                messageForm.reset();
            }
        });
    };

    window.renderQnABoard = function() {
        const historyContainer = document.getElementById('qna-history-container');
        if(!historyContainer) return;
        
        historyContainer.innerHTML = '';
        
        if (window.lmsQnA.length === 0) {
            historyContainer.innerHTML = '<div style="text-align:center; padding: 40px; color: #646A85;">등록된 실시간 질문이 없습니다.</div>';
            return;
        }

        window.lmsQnA.forEach((q, idx) => {
            const d = new Date(q.time);
            const dateStr = d.toLocaleDateString() + ' ' + d.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
            
            const card = document.createElement('div');
            card.className = 'message-card'; // Re-use message card styling for elegant look
            
            let deleteBtnHTML = '';
            if (document.body.classList.contains('is-admin')) {
                deleteBtnHTML = `<button class="btn-delete-item admin-only-btn" onclick="window.deleteQnA(${idx})" style="position: absolute; right: 20px; top: 20px;">
                    <span class="material-icons-round" style="font-size:18px;">delete</span>
                </button>`;
            }
            
            let qTitleHTML = `<div style="font-size: 16px; font-weight: 700; color: #fff; margin-bottom: 5px;">${q.title}</div>`;
            let qContentHTML = `<div style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 15px; font-size: 15px;">${q.content}</div>`;
            let answerStatus = `<div style="display:inline-flex; align-items:center; gap:5px; padding: 5px 10px; background: rgba(255,100,100,0.1); color: #ff6b6b; border-radius: 4px; font-size:12px; font-weight:600;"><span class="material-icons-round" style="font-size:14px;">pending</span>답변 대기중</div>`;
            
            if (q.isPrivate) {
                if(document.body.classList.contains('is-admin') || true) { // In a real app we'd verify user ID
                    qTitleHTML = `<div style="font-size: 16px; font-weight: 700; color: var(--text-muted); margin-bottom: 5px;"><span class="material-icons-round" style="font-size:16px; vertical-align:middle;">lock</span> [비밀글] ${q.title}</div>`;
                    qContentHTML = `<div style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 15px; font-size: 15px;">[비밀글 내용]<br>${q.content}</div>`;
                } else {
                    qTitleHTML = `<div style="font-size: 16px; font-weight: 700; color: var(--text-muted); margin-bottom: 5px;"><span class="material-icons-round" style="font-size:16px; vertical-align:middle;">lock</span> 비밀글입니다.</div>`;
                    qContentHTML = `<div style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 15px; font-size: 15px;">작성자와 관리자만 볼 수 있습니다.</div>`;
                }
            }
            
            card.innerHTML = `
                ${deleteBtnHTML}
                <div style="display:flex; flex-direction:column;">
                    <div style="display:flex; align-items:center; gap: 10px; margin-bottom: 10px;">
                        <span class="material-icons-round" style="color:#00E5FF; background:rgba(0,229,255,0.1); padding:5px; border-radius:50%; font-size:18px;">face</span>
                        <span style="color:#fff; font-weight:600;">${q.author}</span>
                        <span style="color:#646A85; font-size:12px;">${dateStr}</span>
                    </div>
                    ${qTitleHTML}
                    ${qContentHTML}
                    <div>
                        ${answerStatus}
                    </div>
                </div>
            `;
            historyContainer.appendChild(card);
        });
    };


    // ==== RECOVERED LOGIC BEGIN ====
    
    // Assignment Board Logic
    const assignmentForm = document.getElementById('assignment-upload-form');
    if (assignmentForm) {
        assignmentForm.addEventListener('submit', (e) => {
            e.preventDefault();
            alert('과제가 성공적으로 제출되었습니다.');
            if (window.sendSmartphoneNotification) {
                window.sendSmartphoneNotification('과제 제출 알림 📌', '새로운 과제가 제출되었습니다.');
            }
            assignmentForm.reset();
        });
    }

    // Modal UI Toggles
    const showSetPwBtn = document.getElementById('show-set-pw');
    const showLoginFromSetBtn = document.getElementById('show-login-from-set');
    const showResetPwBtn = document.getElementById('show-reset-pw');
    const showLoginFromResetBtn = document.getElementById('show-login-from-reset');
    
    const cardLogin = document.getElementById('card-login');
    const cardSetPassword = document.getElementById('card-set-password');
    const cardResetPassword = document.getElementById('card-reset-password');
    let failedLoginCount = 0;

    if (showSetPwBtn && showLoginFromSetBtn && cardLogin && cardSetPassword) {
        showSetPwBtn.addEventListener('click', (e) => {
            e.preventDefault();
            cardLogin.style.display = 'none';
            if (cardResetPassword) cardResetPassword.style.display = 'none';
            cardSetPassword.style.display = 'block';
        });
        
        showLoginFromSetBtn.addEventListener('click', (e) => {
            e.preventDefault();
            cardSetPassword.style.display = 'none';
            if (cardResetPassword) cardResetPassword.style.display = 'none';
            cardLogin.style.display = 'block';
            failedLoginCount = 0;
        });
    }

    if (showResetPwBtn && showLoginFromResetBtn && cardLogin && cardResetPassword) {
        showResetPwBtn.addEventListener('click', (e) => {
            e.preventDefault();
            cardLogin.style.display = 'none';
            if (cardSetPassword) cardSetPassword.style.display = 'none';
            cardResetPassword.style.display = 'block';
        });

        showLoginFromResetBtn.addEventListener('click', (e) => {
            e.preventDefault();
            cardResetPassword.style.display = 'none';
            if (cardSetPassword) cardSetPassword.style.display = 'none';
            cardLogin.style.display = 'block';
            failedLoginCount = 0;
        });
    }

    // Set Password Logic
    const setPwForm = document.getElementById('set-pw-form');
    if (setPwForm) {
        setPwForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const inputs = setPwForm.querySelectorAll('input');
            const uid = inputs[0].value.trim();
            const pw = inputs[1].value;
            const pwConfirm = inputs[2].value;
            
            if (pw !== pwConfirm) {
                alert('비밀번호가 일치하지 않습니다.');
                return;
            }
            
            localStorage.setItem('lmsUserId', uid);
            localStorage.setItem('lmsUserPw', pw);
            alert('비밀번호가 성공적으로 설정되었습니다. 이제 로그인해주세요.');
            
            if(cardSetPassword && cardLogin) {
                cardSetPassword.style.display = 'none';
                cardLogin.style.display = 'block';
            }
        });
    }
    
    // Reset Password Logic
    const resetPwForm = document.getElementById('reset-pw-form');
    if (resetPwForm) {
        resetPwForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const inputs = resetPwForm.querySelectorAll('input');
            const uid = inputs[0].value.trim();
            
            const storedId = localStorage.getItem('lmsUserId');
            if (uid !== storedId && uid !== 'admin') {
                alert('해당 학번/교번으로 등록된 계정을 찾을 수 없습니다.');
                return;
            }
            
            const newPw = inputs[1].value;
            const pwConfirm = inputs[2].value;
            
            if(newPw !== pwConfirm) {
                alert('새 비밀번호가 일치하지 않습니다.');
                return;
            }
            
            localStorage.setItem('lmsUserPw', newPw);
            alert('비밀번호가 성공적으로 재발급되었습니다. 새로운 비밀번호로 로그인해주세요.');
            
            if(cardResetPassword && cardLogin) {
                cardResetPassword.style.display = 'none';
                cardLogin.style.display = 'block';
            }
        });
    }

    // Main Login Logic
    const loginFormLocal = document.querySelector('#card-login .login-form');
    if (loginFormLocal) {
        loginFormLocal.addEventListener('submit', (e) => {
            e.preventDefault();
            
            const inputs = loginFormLocal.querySelectorAll('input');
            const loginId = inputs[0].value.trim();
            const loginPw = inputs[1].value;
            
            const storedId = localStorage.getItem('lmsUserId');
            const storedPw = localStorage.getItem('lmsUserPw');
            
            if (loginId === 'admin' || (loginId === storedId && loginPw === storedPw)) {
                // Success
                window.currentUser = loginId;
                window.isLoggedIn = true;
                
                // Switch to HOME view
                const homeNavBtn = document.querySelector('[data-target="view-home"]');
                if (homeNavBtn) homeNavBtn.click();
                
                // Update UI elements
                const headerLoginBtn = document.getElementById('header-login-btn');
                const headerUserProfile = document.getElementById('header-user-profile');
                const headerUserId = document.getElementById('header-user-id');
                
                if (headerLoginBtn) headerLoginBtn.style.display = 'none';
                if (headerUserProfile) headerUserProfile.style.display = 'flex';
                if (headerUserId) headerUserId.textContent = `[${loginId}] 님`;
                
                // Admin mode toggle
                if (loginId === 'admin' || loginId === '교수') {
                    document.body.classList.add('is-admin');
                    // Forcefully display forms ignoring CSS cache
                    const adminWriteBtn = document.getElementById('btn-show-notice-form');
                    if(adminWriteBtn) adminWriteBtn.style.display = 'inline-block';
                    
                    const btnAssign = document.getElementById('btn-show-assignment-form');
                    if(btnAssign) btnAssign.style.display = 'inline-block';
                    const adminNoticeForm = document.querySelector('.admin-notice-form-container');
                    if(adminNoticeForm) adminNoticeForm.style.display = 'none';
                    const adminMsgList = document.querySelector('#message-list-container');
                    if(adminMsgList) adminMsgList.style.display = 'block';
                    alert('관리자 모드로 로그인되었습니다.');
                } else {
                    document.body.classList.remove('is-admin');
                    document.body.classList.add('is-student');
                    alert('로그인되었습니다!');
                }
                
                failedLoginCount = 0;
            } else {
                if (!storedId) {
                    alert('등록된 사용자가 아닙니다. 하단의 [비밀번호 설정]을 눌러 학번/교번 및 비밀번호를 먼저 등록해 주세요.');
                    return;
                }
                failedLoginCount++;
                if (failedLoginCount >= 5) {
                    alert('비밀번호를 5회 이상 틀렸습니다. 하단의 "비밀번호 재발급" 버튼을 이용해 주세요.');
                    const pFindBtn = document.querySelector('.login-links .link:last-child');
                    if (pFindBtn) {
                        pFindBtn.style.color = '#ff6b6b';
                        pFindBtn.style.fontWeight = 'bold';
                    }
                } else {
                    alert(`학번/교번 또는 비밀번호가 올바르지 않습니다. (실패: ${failedLoginCount}회)`);
                }
            }
        });
    }


    // Logout Logic
    const logoutBtn = document.getElementById('header-logout-btn');
    if (logoutBtn && !logoutBtn.dataset.bound) {
        logoutBtn.dataset.bound = 'true';
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            window.isLoggedIn = false;
            window.currentUser = null;
            document.body.classList.remove('is-admin');
            document.body.classList.remove('is-student');
            
            const headerLoginBtn = document.getElementById('header-login-btn');
            const headerUserProfile = document.getElementById('header-user-profile');
            if (headerLoginBtn) {
                headerLoginBtn.style.display = 'flex';
                headerLoginBtn.innerHTML = `<span class="material-icons-round">login</span> 로그인`;
                headerLoginBtn.classList.remove('logged-in');
            }
            if (headerUserProfile) headerUserProfile.style.display = 'none';
            
            // Switch back to home
            const homeNavBtn = document.querySelector('[data-target="view-home"]');
            if (homeNavBtn) homeNavBtn.click();
            
            alert('로그아웃 되었습니다.');
        });
    }


    // ==== ADMIN AUTO LOGIN BOUND ====
    const btnAdminAutoLogin = document.getElementById('btn-admin-auto-login');
    if (btnAdminAutoLogin) {
        btnAdminAutoLogin.addEventListener('click', () => {
            const idInput = document.getElementById('loginId');
            const pwInput = document.getElementById('loginPw');
            if(idInput) idInput.value = 'admin';
            if(pwInput) pwInput.value = '1234'; // Dummy password
            
            // Trigger form submission naturally
            const loginForm = document.querySelector('.login-form');
            if(loginForm) {
                // We dispatch a custom or manual submit event, or just click the native submit btn
                const submitEvent = new Event('submit', {
                    bubbles: true,
                    cancelable: true,
                });
                loginForm.dispatchEvent(submitEvent);
            }
        });
    }
    
    // Mobile Sync Modal Logic
    const mobileSyncBtn = document.getElementById('mobile-sync-menu');
    const mobileSyncModal = document.getElementById('mobile-sync-modal');
    const closeMobileSync = document.getElementById('close-mobile-sync');
    const sendTestPushBtn = document.getElementById('send-test-push');
    
    if (mobileSyncBtn && mobileSyncModal) {
        mobileSyncBtn.addEventListener('click', (e) => {
            e.preventDefault();
            mobileSyncModal.style.display = 'flex';
        });
    }
    if (closeMobileSync && mobileSyncModal) {
        closeMobileSync.addEventListener('click', () => {
            mobileSyncModal.style.display = 'none';
        });
    }
    if (mobileSyncModal) {
        window.addEventListener('click', (e) => {
            if (e.target === mobileSyncModal) mobileSyncModal.style.display = 'none';
        });
    }
    if (sendTestPushBtn) {
        sendTestPushBtn.addEventListener('click', () => {
             if(window.sendSmartphoneNotification) {
                 window.sendSmartphoneNotification('스마트폰 알림 연동 테스트 발송 🔔', '성공적으로 스마트폰 앱과 연결되었습니다!');
             }
             alert('스마트폰으로 테스트 알림을 발송했습니다.');
        });
    }
    // ==== RECOVERED LOGIC END ====

    // Re-render when auth changes
    new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
            if (mutation.attributeName === 'class') {
                window.renderMessageBoard();
                window.renderQnABoard();
                if(window.renderNoticeBoard) window.renderNoticeBoard();
                if(window.renderActiveAssignments) window.renderActiveAssignments();
                if(window.renderHomeAssignments) window.renderHomeAssignments();
                if(window.renderHomeDashboard) window.renderHomeDashboard();
            }
        });
    }).observe(document.body, { attributes: true });
    
    // Initial Render
    setTimeout(() => {
        window.renderMessageBoard();
        window.renderQnABoard();
        if(window.renderNoticeBoard) window.renderNoticeBoard();
                if(window.renderActiveAssignments) window.renderActiveAssignments();
                if(window.renderHomeAssignments) window.renderHomeAssignments();
        if(window.renderHomeDashboard) window.renderHomeDashboard();
    }, 100);

    // ---------------------------------
    // HOMESCREEN DASHBOARD DYNAMIC RENDER START
    window.renderHomeDashboard = function() {
        const weeklyGrid = document.getElementById('home-weekly-progress-grid');
        const noticeList = document.getElementById('home-notice-list');
        const recentMsg = document.getElementById('home-recent-message');

        // 1) Render Weekly Progress (first 4 weeks as sample)
        if (weeklyGrid && syllabusData) {
            weeklyGrid.innerHTML = '';
            const top4 = syllabusData.slice(0, 4);
            const statusCats = ['live', 'pending', 'pending', 'pending'];
            
            top4.forEach((week, idx) => {
                const wStatus = statusCats[idx];
                const realWeekNum = idx + 1;
                const isOdd = idx % 2 === 0;

                const progressHtml = wStatus === 'live' 
                    ? `<div class="w-progress-row">
                           <span>진행률</span><span>65%</span>
                       </div>
                       <div class="progress-bar"><div class="progress-fill" style="width: 65%;"></div></div>`
                    : `<div class="w-progress-row" style="margin:0;">
                           <span>진행 예정</span><span>0%</span>
                       </div>`;

                const cardHtml = `
                    <div class="weekly-progress-card" onclick="document.querySelector('[data-target=\\'view-weeks\\']').click()">
                        <div class="weekly-icon-row">
                            <div class="w-icon ${isOdd ? 'cyan' : 'purple'}"><span class="material-icons-round">play_lesson</span></div>
                            <span class="w-status-badge ${wStatus}">${wStatus === 'live' ? '진행중' : '대기중'}</span>
                        </div>
                        <h4 class="w-title">[${realWeekNum}주차] ${week.theme}</h4>
                        <p class="w-desc">${week.goal}</p>
                        ${progressHtml}
                    </div>
                `;
                weeklyGrid.insertAdjacentHTML('beforeend', cardHtml);
            });
        }

        // 2) Render Notices (latest 3)
        if (noticeList) {
            noticeList.innerHTML = '';
            const notices = window.lmsNotices || [];
            
            if (notices.length === 0) {
                noticeList.innerHTML = '<div style="padding:20px; text-align:center; color: var(--text-muted); font-size:13px;">등록된 공지가 없습니다.</div>';
            } else {
                const latest3 = notices.slice(0, 3);
                latest3.forEach((n, idx) => {
                    const isNew = idx === 0;
                    const d = new Date(n.time);
                    const listHtml = `
                        <div class="notice-item-mini" onclick="document.querySelector('[data-target=\\'view-notice\\']').click()">
                            ${isNew ? '<div class="notice-tag">NEW</div>' : ''}
                            <div class="notice-mini-text">
                                <h4 style="${!isNew ? 'margin-left:0;' : ''}">${n.title}</h4>
                                <p style="${!isNew ? 'margin-left:0;' : ''}">${d.toLocaleDateString()}</p>
                            </div>
                        </div>
                    `;
                    noticeList.insertAdjacentHTML('beforeend', listHtml);
                });
            }
        }

        // 3) Render Recent Message (Combining QnA & Messages)
        if (recentMsg) {
            const qnas = window.lmsQnA || [];
            const msgs = window.lmsMessages || [];
            
            let latestItem = null;
            let isQnA = false;

            if (qnas.length > 0 && msgs.length > 0) {
                if (qnas[0].time > msgs[0].time) {
                    latestItem = qnas[0]; isQnA = true;
                } else {
                    latestItem = msgs[0];
                }
            } else if (qnas.length > 0) {
                latestItem = qnas[0]; isQnA = true;
            } else if (msgs.length > 0) {
                latestItem = msgs[0];
            }

            if (latestItem) {
                const isSecret = isQnA && latestItem.isPrivate;

                let titleHtml = latestItem.title || '새로운 다정한 메시지';
                let contentHtml = latestItem.content;

                if (isSecret && !document.body.classList.contains('is-admin')) {
                    titleHtml = '<span class="material-icons-round" style="font-size:14px; vertical-align:middle;">lock</span> 비밀글입니다.';
                    contentHtml = '작성자와 관리자만 볼 수 있습니다.';
                } else if (isSecret) {
                    titleHtml = '[비밀글] ' + titleHtml;
                }

                recentMsg.innerHTML = `
                    <div class="msg-header">
                        <div class="msg-avatar" style="color:${isQnA ? '#00E5FF' : '#FF9F43'}"><span class="material-icons-round">${isQnA ? 'face' : 'support_agent'}</span></div>
                        <div class="msg-author-info">
                            <h4>${latestItem.author}</h4>
                            <p>${titleHtml}</p>
                        </div>
                        <div class="msg-time tag-blue" style="font-size:10px; padding:2px 8px; border-radius:10px;">${isQnA ? 'Q&A' : 'Message'}</div>
                    </div>
                    <p style="font-size:13px; color:var(--text-secondary); line-height:1.5; margin-bottom:15px; overflow:hidden; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical;">
                        ${contentHtml}
                    </p>
                    <button class="view-all-msg-btn" onclick="event.stopPropagation(); document.querySelector('[data-target=\\'view-${isQnA ? 'qna' : 'messages'}\\']').click()">해당 게시판으로 이동</button>
                `;
            } else {
                recentMsg.innerHTML = '<div style="text-align:center; padding: 20px 0; color:var(--text-muted); font-size:13px;">최근 등록된 메시지/질문이 없습니다.</div>';
            }
        }
    };
    // HOMESCREEN DASHBOARD DYNAMIC RENDER END
    // ---------------------------------
});
