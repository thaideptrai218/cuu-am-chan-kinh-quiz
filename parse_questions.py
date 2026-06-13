# -*- coding: utf-8 -*-
"""Parse the Marx philosophy question bank markdown into clean JSON.

Source format quirks (docx->md conversion):
- 3 chapters ("CHƯƠNG I/II/III"), question numbering resets each chapter.
- Question lines: optional leading spaces, optional '*', "Câu N\\."
- Options: single-column (1. / 2. / 3. / 4.) OR two-column tab-separated
  (e.g. "1. X\t*c. Y*" where left=1/2 -> a/b, right=c/d -> 3/4).
- Correct answer wrapped in markdown italics '*...*'.
- Stems and option text may wrap across blank-separated lines; stray word-wrap
  fragments may appear. We collect + validate (exactly 4 opts, 1 correct).
"""
import json
import re
import sys

SRC = r"C:\Users\pgb31\Downloads\Cửu âm chân kinh. 350 câu Trh Mác.docx.md"
OUT = r"C:\Users\pgb31\cuu-am-chan-kinh-quiz\questions.json"

LABEL_MAP = {"1": 1, "2": 2, "3": 3, "4": 4, "a": 1, "b": 2, "c": 3, "d": 4}

# Manual fixes for questions the source mangled (dup labels, lost tabs/dots,
# stray "5." option, or correct answer not italicized). Keyed by (roman, num).
PATCHES = {
    ("I", 46): {"options": ["Định luật bảo toàn và chuyển hoá năng lượng.",
                             "Học thuyết tế bào.", "Phát hiện ra điện tử.",
                             "Tìm ra tia X."], "answer": 2},
    ("I", 65): {"options": ["Vận động", "Đứng im", "Không gian", "Thời gian"],
                "answer": 3},
    ("II", 10): {"answer": 0},
    ("II", 94): {"answer": 0},
    ("II", 146): {"options": ["Sản xuất vật chất.",
                              "Quan sát và thực nghiệm khoa học",
                              "Chính trị xã hội", "Cả a, b và c"], "answer": 3},
    ("III", 16): {"options": ["Vật chất - kỹ thuật", "Tinh thần", "Kinh tế",
                              "Vật chất và kinh tế"], "answer": 0},
    ("III", 84): {"options": ["Ở từng giai đoạn lịch sử nhất định.",
                              "Cộng sản nguyên thuỷ, chiếm hữu nô lệ, phong kiến, "
                              "tư bản chủ nghĩa và xã hội chủ nghĩa.",
                              "Có giai cấp đối kháng nhau.",
                              "Cả a, b và c đều đúng."], "answer": 0},
    ("III", 95): {"options": ["Khi có lãnh tụ kiệt xuất lãnh đạo.",
                              "Khi tình thế và thời cơ cách mạng xuất hiện đầy đủ.",
                              "Khi xuất hiện điều kiện khách quan và sự chín muồi "
                              "của nhân tố chủ quan.",
                              "Khi nhân tố chủ quan chín muồi, lãnh tụ kiệt xuất "
                              "xuất hiện."], "answer": 2},
}

# A question line, capturing the number and the stem remainder on same line.
RE_QUESTION = re.compile(r"^\s*\*?\s*Câu\s+(\d+)\s*\\?\.\s*\*?\s*(.*)$")
RE_CHAPTER = re.compile(r"^\s*#?\s*CHƯƠNG\s+([IVX]+)\s*:\s*(.*)$", re.IGNORECASE)
# An option marker inside a cell: label + . or )
RE_OPT = re.compile(r"^\s*\*?\s*([1-4abcd])\s*[\.\)]\s*(.*)$")


