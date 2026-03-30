import os
import re

def clear_notice_list(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    # Find everything between <tbody> and </tbody> after notice-table
    target_pattern = r"(<table class=\"notice-table\">[\s\S]*?<tbody>)[\s\S]*?(</tbody>)"
    
    empty_tbody = r"\1\n                                <!-- 동적으로 추가되는 공지사항만 표시됩니다 -->\n                            \2"
    
    new_html = re.sub(target_pattern, empty_tbody, html)
    
    if new_html != html:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_html)
            print(f"Cleared fake notices in {filepath}")
    else:
        print(f"Could not find target in {filepath}")

clear_notice_list('/Users/changwookgil/Desktop/바이브코딩/레코딩_프로젝트_LMS/index.html')
clear_notice_list('/Users/changwookgil/Desktop/바이브코딩/데쉬보드/index.html')
