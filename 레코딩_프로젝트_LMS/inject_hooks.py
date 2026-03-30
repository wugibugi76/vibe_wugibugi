import os

def inject_hooks(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # 1. Message Hook
    target1 = "window.sendSmartphoneNotification('새로운 다정한 메시지 ✉️', `${author}님: ${content}`);"
    repl1 = """window.addInAppNotification('새로운 다정한 메시지 ✉️', `${author}님이 메시지를 남겼습니다.`, 'view-messages');
                window.sendSmartphoneNotification('새로운 다정한 메시지 ✉️', `${author}님: ${content}`);"""
    if target1 in js and "addInAppNotification('새로운 다정한 메시지" not in js:
        js = js.replace(target1, repl1)

    # 2. Q&A Hook
    target2 = "window.sendSmartphoneNotification('새로운 Q&A 질문 등록 ❓', `[${sanitizedTitle}] - ${sanitizedContent}`);"
    repl2 = """window.addInAppNotification('새로운 Q&A 질문 ❓', `[${sanitizedTitle}] 질문이 등록되었습니다.`, 'view-qna');
                window.sendSmartphoneNotification('새로운 Q&A 질문 등록 ❓', `[${sanitizedTitle}] - ${sanitizedContent}`);"""
    if target2 in js and "addInAppNotification('새로운 Q&A 질문" not in js:
        js = js.replace(target2, repl2)

    # 3. Assignment Hook
    target3 = "window.sendSmartphoneNotification('새로운 과제 업로드 📤', `${name}님의 ${week}주차 과제 (${fileInput.files[0].name}) 가 제출되었습니다.`);"
    repl3 = """window.addInAppNotification('새로운 과제 업로드 📤', `${name}님이 ${week}주차 과제를 제출했습니다.`, 'view-assignment');
            window.sendSmartphoneNotification('새로운 과제 업로드 📤', `${name}님의 ${week}주차 과제 (${fileInput.files[0].name}) 가 제출되었습니다.`);"""
    if target3 in js and "addInAppNotification('새로운 과제 업로드" not in js:
        js = js.replace(target3, repl3)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(js)

inject_hooks('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js')
inject_hooks('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
print("Successfully injected AddInAppNotification hooks!!")
