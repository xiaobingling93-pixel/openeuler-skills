---
name: oe-mate
description: Manage GitCode open source community work for openEuler. Handle issues, review PRs, debug CI failures. Targets openeuler and src-openeuler organizations. Use when user mentions GitCode, community contribution, issue/PR management, CI build failures, or openEuler.
---

# OE Mate

## Overview

Handle openEuler community tasks on GitCode for openeuler and src-openeuler organizations.

## Organizations

- https://gitcode.com/openeuler/
- https://gitcode.com/src-openeuler/

## Authentication

Run `python scripts/get_token.py` to auto-extract token from browser (Chrome, Firefox, Edge).

If auto-extract fails, ask user to provide token manually.

## Daily Standup

**Trigger:** 用户说"查看我今天待完成的社区工作"或类似表达

**流程:**
```
1. 一次性获取所有任务汇总:
   - 我的 PRs (需 review): python scripts/list_prs.py --review-requested
   - 待处理 Issues (分配给我): python scripts/list_issues.py --assigned
   - 我的 Issues (我创建的): python scripts/list_issues.py --created
   - 我的 PRs (我提交的,含 CI 状态): python scripts/list_prs.py --author

2. 汇总展示 (必须附上链接):
   - 待检视 PRs: N 个
   - 待回复 Issues: N 个
   - 我的 Issues 新评论: N 个
   - 我的 PRs CI 状态: N 个

3. 询问用户选择先处理哪一种:
   - A: 待检视 PRs
   - B: 待回复 Issues
   - C: 我的 Issues 新评论
   - D: 我的 PRs CI 状态

4. 用户选择后执行对应流程
```

**汇总展示格式:**
```
## 今日社区工作汇总

| 类别 | 数量 | 详情 |
|------|------|------|
| 待检视 PRs | 5 | 见下方 A 表 |
| 待回复 Issues | 10 | 见下方 B 表 |
| 我的 Issues 新评论 | 0 | 无需处理 |
| 我的 PRs (CI 状态) | 2 | 见下方 D 表 |

请选择先处理哪种: A / B / C / D
```

## Core Workflows

### 1. Issue Handling

**Batch Processing Workflow (Recommended):**
```
1. List all assigned issues → python scripts/list_issues.py --assigned
2. Analyze ALL issues at once → get all issue details and generate reply suggestions
3. Present batch summary to user for confirmation
4. Execute comments only after user approves
```

**Batch Mode Output Format:**
```
## Assigned Issues 汇总 (N个)

| # | Issue | 类型 | 作者 | 建议回复 |
|---|-------|------|------|---------|
| 1 | [repo#1](url) | Bug | author | 建议回复摘要 |
...

## 详细回复内容
**Issue 1 - repo#1:**
回复内容详情

---
**请确认是否按上述内容评论所有 issues（输入"确认"）？**
```

**Single Issue Workflow (Alternative):**
```
1. List assigned issues → python scripts/list_issues.py --assigned
2. Analyze issue → python scripts/generate_response.py --issue-url <url>
3. Review suggested reply and wait for user confirmation
4. Post comment (only after user approves) → python scripts/post_comment.py
```

**Post-comment Behavior:**
- `post_comment.py` 会自动：
  - 检测是否已评论过，已评论则跳过
  - 评论第一行自动添加 "此评论来自oe-mate"

### 2. PR Review

**PR Review Workflow (Batch Mode):**
```
1. List PRs for review → python scripts/list_prs.py --review-requested
2. Check if already reviewed → GET /repos/{owner}/{repo}/pulls/{number}/comments
3. Analyze PRs:
   - Get PR details: GET /repos/{owner}/{repo}/pulls/{number}
   - Get code changes: GET /repos/{owner}/{repo}/pulls/{number}/files
   - Get diff: GET /repos/{owner}/{repo}/pulls/{number}/files (with per_page for all files)
4. Code Review Analysis (必须进行代码审查):
   - Compare PR description vs actual code changes
   - Check if title matches the changes
   - Analyze code quality, potential bugs, style issues
   - Check for missing tests or documentation
5. Generate review suggestions:
   - If code looks good → LGTM (event: APPROVE)
   - If issues found → Request Changes (event: CHANGES_REQUESTED) with specific comments
6. Present batch summary with links and review comments
7. Wait for user confirmation
8. Submit reviews after approval
```

**Code Review 5步法 (在步骤4使用):**

1. **Context** — 理解 PR 描述，确认要解决的问题
   - 读取 PR 描述和标题
   - 用一句话总结 PR 意图

2. **Structure** — 审查架构和设计决策
   - 是否遵循项目现有模式？
   - 新增的抽象是否合理？

