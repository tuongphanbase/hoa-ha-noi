"""Lấy nhiệt độ mùa đông đang diễn ra và dự báo mùa từ Open-Meteo (miễn phí, không cần khóa).

Chạy: python tools/lay_nhiet_do.py && python tools/tinh.py && python tools/dung.py
"""
import csv, json, os, urllib.request
from datetime import date, timedelta

GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'du-lieu')
NOI = 'latitude=21.03&longitude=105.85&timezone=Asia%2FBangkok'


def tai(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def gop(cu, moi):
    """Số mới đè số cũ, bỏ ngày chưa có số. ERA5 thường trễ khoảng 5 ngày."""
    ra = dict(cu)
    for ngay, tb in zip(moi['daily']['time'], moi['daily']['temperature_2m_mean']):
        if tb is not None: ra[ngay] = str(tb)
    return ra


def main(hom_nay=None):
    hom_nay = hom_nay or date.today()
    dau = date(hom_nay.year if hom_nay.month == 12 else hom_nay.year - 1, 12, 1)
    cuoi = min(hom_nay - timedelta(1), date(dau.year + 1, 3, 31))
    tep = os.path.join(GOC, 'nhiet-do.csv')
    with open(tep, encoding='utf-8') as f: cu = {r['ngay']: r['tb'] for r in csv.DictReader(f)}
    if cuoi >= dau:
        cu = gop(cu, tai(f'https://archive-api.open-meteo.com/v1/archive?{NOI}&start_date={dau}&end_date={cuoi}&daily=temperature_2m_mean&models=era5'))
    with open(tep, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['ngay', 'tb']); w.writerows(sorted(cu.items()))
    m = tai(f'https://seasonal-api.open-meteo.com/v1/seasonal?{NOI}&monthly=temperature_2m_anomaly')['monthly']
    lech = {t[:7]: v for t, v in zip(m['time'], m['temperature_2m_anomaly']) if v is not None}
    with open(os.path.join(GOC, 'du-bao-mua.json'), 'w', encoding='utf-8') as f:
        json.dump({'lay_ngay': hom_nay.isoformat(), 'lech': lech}, f, indent=1)


if __name__ == '__main__':
    main()
