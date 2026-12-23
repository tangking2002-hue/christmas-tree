#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把朋友昵称与祝福语写入圣诞树模板，生成一个可以直接打开的单文件 index.html。

示例：
    python build_page.py --name "小满" \
        --message "谢谢你陪我把平凡的日子过得这么有趣。" \
        --message "希望新的一年，你有越来越多值得开心的小事，" \
        --message "也有一直做自己的勇气。" \
        --message "明年也一起玩吧！" \
        --out ./index.html

说明：
- `--message` 可以重复，也可以一次传多段（每段是一个参数）；一段里含换行会自动拆成多段。
- 也可以用 `--message-file wishes.txt`：每行一段，空行忽略。
- 最后一段祝福语会自动用香槟金强调；建议 2–5 段、每段不超过 40 个汉字。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

START_MARK = "/* CHRISTMAS_CONFIG_START */"
END_MARK = "/* CHRISTMAS_CONFIG_END */"

DEFAULT_NAME = "亲爱的朋友"
DEFAULT_TITLE_EN = "Merry Christmas"
DEFAULT_TITLE_CN = "圣诞快乐！"
DEFAULT_SIGN = "—— 你的好朋友"
DEFAULT_MESSAGES = [
    "谢谢你陪我把平凡的日子过得这么有趣。",
    "希望新的一年，你有越来越多值得开心的小事，",
    "也有一直做自己的勇气。",
    "明年也一起玩吧！",
]

MAX_NAME_LEN = 32
MAX_LINE_LEN = 160
MAX_MESSAGES = 8

HERE = Path(__file__).resolve().parent
DEFAULT_TEMPLATE = HERE.parent / "assets" / "index.template.html"


def fail(message: str) -> "NoReturn":  # type: ignore[name-defined]
    print(f"错误：{message}", file=sys.stderr)
    raise SystemExit(2)


def clean_single_line(value: str, field: str, max_len: int | None = None) -> str:
    text = re.sub(r"\s+", " ", str(value)).strip()
    if max_len is not None and len(text) > max_len:
        fail(f"{field} 太长（{len(text)} 字，上限 {max_len} 字），请精简后再试。")
    return text


def collect_messages(message_args, message_file) -> list[str]:
    raw_lines: list[str] = []
    if message_file:
        path = Path(message_file).expanduser()
        if not path.is_file():
            fail(f"找不到祝福语文件：{path}")
        raw_lines.extend(path.read_text(encoding="utf-8-sig").splitlines())
    for value in message_args or []:
        raw_lines.extend(str(value).splitlines())

    lines: list[str] = []
    for line in raw_lines:
        text = re.sub(r"[ \t\u3000]+", " ", line).strip()
        if not text:
            continue
        if len(text) > MAX_LINE_LEN:
            fail(
                f"第 {len(lines) + 1} 段祝福语有 {len(text)} 字，超过 {MAX_LINE_LEN} 字上限；"
                "请拆成更短的几段，阅读效果会更好。"
            )
        lines.append(text)

    if len(lines) > MAX_MESSAGES:
        fail(f"祝福语最多 {MAX_MESSAGES} 段，目前有 {len(lines)} 段，请合并或删减。")
    return lines


def js_literal(payload: dict) -> str:
    """序列化成可安全嵌入 <script> 的 JS 字面量。"""
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    text = text.replace("</", "<\\/")
    text = text.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return text.replace("\n", "\n  ")


