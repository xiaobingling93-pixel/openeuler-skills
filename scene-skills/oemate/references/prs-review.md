# PR Review Guide

## Code Review 5步法

### 1. Context (上下文)
- 阅读 PR 描述和标题
- 理解要解决的问题
- 用一句话总结 PR 意图

### 2. Structure (结构)
- 审查架构和设计决策
- 是否遵循项目现有模式？
- 新增的抽象是否合理？

### 3. Details (细节)
- 获取代码改动: GET /repos/{owner}/{repo}/pulls/{number}/files
- 检查代码质量、安全、性能
- 检查常见问题模式

### 4. Tests (测试)
- 是否有新增测试？
- 测试是否覆盖边界情况？
- 测试是否断言行为而非实现？

### 5. Feedback (反馈)
- 生成分类报告
- 严重问题立即标注

## 获取 PR 信息

```bash
# 列出待检视的 PRs
python scripts/list_prs.py --review-requested

# 获取 PR 详情
GET /repos/{owner}/{repo}/pulls/{number}

# 获取代码改动
GET /repos/{owner}/{repo}/pulls/{number}/files
```

## 常见问题模式

### N+1 查询
```python
# BAD: 在循环中查询
for user in users:
    orders = Order.objects.filter(user=user)

# GOOD: 批量预加载
users = User.objects.prefetch_related('orders').all()
```

### 魔法数字
```python
# BAD
if status == 3:
    ...

# GOOD
ORDER_STATUS_SHIPPED = 3
if status == ORDER_STATUS_SHIPPED:
    ...
```

### SQL 注入
```python
# BAD: 字符串拼接
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")

# GOOD: 参数化查询
cursor.execute("SELECT * FROM users WHERE id = %s", [user_id])
```

### 硬编码密码
```python
# BAD
password = "secret123"

# GOOD: 使用环境变量
import os
password = os.environ.get('PASSWORD')
```

## 审查决策

| 结论 | 条件 | Event |
|------|------|-------|
| LGTM | 无严重/重要问题 | APPROVE |
| Request Changes | 发现需要修复的问题 | CHANGES_REQUESTED |
| Comment | 建议但不强制 | COMMENT |

## 提交审查

```bash
python scripts/submit_review.py \
    --pr-url https://atomgit.com/{owner}/{repo}/merge_requests/{N} \
    --approval approved \
    --comment "来自oe-mate的检视

## PR 审查报告

### Summary
...

### Critical Issues
...

### Verdict
LGTM"
```

## 审查报告模板

```
## PR 审查报告: {repo}!{number}

### Summary
一句话描述 PR 意图 + 整体评估

### Critical Issues
1. [文件: xxx, 行号] 问题描述...

### Major Issues
1. [文件: xxx] 建议描述...

### Minor Issues
1. [文件: xxx] 改进建议...

### Positive Feedback
- [文件: xxx] 好的实现...

### Questions for Author
1. 为什么选择这个方案？

### Verdict
[ LGTM | Request Changes | Comment ]
```