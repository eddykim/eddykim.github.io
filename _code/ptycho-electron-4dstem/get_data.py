"""STO 4D-STEM 데이터 내려받기와 확인.

Zenodo 7034879 (T. Friedrich, C.-P. Yu, J. Verbeeck, S. Van Aert, CC BY 4.0) 의 STO_small.h5, 118 MB.
PTY15_DATA(기본 E:/repo_ptycho/data) 에 받고 MD5 를 확인한다. 데이터는 저장소에 싣지 않는다.
"""
import hashlib, os, urllib.request
from stem_core import DATA

URL = 'https://zenodo.org/api/records/7034879/files/STO_small.h5/content'
MD5 = '5efc376394fb21fd390c5f9af4a30b81'


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


if __name__ == '__main__':
    os.makedirs(DATA, exist_ok=True)
    path = os.path.join(DATA, 'STO_small.h5')
    if not os.path.exists(path):
        print('내려받는 중:', URL)
        urllib.request.urlretrieve(URL, path)
    got = md5(path)
    print(path, got, '일치' if got == MD5 else '불일치! 기대값 ' + MD5)
