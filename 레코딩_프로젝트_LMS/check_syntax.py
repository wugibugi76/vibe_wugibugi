import sys

try:
    # We will try to run a simple syntax check
    # But wait, esprima might not be installed. Let's just use Python's built in mechanism or simple bracket counting
    pass
except ImportError:
    pass

def check_brackets(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    
    stack = []
    lines = text.split('\n')
    for i, line in enumerate(lines):
        line = line.split('//')[0] # ignore obvious comments, not perfect but helps
        for c in line:
            if c in '{[(': stack.append((c, i+1))
            elif c in '}])':
                if not stack:
                    return f"Extra closing {c} at line {i+1}"
                top, _ = stack.pop()
                if (top == '{' and c != '}') or \
                   (top == '[' and c != ']') or \
                   (top == '(' and c != ')'):
                    return f"Mismatched {c} at line {i+1}"
    
    if stack:
        return f"Unclosed brackets: {stack}"
    return "Bracket check passed"

print("LMS:", check_brackets('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/script.js'))
print("Dashboard:", check_brackets('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/script.js'))
