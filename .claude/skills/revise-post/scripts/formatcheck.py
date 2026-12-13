#!/usr/bin/env python3
"""포스트 형식 점검기. 기준은 .claude/plan/post-revision.md 2절.

사용:
  python formatcheck.py check [--detail]   어긋남을 센다 (파일을 고치지 않는다)
  python formatcheck.py fix                기계적으로 고칠 수 있는 것만 고친다

점검하는 것 (한국어판 `ko`, 영문판 `en`):
  caption   캡션 `_그림N. …_` / `_Fig N. …_` 은 마침표로 끝난다 (출처 괄호로 끝나는 것은 통과)
  figref    영문판의 그림 참조는 캡션·본문 모두 `Fig N` / `Figs N and M` (`Figure N`, `Fig. N` 은 안 쓴다. 2026-12-12)
  unit      숫자와 단위 사이를 띄운다 (1540 nm, 35 %)
  heading   한국어 소제목(##, ###)은 물음표로 끝나지 않는다 (영문은 해당 없음)
  closing   맺음 절은 `## 정리` / `## Summary` 하나. `정리 및 다음 편 예고`, 따로 선 `다음 편` 절은 안 쓴다
  title     제목은 `시리즈 N편 — 질문 하나`. 질문 뒤에 `: 덧붙임`을 달지 않는다
  refs      마지막 절은 `참고자료` / `References`
  pair      한·영 짝 파일, front matter의 page_id·description

제외: start-blog(소개글), mac-windows-ssh-setup, synergy-mac-windows-setup(절차 글).
코드 블록, 인라인 코드, 수식, HTML 태그, 링크 주소는 건드리지 않는다.
"""
import argparse
import glob
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
EXCLUDE = {"start-blog", "mac-windows-ssh-setup", "synergy-mac-windows-setup"}
UNITS = r"nm|µm|μm|mm|cm|km|pm|eV|keV|MeV|GeV|kV|mV|Hz|kHz|MHz|GHz|THz|ms|µs|μs|ns|ps|fs|mW|kW|Å"
PCT_SPACED = True  # 35 % (기준안). False 면 35% 로 붙인다 (fix --percent attached)
UNIT_RE = re.compile(r"(?<![A-Za-z])(\d+(?:\.\d+)?)(" + UNITS + r"|%)(?![A-Za-z])")
UNIT_AFTER_MATH = re.compile(r"^(" + UNITS + r"|%)(?![A-Za-z])")
PCT_JOIN_RE = re.compile(r"(?<![A-Za-z])(\d+(?:\.\d+)?) %")

SEG = re.compile(
    r"(?P<fence>^```.*?^```[^\n]*$)"
    r"|(?P<icode>`[^`\n]+`)"
    r"|(?P<dmath>\$\$.*?\$\$)"
    r"|(?P<imath>(?<![\\$])\$(?!\$)[^$\n]+?(?<![\\$])\$(?!\$))"
    r"|(?P<tag><[^>\n]+>)"
    r"|(?P<link>\]\((?:[^()\n]|\([^()\n]*\))*\))"
    r"|(?P<liquid>\{%.*?%\}|\{\{.*?\}\})",
    re.S | re.M,
)


def posts():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "_posts", "*.md"))):
        name = os.path.basename(f)
        lang = "en" if name.endswith("-en.md") else "ko"
        slug = name[11:-6] if lang == "en" else name[11:-3]
        if slug in EXCLUDE:
            continue
        out.append((f, slug, lang))
    return out


def read(f):
    raw = open(f, encoding="utf-8", newline="").read()
    crlf = "\r\n" in raw
    return raw.replace("\r\n", "\n"), crlf


def write(f, text, crlf):
    open(f, "w", encoding="utf-8", newline="").write(text.replace("\n", "\r\n") if crlf else text)