def clean(text):
    """Strip markdown escapes/italics and collapse whitespace."""
    text = text.replace("\\-", "-").replace("\\)", ")").replace("\\.", ".")
    text = text.replace("\\(", "(").replace("\\“", "“").replace("\\”", "”")
    text = text.replace("*", "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def parse_block(num, stem_first, body_lines):
    """Parse one question block into dict or return (None, reason)."""
    stem_parts = [stem_first.strip()] if stem_first.strip() else []
    options = {}  # label_int -> {"text": [...], "correct": bool}
    order = []
    last_label = None
    seen_opt = False

    for raw in body_lines:
        line = raw.rstrip("\n")
        if not line.strip():
            continue
        # split into cells by tab for two-column rows
        cells = [c for c in line.split("\t") if c.strip()]
        matched_any = False
        for cell in cells:
            m = RE_OPT.match(cell)
            if m and m.group(1) in LABEL_MAP:
                label = LABEL_MAP[m.group(1)]
                rest = m.group(2)
                correct = "*" in cell  # italic marker present in this cell
                if label not in options:
                    options[label] = {"text": [rest], "correct": correct}
                    order.append(label)
                else:
                    # duplicate label (format error) -> keep first, ignore dup
                    pass
                last_label = label
                matched_any = True
                seen_opt = True
        if matched_any:
            continue
        # Non-marker line: stem continuation (before opts) or option continuation
        if not seen_opt:
            stem_parts.append(line.strip())
        elif last_label is not None:
            # word-wrap continuation of the last option
            options[last_label]["text"].append(line.strip())
            if "*" in line:
                options[last_label]["correct"] = True

    stem = clean(" ".join(stem_parts))
    opts = []
    correct_index = -1
    correct_count = 0
    for label in sorted(options.keys()):
        o = options[label]
        opts.append(clean(" ".join(o["text"])))
        if o["correct"]:
            correct_index = len(opts) - 1
            correct_count += 1
    return stem, opts, correct_index, correct_count


def main():
    with open(SRC, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # Find chapter boundaries
    chapters = []  # (start_line, roman, title)
    for i, ln in enumerate(lines):
        m = RE_CHAPTER.match(ln)
        if m:
            chapters.append((i, m.group(1).upper(), clean(m.group(2))))
    chapters.append((len(lines), None, None))

    questions = []
    gid = 0
    problems = []
    for c in range(len(chapters) - 1):
        c_start, roman, title = chapters[c]
        c_end = chapters[c + 1][0]
        chap_label = f"Chương {roman}: {title}" if roman else "Khác"

        # locate question starts within chapter
        qstarts = []
        for i in range(c_start + 1, c_end):
            m = RE_QUESTION.match(lines[i])
            if m:
                qstarts.append((i, int(m.group(1)), m.group(2)))
        qstarts.append((c_end, None, None))

        for q in range(len(qstarts) - 1):
            i, num, stem_first = qstarts[q]
            nexti = qstarts[q + 1][0]
            body = lines[i + 1:nexti]
            stem, opts, ci, cc = parse_block(num, stem_first, body)
            # apply manual patch if any
            patch = PATCHES.get((roman, num))
            if patch:
                opts = patch.get("options", opts)
                ci = patch.get("answer", ci)
                cc = 1
            gid += 1
            questions.append({
                "id": gid,
                "chapter": chap_label,
                "chapterNum": roman,
                "num": num,
                "stem": stem,
                "options": opts,
                "answer": ci,
            })
            if len(opts) != 4 or ci < 0 or cc != 1:
                problems.append((gid, chap_label, num, len(opts), ci, stem[:50]))

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(questions, f, ensure_ascii=False, indent=1)

    # per-chapter counts
    counts = {}
    for q in questions:
        counts[q["chapter"]] = counts.get(q["chapter"], 0) + 1

    report = []
    report.append(f"Total questions parsed: {len(questions)}")
    for ch, n in counts.items():
        report.append(f"  {ch}: {n}")
    report.append(f"Problem questions (opts!=4 or no answer): {len(problems)}")
    for p in problems:
        report.append("  id=%d | %s | Câu %s | opts=%d ans=%d | %s" % p)
    with open(r"C:\Users\pgb31\cuu-am-chan-kinh-quiz\parse_report.txt",
              "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("\n".join(report))


if __name__ == "__main__":
    main()
