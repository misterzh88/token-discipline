# -*- coding: utf-8 -*-
"""token-discipline 自检脚本。

用途
1. 校验 SKILL.md 头部与字数预算。
2. 校验 references/rules.md 与规则条数一致。
3. 输出常驻成本估算，供方案审核时引用。

用法
    python token_gate.py
    python token_gate.py --verify

零依赖，只用标准库。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

SKILL_MD = os.path.join(ROOT, "SKILL.md")
RULES_MD = os.path.join(ROOT, "references", "rules.md")

# 预算。清单正文压到 900 字以内，超出即判不合格。
BODY_BUDGET = 900
RULE_COUNT = 7
CN_CHAR = re.compile(r"[\u4e00-\u9fff]")
LATIN_WORD = re.compile(r"[A-Za-z0-9_]+")


def load(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def split_front(text):
    if not text.startswith("---"):
        return "", text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return "", text
    return parts[1], parts[2]


def count_rules(text):
    # 规则 1 到 7 用「数字. **」开头
    body = text.split("## 七条硬规则", 1)
    if len(body) < 2:
        return 0
    seg = body[1].split("## 触发时机", 1)[0]
    return len(re.findall(r"^\d+\.\s+\*\*", seg, re.M))


def estimate_tokens(text):
    # 粗估。中文按字计，英文数字按词计，乘 1.3 对齐 BPE 常见比例。
    cn = len(CN_CHAR.findall(text))
    en = len(LATIN_WORD.findall(text))
    return int((cn + en) * 1.3)


def main():
    problems = []

    if not os.path.exists(SKILL_MD):
        print("FAIL 找不到 SKILL.md")
        return 1

    text = load(SKILL_MD)
    front, body = split_front(text)

    if not front.strip():
        problems.append("缺 YAML frontmatter")
    for key in ("name:", "description:"):
        if key not in front:
            problems.append("frontmatter 缺字段 " + key)

    body_chars = len(body.strip())
    if body_chars > BODY_BUDGET:
        problems.append("正文 %d 字超出预算 %d" % (body_chars, BODY_BUDGET))

    n = count_rules(text)
    if n != RULE_COUNT:
        problems.append("规则条数 %d，应为 %d" % (n, RULE_COUNT))

    if not os.path.exists(RULES_MD):
        problems.append("缺 references/rules.md")
    else:
        rules_text = load(RULES_MD)
        for i in range(1, RULE_COUNT + 1):
            if ("## 规则 %d" % i) not in rules_text:
                problems.append("rules.md 缺规则 %d 的详解" % i)

    print("文件", SKILL_MD)
    print("正文", body_chars, "字，预算", BODY_BUDGET)
    print("frontmatter 约", estimate_tokens(front), "token")
    print("正文约", estimate_tokens(body), "token")
    print("规则条数", n)

    if problems:
        for p in problems:
            print("FAIL", p)
        return 1

    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