def split_fm(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return (text[: m.end()], text[m.end():]) if m else ("", text)


def pieces(text):
    """(종류, 문자열) 조각으로 쪼갠다. 종류가 text 인 것만 고쳐 쓴다."""
    pos, out = 0, []
    for m in SEG.finditer(text):
        if m.start() > pos:
            out.append(("text", text[pos:m.start()]))
        out.append((m.lastgroup, m.group()))
        pos = m.end()
    if pos < len(text):
        out.append(("text", text[pos:]))
    return out


def fix_units(text):
    """숫자와 단위 사이를 띄운다. 코드·수식·태그·링크 주소 안은 건드리지 않는다."""
    ps = pieces(text)
    res = []
    for i, (k, s) in enumerate(ps):
        if k == "text":
            if not PCT_SPACED:
                s = PCT_JOIN_RE.sub(r"\1%", s)
            s = UNIT_RE.sub(lambda m: m.group(0) if (m.group(2) == "%" and not PCT_SPACED) else f"{m.group(1)} {m.group(2)}", s)
            # 수식 바로 뒤의 단위: $d_0=1540$nm → $d_0=1540$ nm
            if i > 0 and ps[i - 1][0] in ("imath", "dmath"):
                prev = ps[i - 1][1].rstrip("$")
                m2 = UNIT_AFTER_MATH.match(s)
                if re.search(r"\d$", prev) and m2 and not (m2.group(1) == "%" and not PCT_SPACED):
                    s = " " + s
        res.append(s)
    return "".join(res)


def count_units(text):
    n = 0
    ps = pieces(text)
    for i, (k, s) in enumerate(ps):
        if k == "text":
            n += len(UNIT_RE.findall(s))
            if i > 0 and ps[i - 1][0] in ("imath", "dmath"):
                prev = ps[i - 1][1].rstrip("$")
                if re.search(r"\d$", prev) and UNIT_AFTER_MATH.match(s):
                    n += 1
    return n


CAP = re.compile(r"^_((?:그림|Fig)\s?\d+[.:].*?)_$")


def caption_issue(line):
    m = CAP.match(line)
    if not m:
        return None
    body = m.group(1).rstrip()
    if body.endswith("."):
        return None
    if body.endswith(")") and re.search(r"(출처|Source|source|사진|Photo)[:：]|creativecommons", body):
        return None  # 출처를 괄호로 달고 끝나는 캡션은 마침표를 더하지 않는다
    return body[-24:]


FIGREF = re.compile(r"\b(?:Figure(s?)|Fig(s?)\.)(?=\s?\d)")


def fix_figrefs(text):
    """영문판의 `Figure N`, `Fig. N` 을 `Fig N` 으로. 코드·수식·태그·링크 주소 안은 건드리지 않는다."""
    return "".join(
        FIGREF.sub(lambda m: "Figs" if (m.group(1) or m.group(2)) else "Fig", s) if k == "text" else s
        for k, s in pieces(text)
    )


def count_figrefs(text):
    return sum(len(FIGREF.findall(s)) for k, s in pieces(text) if k == "text")


HEAD = re.compile(r"^(#{2,3}) (.*)$")


def fix_body(text, lang):
    lines = text.split("\n")
    out = []
    in_fence = False
    for line in lines:
        if line.startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue
        m = HEAD.match(line)
        if m and lang == "ko" and m.group(2).rstrip().endswith("?"):
            line = f"{m.group(1)} {m.group(2).rstrip().rstrip('?').rstrip()}"
        elif CAP.match(line) and caption_issue(line) is not None:
            line = "_" + CAP.match(line).group(1).rstrip() + "._"
        out.append(line)
    return "\n".join(out)


def closing_issues(body, lang):
    heads = [(m.start(), m.group(1)) for m in re.finditer(r"^## (.*)$", body, re.M)]
    names = [h for _, h in heads]
    want = "정리" if lang == "ko" else "Summary"
    iss = []
    if want not in names:
        iss.append("`## %s` 없음" % want)
    bad = [h for h in names if re.search(r"(정리|Summary|Conclusion|결론|마무리)", h) and h != want]
    iss += ["변형 `## %s`" % h for h in bad]
    nxt = [h for h in names if re.fullmatch(r"(다음 편( 예고)?|Next( [Pp]ost)?|Next|Coming [Nn]ext|What comes next)", h)]
    iss += ["따로 선 `## %s`" % h for h in nxt]
    if names and not re.fullmatch(r"(참고자료|References)", names[-1]):
        iss.append("마지막 절이 참고자료가 아님: `%s`" % names[-1])
    return iss


def check(detail):
    rules = {k: [] for k in ("caption", "figref", "unit", "heading", "closing", "title", "pair")}
    for f, slug, lang in posts():
        text, _ = read(f)
        fm, body = split_fm(text)
        tag = f"{slug}[{lang}]"
        for ln in body.split("\n"):
            r = caption_issue(ln)
            if r:
                rules["caption"].append(f"{tag}  …{r}")
        if lang == "en":
            n = count_figrefs(body)
            if n:
                rules["figref"].append(f"{tag}  {n}곳")
        n = count_units(body)
        if n:
            rules["unit"].append(f"{tag}  {n}곳")
        if lang == "ko":
            for ln in body.split("\n"):
                m = HEAD.match(ln)
                if m and m.group(2).rstrip().endswith("?"):
                    rules["heading"].append(f"{tag}  {ln[:50]}")
            t = re.search(r'^title:\s*"?(.*?)"?\s*$', fm, re.M)
            if t and re.search(r" — .*: ", t.group(1)):
                rules["title"].append(f"{tag}  {t.group(1)}")
        for c in closing_issues(body, lang):
            rules["closing"].append(f"{tag}  {c}")
        if "page_id:" not in fm or "description:" not in fm:
            rules["pair"].append(f"{tag}  page_id/description 없음")
        other = f[:-6] + ".md" if lang == "en" else f[:-3] + "-en.md"
        if not os.path.exists(other):
            rules["pair"].append(f"{tag}  짝 파일 없음")
    total = 0
    for k, v in rules.items():
        total += len(v)
        files = sorted({x.split("  ")[0] for x in v})
        print(f"{k:8} {len(v):4}건 / {len(files)}파일")
        if detail:
            for x in v:
                print("   ", x)
    print(f"합계 {total}건")
    return total


def fix():
    changed = 0
    for f, slug, lang in posts():
        text, crlf = read(f)
        fm, body = split_fm(text)
        new = fix_body(fix_figrefs(body) if lang == "en" else body, lang)
        new = fix_units(new)
        if lang == "ko":
            new = re.sub(r"^## (?:\d+\. )?(?:정리 및 다음 편 예고|정리와 한계|정리: .*)$", "## 정리", new, flags=re.M)
            # 시리즈 회고 절은 정리 절이 따로 없을 때만 정리로 바꾼다(2026-12-10 예외 결정)
            if not re.search(r"^## 정리$", new, flags=re.M):
                new = re.sub(r"^## (?:\d+\. )?시리즈를 닫으며$", "## 정리", new, flags=re.M)
            new = re.sub(r"^## (?:다음 편 예고|다음 편)\n\n", "", new, flags=re.M)
        else:
            new = re.sub(r"^## (?:\d+\. )?(?:Summary and what comes next|Summary and Next Part|Summary and limitations|Summary: .*)$",
                         "## Summary", new, flags=re.M)
            if not re.search(r"^## Summary$", new, flags=re.M):
                new = re.sub(r"^## (?:\d+\. )?Closing the series$", "## Summary", new, flags=re.M)
            new = re.sub(r"^## (?:Next [Pp]ost|Next)\n\n", "", new, flags=re.M)
        fm2 = fm
        for key in ("description", "title"):
            fm2 = re.sub(rf"^({key}:.*)$", lambda m: fix_units(m.group(1)), fm2, flags=re.M)
        if fm2 + new != text:
            write(f, fm2 + new, crlf)
            changed += 1
    print(f"{changed}파일을 고쳤다")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["check", "fix"])
    ap.add_argument("--detail", action="store_true")
    ap.add_argument("--percent", choices=["spaced", "attached"], default="spaced")
    a = ap.parse_args()
    PCT_SPACED = a.percent == "spaced"
    if a.mode == "check":
        sys.exit(1 if check(a.detail) else 0)
    fix()
