# 落地清单（A 档与 C 档）

本文件列三档各自的落点与接入办法。B 档就是本技能目录，已建完。A 档和 C 档需要改用户级配置，改动之前请先签字确认。

## A 档 常驻规则

落两个位置。两处都加，只加一处跨项目会失效。

### A1 长期记忆文件

路径：`C:\Users\lenovo\.workbuddy\user-be7c883f-0657-400a-bb04-e53a8d71c30b-personal\MEMORY.md`

在文件末尾追加以下小节。原文照抄，不要改写。

```markdown
## 省 token 纪律（永久）

每次对话先过七条，写技能、改技能、写 MCP、写专家同样适用。先定位后读取，文件超 200 行禁整读；工具输出超 20 行只留结论与一两行关键值；改文件走差异提交；同一文件二次读取带 offset 或 limit；检索上限 3 次不循环；报告 50 行内；超 3000 字材料交子代理回收摘要。用户明确要求完整版或逐字时豁免。细则见 `~/.workbuddy/skills/token-discipline/SKILL.md`。
```

### A2 工作区 AGENTS.md

路径：`D:\DateStorage\技能安装\.workbuddy\AGENTS.md`，当前不存在，需要新建。

写入同样的那一段，标题改成 `# 省 token 纪律`。这一段只对当前工作区生效，与 A1 叠加。

### A3 接入前备份

改 A1 之前先备份一份，命名 `MEMORY-backup-<YYYYMMDD-HHMM>.md`，放同目录。回滚时用备份覆盖即可。

## C 档 会话钩子

目的。让「该触发时没触发」变成不可能。

### 第一步 拿钩子注入的文本

`python hooks/inject_directive.py --event user_prompt_submit`

输出 305 字节，约 150 个 token。事件名传 `session_start` 时只在会话开始注入一次，适合想压常驻成本的用法。

### 第二步 挂到宿主

WorkBuddy 设置文件 `~/.workbuddy/settings.json` 当前只有八组键，没有 hooks 组。所以钩子没有现成挂载点。

两条路，选一条。

- 路 A。打开设置里的 Hook 或 Automation 入口，新增一条「用户消息提交时运行外部命令」，命令填上面那行 python。宿主若没有这个入口，此路走不通。
- 路 B。不挂宿主持久钩子，改把同一段 120 字贴进 A1 的小节里。代价是它变成静态常驻，省掉一次事件调用的开销。

推荐先走路 B。钩子的意义在于确保每次注入，而 A1 已经常驻，钩子只是在宿主支持事件时再做一次加固。

## 验收

1. 跑 `python scripts/token_gate.py`，看是否 PASS 与字数是否进预算。
2. 跑 `python hooks/inject_directive.py --event user_prompt_submit | wc -c`，看是否 305 字节上下。
3. 对照跑两轮同类任务，一轮带清单一轮不带，比工具输出行数与回复总字数。
4. 抽检三项。有没有回显工具原文、有没有整文件读取、有没有重复读同一个文件。任一不为零就整改。

## 回滚

删掉技能目录 `~/.workbuddy/skills/token-discipline`，把 A1 的备份盖回去，A2 文件删除。三步即可还原到当前状态。
