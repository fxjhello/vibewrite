import os
import re
import sys


def _find_chapter_title_matches(text):
    """章节标题行定位；规则须与 summarize.py 内同名函数保持一致。"""
    _indent = r"[ \t\u3000]*"
    md_only = re.compile(
        rf"(^{_indent}#+\s*第[ \d零一二三四五六七八九十百千万]+[章卷回节].*$)",
        re.MULTILINE,
    )
    md_hits = list(md_only.finditer(text))
    if len(md_hits) >= 2:
        return md_hits
    pattern = re.compile(
        rf"(^{_indent}(?:"
        r"#+\s*第[ \d零一二三四五六七八九十百千万]+[章卷回节]"
        r"|第[ \d零一二三四五六七八九十百千万]+[章卷回节]"
        r"|[\d]+[、．\.](?!\d)"
        r"|Chapter\s*[\d]+"
        r"|序章|尾声|番外|前言|后记"
        r").*$)",
        re.MULTILINE,
    )
    return list(pattern.finditer(text))


def extract_chapters(filepath, start_chap, end_chap):
    if not os.path.exists(filepath):
        print(f"❌ 错误：找不到文件 {filepath}")
        return

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        print(f"❌ 读取文件失败: {e}")
        return

    matches = _find_chapter_title_matches(content)
    if not matches:
        print("⚠️ 未检测到章节标题。请检查文件格式（如「第X章」或「# 第X章」独立成行）。")
        return

    chapters = []
    for i, match in enumerate(matches):
        title = match.group(1).strip()
        start = match.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        body = content[start:end].replace(title, "", 1).strip()
        chapters.append(title + "\n" + body)

    start_idx = max(0, start_chap - 1)
    end_idx = min(len(chapters), end_chap)

    if start_idx >= len(chapters):
        print(f"⚠️ 起始章节 {start_chap} 超出总章节数 {len(chapters)}。")
        return

    extracted = chapters[start_idx:end_idx]
    text_out = "\n\n".join(extracted)

    if len(text_out) > 30000:
        text_out = text_out[:30000] + "\n\n...[内容过长已截断]..."

    print(text_out)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python3 extract_chapters.py <小说文件路径> <起始章号> <结束章号>")
        print("示例: python3 extract_chapters.py 1-边界/book.txt 1 10")
        sys.exit(1)

    filepath = sys.argv[1]
    start = int(sys.argv[2])
    end = int(sys.argv[3])
    extract_chapters(filepath, start, end)
