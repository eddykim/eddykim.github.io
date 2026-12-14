"""14편이 쓰는 공개 데이터를 PTY14_DATA(기본 data/)에 받는다. 데이터는 이 폴더에 싣지 않는다.

  Brain_smoothBeam_poly_bin8.hdf5
      M. Du, L. Loetgering, figshare, DOI 10.6084/m9.figshare.19107068.v1, PtyLab 의 예제 데이터
      (기록의 라이선스 칸이 비어 있어 다시 나눠 주지 않는다).
      뇌 조직 절편, 890 장(182²), 일곱 파장 709.0–851.3 nm 가 한 패턴에 더해진 측정, 파일의 z 26.5 mm.

내려받기 주소는 figshare API 에서 그때그때 묻고, MD5 로 확인한다.
"""
import hashlib
import json
import os
import urllib.request

from common14 import BRAIN, DATA

ARTICLE, NAME, DIGEST = 19107068, "Brain_smoothBeam_poly_bin8.hdf5", "5fc65926451bdfcd4ed9b8be944896fe"


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    if not os.path.exists(BRAIN):
        with urllib.request.urlopen(f"https://api.figshare.com/v2/articles/{ARTICLE}") as r:
            files = json.load(r)["files"]
        url = next(f["download_url"] for f in files if f["name"] == NAME)
        print("받는 중:", NAME, url)
        urllib.request.urlretrieve(url, BRAIN)
    print(NAME, "MD5", "일치" if md5(BRAIN) == DIGEST else "다름")
