"""Gom các lần ghi hoa nở đã được chủ kho duyệt vào du-lieu/ghi-tan-noi.csv.

Chủ kho duyệt bằng cách gắn nhãn "da-duyet" cho issue. Người gửi không tự gắn nhãn được.
Trong GitHub Actions: GITHUB_REPOSITORY và GITHUB_TOKEN có sẵn.
"""
import csv, json, os, re, urllib.request
from datetime import date

GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
HOA = {'Hoa ban': 'ban', 'Hoa sưa': 'sua', 'Hoa gạo': 'gao', 'Loa kèn': 'loaken', 'Bằng lăng': 'banglang'}
MUC = ('Mới nở vài cây', 'Nở nhiều', 'Đang tàn')
COT = ['so', 'hoa', 'ngay', 'pho', 'muc']


def doc_phieu(so, chu, hom_nay):
    """Một phiếu thành một dòng, hoặc None nếu thiếu hay sai. Chữ người lạ gõ: chỉ nhận đúng dạng."""
    o = {}
    for ten, gt in re.findall(r'^### (.+?)\s*\n+(.*?)(?=^### |\Z)', (chu or '').replace('\r', ''), re.S | re.M):
        o.setdefault(ten.strip(), gt.strip())
    m = re.fullmatch(r'(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})', o.get('Ngày bạn thấy', ''))
    hoa, muc = HOA.get(o.get('Loài hoa')), o.get('Hoa nở đến đâu')
    if not (m and hoa and muc in MUC): return None
    try: ngay = date(int(m[3]), int(m[2]), int(m[1]))
    except ValueError: return None
    if not date(2010, 1, 1) <= ngay <= hom_nay: return None
    pho = re.sub(r'[^\w\s,.\-/]', '', o.get('Phố hoặc công viên', '')).strip(' -.,/')
    return {'so': so, 'hoa': hoa, 'ngay': ngay.isoformat(), 'pho': re.sub(r'\s+', ' ', pho)[:80], 'muc': muc}


def tai():
    kho, khoa, trang, ra = os.environ['GITHUB_REPOSITORY'], os.environ['GITHUB_TOKEN'], 1, []
    while True:
        y = urllib.request.Request(f'https://api.github.com/repos/{kho}/issues?labels=da-duyet&state=all&per_page=100&page={trang}',
                                   headers={'Authorization': f'Bearer {khoa}', 'Accept': 'application/vnd.github+json'})
        with urllib.request.urlopen(y, timeout=60) as r: ds = json.load(r)
        ra += [i for i in ds if 'pull_request' not in i]
        if len(ds) < 100: return ra
        trang += 1


def main():
    ds, bo = [], []
    for i in tai():
        p = doc_phieu(i['number'], i['body'], date.today())
        ds.append(p) if p else bo.append(i['number'])
    with open(os.path.join(GOC, 'du-lieu', 'ghi-tan-noi.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, COT); w.writeheader(); w.writerows(sorted(ds, key=lambda p: (p['ngay'], p['so'])))
    print(len(ds), 'lần ghi đã duyệt;', 'không đọc được:', bo or 'không có')


if __name__ == '__main__':
    main()
