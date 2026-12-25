"""Tính cửa sổ nở và thử xem nhiệt độ có đoán ngày nở tốt hơn ngày trung bình không.

Chạy: python tools/tinh.py   (chỉ cần Python 3, không cần thư viện)
Đọc du-lieu/ngay-no.csv, du-lieu/nhiet-do.csv, du-lieu/du-bao-mua.json; ghi docs/so.json.
"""
import csv, json, os
from datetime import date, timedelta
from statistics import mean

GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
# số ngày hoa còn đẹp, theo lời báo (xem docs/index.html, phần cách tính)
KEO_DAI = {'ban': 30, 'sua': 14, 'gao': 28, 'loaken': 35, 'banglang': 35}
KHOANG = {'tháng 12': (12, 12), 'tháng 1': (1, 1), 'tháng 1 và 2': (1, 2), 'tháng 12 đến 2': (12, 2)}


def doc(ten):
    with open(os.path.join(GOC, 'du-lieu', ten), encoding='utf-8') as f:
        return list(csv.DictReader(f))


def thu_tu(d):
    """Ngày trong năm, đếm như năm thường để năm nhuận không lệch."""
    return (date(2027, d.month, min(d.day, 28) if d.month == 2 else d.day) - date(2027, 1, 1)).days


def phan_vi(xs, p):
    xs = sorted(xs); k = (len(xs) - 1) * p; i = int(k)
    return xs[i] + (xs[min(i + 1, len(xs) - 1)] - xs[i]) * (k - i)


def duong_thang(x, y):
    mx, my = mean(x), mean(y)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    return my - b * mx, b


def bo(xs, i):
    return xs[:i] + xs[i + 1:]


def loi_duong(x, y):
    """Sai số khi mỗi năm được đoán bằng các năm còn lại."""
    r = []
    for i in range(len(y)):
        a, b = duong_thang(bo(x, i), bo(y, i)); r.append(abs(a + b * x[i] - y[i]))
    return r


def main():
    hoa = {}
    for r in doc('ngay-no.csv'):
        hoa.setdefault(r['hoa'], []).append(r)
    t = {date.fromisoformat(r['ngay']): float(r['tb']) for r in doc('nhiet-do.csv') if r['tb']}

    def tb(nam, m1, m2):
        d = date(nam - (m1 == 12), m1, 1); het = date(nam + (m2 == 12) - (m2 == 12), m2, 1)
        het = date(nam - 1, 12, 31) if m2 == 12 else date(nam, m2 + 1, 1) - timedelta(1)
        xs = []
        while d <= het:
            if d in t: xs.append(t[d])
            d += timedelta(1)
        return mean(xs)

    ra = {'hoa': {}}
    for ten, ds in hoa.items():
        nam = [int(r['nam']) for r in ds]
        ngay = [thu_tu(date.fromisoformat(r['ngay_no'])) for r in ds]
        k = {'nam': nam, 'ngay': ngay, 'keo_dai': KEO_DAI[ten], 'giua': round(phan_vi(ngay, .5)),
             'tu': round(phan_vi(ngay, .1)), 'den': round(phan_vi(ngay, .9)),
             'loi_tb': round(mean(abs(mean(bo(ngay, i)) - ngay[i]) for i in range(len(ngay))), 1)}
        # khoảng 10-90% dựng từ các năm khác có chứa năm đang xét không
        k['trung'] = sum(round(phan_vi(bo(ngay, i), .1)) <= ngay[i] <= round(phan_vi(bo(ngay, i), .9)) for i in range(len(ngay)))
        if ten in ('ban', 'sua'):
            X = {n: [tb(y, *w) for y in nam] for n, w in KHOANG.items()}
            # chọn khoảng tháng CHỈ bằng các năm khác, rồi mới đoán năm đang xét
            loi, chon = [], []
            for i in range(len(nam)):
                tot = min(X, key=lambda n: mean(loi_duong(bo(X[n], i), bo(ngay, i))))
                a, b = duong_thang(bo(X[tot], i), bo(ngay, i))
                chon.append(tot); loi.append(abs(a + b * X[tot][i] - ngay[i]))
            x = X['tháng 1 và 2']; a, b = duong_thang(x, ngay)
            sxy = (sum((p - mean(x)) * (q - mean(ngay)) for p, q in zip(x, ngay)))
            r = sxy / (sum((p - mean(x)) ** 2 for p in x) * sum((q - mean(ngay)) ** 2 for q in ngay)) ** .5
            k.update(loi_nhiet=round(mean(loi), 1), nhiet=[round(v, 2) for v in x], do_doc=round(b, 1), chan=round(a, 1), r=round(r, 2),
                     loi_tung_khoang={n: round(mean(loi_duong(X[n], ngay)), 1) for n in X})
        ra['hoa'][ten] = k
    # mùa đông đang diễn ra so với cùng những ngày này các năm trước
    cuoi = max(t); dau = date(cuoi.year if cuoi.month == 12 else cuoi.year - 1, 12, 1)
    so = (cuoi - dau).days + 1
    nay = mean(t[dau + timedelta(i)] for i in range(so) if dau + timedelta(i) in t)
    truoc = []
    for y in range(2009, dau.year):
        v = [t[date(y, 12, 1) + timedelta(i)] for i in range(so) if date(y, 12, 1) + timedelta(i) in t]
        if v: truoc.append(mean(v))
    ra['mua_dong'] = {'tu': dau.isoformat(), 'den': cuoi.isoformat(), 'nay': round(nay, 1), 'truoc': round(mean(truoc), 1), 'so_nam': len(truoc), 'am_hon': sum(v < nay for v in truoc)}
    with open(os.path.join(GOC, 'du-lieu', 'du-bao-mua.json'), encoding='utf-8') as f:
        ra['du_bao_mua'] = json.load(f)
    with open(os.path.join(GOC, 'docs', 'so.json'), 'w', encoding='utf-8') as f:
        json.dump(ra, f, ensure_ascii=False, indent=1)
    return ra


if __name__ == '__main__':
    ra = main()
    f = lambda n: (date(2027, 1, 1) + timedelta(n)).strftime('%d/%m')
    for ten, k in ra['hoa'].items():
        print(f"{ten:9} {len(k['nam'])} năm  {f(k['tu'])} - {f(k['den'])}  giữa {f(k['giua'])}  trúng {k['trung']}  lệch TB {k['loi_tb']}  lệch theo nhiệt {k.get('loi_nhiet','-')}  r {k.get('r','-')} dốc {k.get('do_doc','-')} {k.get('loi_tung_khoang','')}")
    print(ra['mua_dong'])
