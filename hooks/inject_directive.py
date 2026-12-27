# -*- coding: utf-8 -*-
"""C 档钩子。向会话注入 120 字省 token 指令。

宿主钩子接入方式见 references/setup.md 第二节。
本脚本只负责读入与输出，不修改任何文件。

用法（宿主按提交消息事件调用）
    python inject_directive.py --event user_prompt_submit
    python inject_directive.py --event session_start
"""
import argparse
import sys

DIRECTIVE = (
    "每条消息先过七条：先定位后读取（文件超 200 行禁整读）；"
    "不回显超 20 行的工具输出；改文件走差异提交；同一文件二读带 offset 或 limit；"
    "检索不超 3 次；报告 50 行内；超 3000 字材料交子代理只收摘要。"
    "用户要求完整版时豁免。"
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--event", default="user_prompt_submit")
    args = ap.parse_args()

    # session_start 注入一次即可，其余事件每次注入。
    if args.event in ("user_prompt_submit", "userMessage", "message"):
        sys.stdout.write(DIRECTIVE + "\n")
        return 0

    if args.event in ("session_start", "sessionStart"):
        sys.stdout.write(DIRECTIVE + "\n")
        return 0

    sys.stdout.write(DIRECTIVE + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
