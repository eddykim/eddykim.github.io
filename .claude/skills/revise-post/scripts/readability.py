"""한국어 포스트의 읽기 지표를 잰다 (3단계 어투·가독성 교정의 전/후 비교용).
사용: python readability.py <파일>... [--rev <git 리비전>]
  --rev 를 주면 그 리비전의 같은 파일도 재서 나란히 보인다 (예: --rev HEAD).
잰 것: 본문 글자수, 문장 수, 문장 평균 길이, 80자 이상 문장 수,
       되풀이 연결구(~인 셈이다, 눈여겨볼, 짚고 넘어갈 등) 수, 굵은 글씨 수, 본문 줄표 수.
본문만 잰다: front matter, 코드 블록, 표시 수식, 그림·캡션 줄, 소제목, 표 줄, 참고자료 절은 뺀다.
인라인 수식은 글자 하나로 센다."""
import re, subprocess, sys

FILLERS = ["인 셈이다", "는 셈이다", "눈여겨볼", "짚고 넘어갈", "식의 생김새", "주목할 점은", "흥미로운 점은"]


def body_text(text):
    text = text.replace("\r\n", "\n")
    if text.startswith("---"):
        text = text.split("---", 2)[2]
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$", "X", text, flags=re.S)
    text = re.split(r"\n## (?:참고자료|References)", text)[0]
    keep = []
    for ln in text.split("\n"):
        s = ln.strip()
        if not s or s.startswith(("#", "|", "<", "_그림", "_표", "![", "{%", ">")):
            continue
        keep.append(s)
    t = "\n".join(keep)
    t = re.sub(r"\$[^$\n]+\$", "X", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    return t


def measure(text):
    raw = text.replace("\r\n", "\n")
    body_all = raw.split("---", 2)[2] if raw.startswith("---") else raw
    prose = re.sub(r"```.*?```", "", body_all, flags=re.S)
    t = body_text(text)
    sents = [s.strip() for s in re.split(r"(?<=[.?!])\s+|\n", t) if len(s.strip()) > 1]
    lens = [len(s) for s in sents]
    return {
        "글자": len(re.sub(r"\s", "", t)),
        "문장": len(sents),
        "평균": round(sum(lens) / max(len(lens), 1), 1),
        "80자+": sum(1 for x in lens if x >= 80),
        "연결구": sum(prose.count(f) for f in FILLERS),
        "굵게": len(re.findall(r"\*\*[^*\n]+\*\*", prose)),
        "줄표": sum(ln.count("—") for ln in prose.split("\n") if not ln.startswith(("#", "title:"))),
    }


def main():
    args = sys.argv[1:]
    rev = None
    if "--rev" in args:
        i = args.index("--rev"); rev = args[i + 1]; del args[i:i + 2]
    keys = ["글자", "문장", "평균", "80자+", "연결구", "굵게", "줄표"]
    print("파일".ljust(48), *[k.rjust(12) for k in keys])
    for f in args:
        new = measure(open(f, encoding="utf-8").read())
        if rev:
            old_txt = subprocess.run(["git", "show", f"{rev}:{f.replace(chr(92), '/')}"],
                                     capture_output=True).stdout.decode("utf-8")
            old = measure(old_txt)
            row = [f"{old[k]}→{new[k]}".rjust(12) for k in keys]
        else:
            row = [str(new[k]).rjust(12) for k in keys]
        print(f.split("/")[-1][:48].ljust(48), *row)


if __name__ == "__main__":
    main()
