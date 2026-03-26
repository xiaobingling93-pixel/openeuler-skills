#!/usr/bin/env python3
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from auth import get_token, api_get

BOTS = ['openeuler-ci-bot', 'gitcode-bot', 'unknown']

CREATED_ISSUES = [
    ('openeuler/openEuler-agreements', 164),
    ('openeuler/docs-centralized', 9264),
    ('openeuler/open-source-summer', 363),
    ('openeuler/open-source-summer', 90),
    ('openeuler/open-source-summer', 91),
    ('openeuler/open-source-summer', 109),
    ('openeuler/open-source-summer', 92),
    ('openeuler/open-source-summer', 110),
    ('openeuler/open-source-summer', 96),
    ('openeuler/open-source-summer', 98),
    ('openeuler/open-source-summer', 100),
    ('openeuler/open-source-summer', 101),
]

def check_new_comments():
    print('=== 检查你创建的 issues 的新评论 ===\n')
    
    new_comments_found = False
    for repo, number in CREATED_ISSUES:
        url = f'/repos/{repo}/issues/{number}/comments'
        comments = api_get(url)
        
        human_comments = [c for c in comments if c.get('user', {}).get('login') not in BOTS]
        
        if human_comments:
            new_comments_found = True
            print(f'📌 {repo}#{number}')
            print(f'   链接: https://gitcode.com/{repo}/issues/{number}')
            for c in human_comments:
                user = c.get('user', {}).get('login', '')
                date = c.get('created_at', '')[:10]
                body = c.get('body', '')[:200]
                print(f'   {user} ({date}): {body}...')
            print()
    
    if not new_comments_found:
        print('✅ 没有发现需要回复的新评论')

if __name__ == "__main__":
    check_new_comments()