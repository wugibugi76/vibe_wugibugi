import os

def update_script(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        js = f.read()

    # 1. Auto-login
    t1 = """    if (storedUserId && keepLoginStatus === 'true') {
        window.isLoggedIn = true;"""
    r1 = """    if (storedUserId && keepLoginStatus === 'true') {
        window.isLoggedIn = true;
        if (storedUserId === 'admin' || storedUserId === 'master' || storedUserId === '교수') {
            document.body.classList.add('is-admin');
        }"""
    
    # 2. Manual Login
    t2 = """            // Success Transition
            failedLoginCount = 0;
            window.isLoggedIn = true;"""
    r2 = """            // Success Transition
            failedLoginCount = 0;
            window.isLoggedIn = true;
            if (loginId === 'admin' || loginId === 'master' || loginId === '교수') {
                document.body.classList.add('is-admin');
            }"""
            
    # 3. Logout
    t3 = """             // Reset global state
             window.isLoggedIn = false;"""
    r3 = """             // Reset global state
             window.isLoggedIn = false;
             document.body.classList.remove('is-admin');"""
             
    js = js.replace(t1, r1)
    js = js.replace(t2, r2)
    js = js.replace(t3, r3)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(js)
        
update_script('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js')
print("Successfully injected RBAC into Dashboard script.js")
