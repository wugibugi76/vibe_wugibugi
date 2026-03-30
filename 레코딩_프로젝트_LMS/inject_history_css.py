import os
import re

CSS_CODE = """
/* ---------------- Message & QnA History Board ---------------- */
.message-list {
    margin-top: 30px;
    display: flex;
    flex-direction: column;
    gap: 15px;
}

.message-card {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    position: relative;
    transition: all 0.3s ease;
}

.message-card:hover {
    background: rgba(255, 255, 255, 0.06);
    border-color: rgba(255, 255, 255, 0.1);
}

.message-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 14px;
}

.message-author {
    color: var(--text-primary);
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 8px;
}

.message-date {
    color: var(--text-secondary);
    font-size: 12px;
}

.message-body {
    color: var(--text-secondary);
    line-height: 1.6;
    font-size: 15px;
    white-space: pre-wrap;
    word-break: break-all;
}

.btn-delete-item {
    background: transparent;
    border: none;
    color: #ff4d4d;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 6px;
    border-radius: 6px;
    transition: background 0.2s;
}

.btn-delete-item:hover {
    background: rgba(255, 77, 77, 0.15);
}

body:not(.is-admin) .admin-only-btn {
    display: none !important;
}

/* Ensure Q&A items have relative positioning for absolute delete button if needed, or flex row */
.qna-item {
    position: relative;
}

.qna-summary {
    padding-right: 40px; /* Space for delete button */
}

.qna-delete-btn {
    position: absolute;
    right: 40px;
    top: 50%;
    transform: translateY(-50%);
    z-index: 10;
}

/* If expanding causes issues, we make sure it sits neatly */
details[open] .qna-delete-btn {
    top: 25px; /* Stay near the summary top */
}
"""

def inject_css(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        css = f.read()
    
    if "/* ---------------- Message & QnA History Board ---------------- */" not in css:
        css += f"\n{CSS_CODE}\n"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(css)
            print(f"Injected CSS into {filepath}")

inject_css('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/index.css')
inject_css('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/index.css')