def build(args) -> Path:
    template_path = Path(args.template).expanduser() if args.template else DEFAULT_TEMPLATE
    if not template_path.is_file():
        fail(f"找不到模板文件：{template_path}")
    template = template_path.read_text(encoding="utf-8")
    if START_MARK not in template or END_MARK not in template:
        fail("模板缺少 CHRISTMAS_CONFIG_START / END 标记，无法写入祝福语。")

    name = clean_single_line(args.name, "朋友昵称", MAX_NAME_LEN) if args.name is not None else DEFAULT_NAME
    if not name:
        fail("朋友昵称不能为空。")

    title_en = clean_single_line(args.title_en, "英文标题", 40) if args.title_en is not None else DEFAULT_TITLE_EN
    title_cn = clean_single_line(args.title_cn, "中文标题", 24) if args.title_cn is not None else DEFAULT_TITLE_CN
    if not (title_en or title_cn):
        fail("中英文标题不能同时为空。")

    if args.no_sign:
        sign = ""
    elif args.sign is not None:
        sign = clean_single_line(args.sign, "落款", 40)
    else:
        sign = DEFAULT_SIGN

    lines = collect_messages(args.message, args.message_file)
    if not lines:
        if args.message_file or args.message:
            fail("祝福语内容为空，请至少写一段祝福。")
        lines = list(DEFAULT_MESSAGES)

    payload = {
        "friendName": name,
        "titleEn": title_en,
        "titleCn": title_cn,
        "messageLines": lines,
        "signOff": sign,
    }

    replacement = f"{START_MARK}\n  window.CHRISTMAS_CONFIG = {js_literal(payload)};\n  {END_MARK}"
    pattern = re.compile(re.escape(START_MARK) + r".*?" + re.escape(END_MARK), re.S)
    if not pattern.search(template):
        fail("模板中的配置标记顺序不正确，无法写入祝福语。")
    html = pattern.sub(lambda _m: replacement, template, count=1)

    out_path = Path(args.out).expanduser()
    if not out_path.is_absolute():
        out_path = Path.cwd() / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)

    if len(html) < 100_000 or "three.module.js" not in html:
        fail("生成的 HTML 看起来不完整，请检查模板文件是否损坏。")

    print(f"已生成：{out_path}")
    print(f"  收件人：{name}")
    print(f"  祝福语：{len(lines)} 段（最后一段会自动用香槟金强调）")
    print(f"  标题：{title_en} / {title_cn}")
    print(f"  文件大小：{out_path.stat().st_size} 字节")
    return out_path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="把朋友昵称与祝福语写入圣诞树模板，生成可独立运行的 index.html。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例：\n"
            "  python build_page.py --name 小满 --message \"谢谢你陪我走过这一年。\" \"明年也一起玩吧！\" --out index.html\n"
            "  python build_page.py --name 小满 --message-file wishes.txt --out ./圣诞礼物/index.html\n"
            "  python build_page.py --name 小满 --message \"新年快乐！\" --sign \"—— 你的老朋友\" --title-cn \"圣诞快乐！\"\n"
        ),
    )
    parser.add_argument("--name", "-n", help="朋友昵称，显示在信纸顶部 TO · 后面（默认：亲爱的朋友）")
    parser.add_argument(
        "--message", "-m", action="extend", nargs="+", metavar="TEXT",
        help="祝福语；可重复多次，每次可传多段；每段一段文字，最后一段会变成香槟金",
    )
    parser.add_argument("--message-file", metavar="FILE", help="祝福语文本文件，每行一段（UTF-8），空行忽略")
    parser.add_argument("--title-en", help="英文标题（默认：Merry Christmas）")
    parser.add_argument("--title-cn", help="中文标题（默认：圣诞快乐！）")
    parser.add_argument(
        "--sign", nargs="?", const="", metavar="TEXT",
        help="落款（默认：—— 你的好朋友；传空字符串或不传值则不显示落款）",
    )
    parser.add_argument("--no-sign", action="store_true", help="不显示落款（等价于 --sign \"\"）")
    parser.add_argument("--out", "-o", default="index.html", help="输出的 HTML 文件路径（默认：当前目录/index.html）")
    parser.add_argument("--template", help="自定义模板路径（一般不需要传）")
    return parser.parse_args(argv)


def main():
    args = parse_args()
    build(args)


if __name__ == "__main__":
    main()