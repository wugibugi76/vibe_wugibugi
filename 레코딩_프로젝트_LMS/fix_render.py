import os
import re

def fix_render_hooks(base_dir):
    js_file = os.path.join(base_dir, 'script.js')
    if not os.path.exists(js_file):
        return

    with open(js_file, 'r', encoding='utf-8') as f:
        js = f.read()

    # 1. Add to createAssignForm submit listener
    # Search for exactly: if (window.renderActiveAssignments) window.renderActiveAssignments();
    # anywhere it exists, and append renderHomeAssignments if not already there
    target_pattern = r"(if\s?\(\s?window\.renderActiveAssignments\s?\)\s?window\.renderActiveAssignments\(\);)"
    replacement = r"\1\n                if(window.renderHomeAssignments) window.renderHomeAssignments();"
    
    # Check if we already have renderHomeAssignments right after it
    # We can just do a split over the exact target and reconstruct to avoid duplicates
    parts = re.split(target_pattern, js)
    
    new_js = ""
    for i, part in enumerate(parts):
        new_js += part
        # If this part is our target pattern
        if "window.renderActiveAssignments" in part and "if" in part:
            # Look ahead at the next part
            if i + 1 < len(parts) and "window.renderHomeAssignments" not in parts[i+1][:100]:
                new_js += "\n                if(window.renderHomeAssignments) window.renderHomeAssignments();"

    # Also make sure it triggers when switching to Home view (Menu toggle)
    # The nav triggers logic usually just hides/shows sections. 
    # To be safe, let's just make sure renderHomeAssignments runs.
    
    if new_js != js:
        with open(js_file, 'w', encoding='utf-8') as f:
            f.write(new_js)
            print(f"Patched JS Render Hooks in {js_file}")

fix_render_hooks('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS')
fix_render_hooks('/Users/changwookgil/Desktop/바이브코딩/데쉬보드')