3. **Details** — 检查代码质量、安全，性能
   - 检查常见问题模式（见下方）

4. **Tests** — 验证测试覆盖和质量
   - 是否有新增测试？
   - 测试是否覆盖边界情况？

5. **Feedback** — 生成分类报告

**常见问题模式 (必须检查):**

| 问题类型 | 代码示例 |
|---------|---------|
| N+1 查询 | `for user in users: Order.objects.filter(user=user)` |
| 魔法数字 | `if status == 3:` → 应使用常量 |
| SQL 注入 | `f"SELECT * FROM users WHERE id = {user_id}"` |
| 硬编码密码 | `password = "xxx"` |
| 资源泄漏 | 打开文件/连接未关闭 |
| 空指针 | 未做空值检查直接调用方法 |

**审查决策规则:**
- **LGTM (APPROVE)**: 无严重/重要问题
- **Request Changes (CHANGES_REQUESTED)**: 发现需要修复的问题

**Review Format:**
```
来自oe-mate的检视

## PR 审查报告: {repo}!{number}

### Summary
一句话描述 PR 意图 + 整体评估

### Critical Issues (严重 - 必须修复)
1. [文件: xxx] 问题描述...

### Major Issues (重要 - 应该修复)
1. [文件: xxx] 建议描述...

### Minor Issues (次要 - 建议改进)
1. [文件: xxx] 改进建议...

### Verdict
[ LGTM | Request Changes ]
```

**Batch Output Format:**
```
## 待检视 PRs 分析 (N个)

### 1. repo!1
- **标题:** xxx
- **作者:** author
- **文件:** N 个文件修改 (+X -Y)
- **代码审查:**
  - 描述与代码是否一致: ✓/✗
- **问题:**
  - Critical: 0 个
  - Major: 1 个 (具体描述)
- **结论:** LGTM / Request Changes

## 建议提交的检视意见

| # | PR | 结论 | 问题数 | 链接 |
|---|-----|------|--------|------|
| 1 | repo!1 | LGTM | 0 | [查看](url) |
| 2 | repo!2 | Request Changes | 3 | [查看](url) |

**请确认要提交哪些检视意见？（输入"确认"提交所有）**
```

**Submit Review API:**
```
POST /repos/{owner}/{repo}/pulls/{number}/reviews
Body: {"body": "来自oe-mate的检视\n\n## PR 审查报告\n\n### Critical Issues\n...\n\n### Verdict\n[Request Changes]", "event": "CHANGES_REQUESTED"}
```

**Review Constraints:**

MUST DO:
- 在审查前总结 PR 意图
- 提供具体、可操作的反馈
- 按严重程度排序反馈 (critical → minor)
- 检查安全问题

MUST NOT DO:
- 傲慢或粗鲁
- 当 linter 存在时挑剔风格
- 不理解原因就审查

### 3. Track My Issues

```
1. List my issues → python scripts/list_issues.py --created
2. Check new comments → python scripts/check_my_issues_comments.py
3. If new comments found:
   - Present details and suggest reply (附上链接)
   - Wait for user confirmation
   - Post reply using post_comment.py
```

**查看 Issues 时必须附上链接**，使用表格格式：
```
| # | Issue | 标签 | 评论 | 链接 |
|---|-------|------|------|------|
| 1 | 标题... | sig/doc | 3 | [链接](url) |
```

### 4. Track My PRs + CI Debug

**查看 PRs 格式（必须附上链接）：**
```
| # | PR | 状态 | CI | 链接 |
|---|-----|------|-----|------|
| 17 | spec: fix cargo vendor... | open | ❌ 失败 | [epkg!17](url) |
```

**CI Debug Workflow:**
```
1. List my PRs → python scripts/list_prs.py --author
2. Check CI failures → check labels for ci_failed
3. Get CI log:
   - Get PR comments: GET /repos/{owner}/{repo}/pulls/{number}/comments
   - Extract CI job URLs from comments
   - Fetch CI log from Jenkins URL
4. Analyze failure and suggest fix (具体修复方案需根据实际错误分析)
5. Push fix:
   - Check if fork exists: GET /repos/{username}/{repo}
   - If not, fork via: POST /repos/{upstream}/forks
   - Clone fork: git clone https://gitcode.com/{username}/{repo}.git
   - Create branch and fix
   - Commit and push: git push origin {branch}
```

**API Endpoint:**
```
GET https://api.gitcode.com/api/v5/repos/{owner}/{repo}/pulls/{number}/comments
```

## Reference Files

- `references/issues.md` - Issue handling guide
- `references/prs-review.md` - PR review workflow
- `references/ci-debug.md` - CI failure analysis
- `references/api-usage.md` - API endpoint reference