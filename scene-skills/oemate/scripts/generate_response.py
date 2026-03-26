#!/usr/bin/env python3
import argparse
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from auth import get_token, api_get

def get_issue(org, repo, number):
    return api_get(f"/repos/{org}/{repo}/issues/{number}")

def analyze_issue(issue):
    title = issue.get("title", "")
    body = issue.get("body", "") or ""
    labels = [l.get("name") for l in issue.get("labels", [])]
    state = issue.get("state", "")
    assignee = issue.get("assignee", {})
    author = issue.get("user", {})
    comments_count = issue.get("comments", 0)

    result = f"## Issue 分析\n\n"
    result += f"**标题:** {title}\n"
    result += f"**状态:** {state}\n"
    result += f"**标签:** {', '.join(labels) if labels else 'None'}\n"
    result += f"**作者:** {author.get('login', 'N/A')}\n"
    result += f"**分配给:** {assignee.get('login', 'N/A') if assignee else 'N/A'}\n"
    result += f"**评论数:** {comments_count}\n\n"

    # CVE issue - no reply needed
    if any("CVE" in label for label in labels):
        result += "## 操作建议\n\n"
        result += "⚠️ **CVE类型issue，无需回复**\n"
        result += "- 查看issue内容确认CVE状态\n"
        result += "- 如需处理，按照CVE处理流程进行\n"
        result += "- 可跳过此issue\n"
        return result

    # Bug issue
    if any("bug" in label.lower() for label in labels):
        result += "## 操作建议\n\n"
        result += "🐛 **Bug类型issue，需要回复**\n"
        return result

    # Question issue
    if any("question" in label.lower() for label in labels):
        result += "## 操作建议\n\n"
        result += "❓ **Question类型issue，需要回复**\n"
        return result

    # Enhancement/Feature issue
    if any(label in ["enhancement", "feature", "新需求"] for label in labels):
        result += "## 操作建议\n\n"
        result += "✨ **Enhancement/Feature类型issue，需要回复**\n"
        return result

    # Default - need to see content
    result += "## 操作建议\n\n"
    result += "📝 **需要查看内容判断是否回复**\n"
    return result

def generate_reply_suggestion(issue):
    title = issue.get("title", "")
    body = issue.get("body", "") or ""
    labels = [l.get("name") for l in issue.get("labels", [])]
    author = issue.get("user", {})

    suggestion = "\n## Issue 内容摘要\n\n"
    suggestion += f"**作者:** {author.get('login', 'N/A')}\n"

    # Show first 500 chars of body
    if body:
        preview = body[:800] if len(body) > 800 else body
        suggestion += f"**内容预览:**\n```\n{preview}\n```\n\n"
    else:
        suggestion += "**内容:** (空)\n\n"

    # CVE issue
    if any("CVE" in label for label in labels):
        suggestion += "## 回复建议\n\n"
        suggestion += "⚠️ **CVE类型issue，无需回复**\n"
        return suggestion

    # Check body content for specific patterns
    if "缺陷描述" in body or "Bug:" in body or "bug:" in body:
        suggestion += "## 回复建议\n\n"
        suggestion += "🐛 **Bug类型issue，建议回复：**\n"
        suggestion += "```\n"
        suggestion += "Thank you for reporting this bug. Could you please provide:\n"
        suggestion += "1. Environment details (OS version, software version)\n"
        suggestion += "2. Steps to reproduce\n"
        suggestion += "3. Expected vs actual behavior\n"
        suggestion += "4. Any relevant logs or error messages\n"
        suggestion += "```\n"
        return suggestion

    if "需求" in body or "特性" in body or "feature" in body.lower():
        suggestion += "## 回复建议\n\n"
        suggestion += "✨ **Feature/需求类型issue，建议回复：**\n"
        suggestion += "```\n"
        suggestion += "Thank you for this enhancement suggestion. To better understand the requirements:\n"
        suggestion += "1. What problem does this feature solve?\n"
        suggestion += "2. Any specific use cases?\n"
        suggestion += "3. Would you be willing to contribute a PR?\n"
        suggestion += "```\n"
        return suggestion

    # Default
    suggestion += "## 回复建议\n\n"
    suggestion += "📝 **通用回复模板：**\n"
    suggestion += "```\n"
    suggestion += "Thank you for your contribution. I'm looking into this issue.\n"
    suggestion += "Please feel free to provide additional details if needed.\n"
    suggestion += "```\n"
    return suggestion

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--issue-url", required=True, help="Full URL of the issue")
    parser.add_argument("--analyze-only", action="store_true", help="Only analyze without generating reply")
    args = parser.parse_args()

    parts = args.issue_url.replace("https://gitcode.com/", "").split("/")
    org, repo, _, number = parts[0], parts[1], parts[2], int(parts[3])

    issue = get_issue(org, repo, number)
    output = analyze_issue(issue)
    if not args.analyze_only:
        output += generate_reply_suggestion(issue)
    print("\n" + output)