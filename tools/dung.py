"""Dựng docs/index.html từ docs/so.json và du-lieu/ngay-no.csv. Chạy sau tinh.py.

Khung chữ, màu và script nằm ở tools/trang.css và tools/trang.js."""
import csv, json, os, sys
from datetime import date, timedelta
from html import escape

GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
S = json.load(open(os.path.join(GOC, 'docs', 'so.json'), encoding='utf-8'))
NGUON = {}
for r in csv.DictReader(open(os.path.join(GOC, 'du-lieu', 'ngay-no.csv'), encoding='utf-8')):
    NGUON.setdefault(r['hoa'], []).append(r)
H = S['hoa']
TEN = {'ban': 'Hoa ban', 'sua': 'Hoa sưa', 'gao': 'Hoa gạo', 'loaken': 'Loa kèn', 'banglang': 'Bằng lăng'}
THU_TU = list(TEN)
T0, T1 = 14, 151          # trục chung: 15/1 đến 1/6
MAC_DINH = 68             # 10/3
MD = S['mua_dong']
KHO = 'tuongphanbase/hoa-ha-noi'     # đổi nếu kho mang tên khác
XEM_THU = '--xem-thu' in sys.argv    # bản xem riêng, khi kho chưa có
MUA = date.fromisoformat(MD['tu']).year + 1


def ng(n):
    d = date(2027, 1, 1) + timedelta(n)
    return f'{d.day}/{d.month}'


def so(x):
    return f'{x:.1f}'.replace('.', ',')


def pc(n, a=T0, b=T1):
    return f'{(n - a) / (b - a) * 100:.2f}%'


def truc(a, b, buoc):
    """Vạch ngày: đầu và giữa tháng."""
    r = []
    for m in range(1, 7):
        for d in buoc:
            n = (date(2027, m, d) - date(2027, 1, 1)).days
            if a <= n <= b: r.append((n, f'{d}/{m}'))
    return r


def dang_no(k, x):
    return sum(d <= x <= d + k['keo_dai'] for d in k['ngay'])


def hang_mua(id):
    k = H[id]; n = len(k['nam'])
    dots = ''.join(f'<i style="left:{pc(d)}"></i>' for d in k['ngay'])
    c = dang_no(k, MAC_DINH)
    return f'''<li class="hang {id}" data-id="{id}"><b>{TEN[id]}</b><div class="ray"><span class="khoang" style="left:{pc(k['tu'])};right:calc(100% - {pc(k['den'])})"></span>{dots}</div><output><strong>{c}</strong>/{n} năm</output></li>'''


def nam_gantt(id, a, b):
    k = H[id]; o = ''
    for y, d in sorted(zip(k['nam'], k['ngay']), reverse=True):
        o += f'<li><span>{y}</span><div class="ray"><em style="left:{pc(d, a, b)};width:{k["keo_dai"] / (b - a) * 100:.2f}%"></em><i style="left:{pc(d, a, b)}"></i></div><span>{ng(d)}</span></li>'
    v = ''.join(f'<s style="left:{pc(n, a, b)}">{t}</s>' for n, t in truc(a, b, (1, 15)))
    return f'''<div class="nam"><div class="vach"><span></span><div class="ray">{v}</div><span></span></div><ol>{o}</ol></div>'''


def tan(id):
    """Nhiệt độ tháng 1, 2 (ngang) và ngày nở (dọc)."""
    k = H[id]; X, Y = k['nhiet'], k['ngay']; W, Ht = 400, 320; L, R, T, B = 48, 14, 18, 40
    x0, x1 = 12, 21; y0, y1 = min(Y) - 5, max(Y) + 5
    fx = lambda v: L + (v - x0) / (x1 - x0) * (W - L - R)
    fy = lambda v: T + (v - y0) / (y1 - y0) * (Ht - T - B)
    g = ''.join(f'<text x="{fx(v):.0f}" y="{Ht - 20}" text-anchor="middle">{v}°C</text>' for v in (13, 15, 17, 19))
    g += ''.join(f'<path class="luoi" fill="none" stroke="#E5D6AE" d="M{L} {fy(n):.1f}H{W - R}"/><text x="{L - 6}" y="{fy(n) + 5:.1f}" text-anchor="end">{t}</text>' for n, t in truc(y0, y1, (1, 15)))
    tb = sum(Y) / len(Y); f = lambda v: k['chan'] + k['do_doc'] * v
    xa, xb = min(X) - .3, max(X) + .3
    g += f'<path class="tb" fill="none" stroke="#2A2118" stroke-width="2" d="M{L} {fy(tb):.1f}H{W - R}"/><path class="dt" fill="none" stroke="#B52A17" stroke-width="2.5" stroke-dasharray="7 5" d="M{fx(xa):.1f} {fy(f(xa)):.1f}L{fx(xb):.1f} {fy(f(xb)):.1f}"/>'
    nhan = {min(k['nam'], key=lambda y: Y[k['nam'].index(y)]), max(k['nam'], key=lambda y: Y[k['nam'].index(y)]), k['nam'][X.index(min(X))]}
    for y, a, b in zip(k['nam'], X, Y):
        g += f'<circle cx="{fx(a):.1f}" cy="{fy(b):.1f}" r="6" fill="{'#B565A0' if id == 'ban' else '#5C7566'}"><title>{y}: {so(a)}°C, nở {ng(b)}</title></circle>'
        if y in nhan:
            tr = fx(a) > W - 70
            g += f'<text class="n" x="{fx(a) + (-10 if tr else 10):.1f}" y="{fy(b) + 5:.1f}" text-anchor="{"end" if tr else "start"}">{y}</text>'
    lt, ln = k['loi_tb'], k['loi_nhiet']; m = max(lt, ln, 14)
    return f'''<figure class="{id}"><figcaption>{TEN[id]}</figcaption><svg viewBox="0 0 {W} {Ht}" role="img" aria-label="Nhiệt độ trung bình tháng 1 và 2 so với ngày {TEN[id].lower()} nở, {len(Y)} năm">{g}</svg>
<dl class="sai"><dt>Dùng ngày trung bình</dt><dd><span style="width:{lt / m * 100:.0f}%"></span>lệch {so(lt)} ngày</dd><dt>Dùng nhiệt độ</dt><dd><span class="dam" style="width:{ln / m * 100:.0f}%"></span>lệch {so(ln)} ngày</dd></dl></figure>'''


def dau_cuoi(id):
    k = H[id]; i, j = k['ngay'].index(min(k['ngay'])), k['ngay'].index(max(k['ngay']))
    return f'Sớm nhất là {ng(k["ngay"][i])} năm {k["nam"][i]}, muộn nhất là {ng(k["ngay"][j])} năm {k["nam"][j]}.'


def tom_dong():
    c = date.fromisoformat(MD['den'])
    if MD['am_hon'] == MD['so_nam']: hang = f'ấm nhất trong {MD["so_nam"] + 1} mùa đông có số liệu'
    elif MD['am_hon'] == 0: hang = f'lạnh nhất trong {MD["so_nam"] + 1} mùa đông có số liệu'
    else: hang = f'ấm hơn {MD["am_hon"]} trong {MD["so_nam"]} mùa đông trước'
    c1 = f'Từ 1/12 đến {c.day}/{c.month}, Hà Nội trung bình {so(MD["nay"])}°C, {hang}. Cùng những ngày này, các năm trước trung bình {so(MD["truoc"])}°C.'
    v = [x for t, x in sorted(S['du_bao_mua']['lech'].items()) if t.startswith(str(MUA)) and t[5:] in ('01', '02', '03')]
    c2, am = '', None
    if v and (min(v) > 0 or max(v) < 0):
        x, y = sorted(abs(n) for n in (min(v), max(v))); am = min(v) > 0
        cung = 'cũng ' if am == (MD['nay'] > MD['truoc']) else ''
        c2 = f' Dự báo mùa cho rằng tháng 1 đến tháng 3 {cung}{"ấm" if am else "lạnh"} hơn thường lệ {so(x)} đến {so(y)}°C.'
    if am is None: c3 = 'Vậy năm nay hoa nở sớm hay muộn? Chưa có dấu hiệu nào đủ rõ để dời ngày.'
    else: c3 = f'Vậy hoa có nở {"sớm" if am else "muộn"} không? Hoa sưa có thể {"sớm" if am else "muộn"} vài ngày, nhưng số liệu chưa đủ chắc để dời ngày.'
    return c1 + c2, c3


def nguon():
    o = ''
    for id in THU_TU:
        li = ''
        for r in NGUON[id]:
            d, p = date.fromisoformat(r['ngay_no']), date.fromisoformat(r['ngay_dang'])
            li += f'<li><b>{r["nam"]}</b> {d.day}/{d.month}. {escape(r["bao"])} đăng {p.day}/{p.month}{"; " + escape(r["ghi_chu"]) if r["ghi_chu"] else ""}</li>'
        o += f'<h3>{TEN[id]}</h3><ul>{li}</ul>'
    return o


def lon(id, a, b, doan):
    k = H[id]; n = len(k['nam'])
    return f'''<section class="loai {id}" id="{id}"><div class="giua"><div class="chu"><h2>{TEN[id]}</h2><p class="to">{ng(k['tu'])} <small>đến</small> {ng(k['den'])}</p><p>{doan}</p><p>{dau_cuoi(id)} Đem thử lại với từng năm, khoảng ngày này đúng {k['trung']} trong {n} năm.</p></div><img src="hoa/{id}.svg" alt="Tranh vẽ cành {TEN[id].lower()}" width="900" height="700">{nam_gantt(id, a, b)}</div></section>'''


def nho(id, doan):
    k = H[id]
    return f'''<article class="{id}" id="{id}"><img src="hoa/{id}.svg" alt="Tranh vẽ {TEN[id].lower()}" width="900" height="700"><div><h2>{TEN[id]}</h2><p class="to">{ng(k['tu'])} <small>đến</small> {ng(k['den'])}</p><p>{doan}</p></div></article>'''


js_so = json.dumps({i: {'n': H[i]['ngay'], 'k': H[i]['keo_dai']} for i in THU_TU}, separators=(',', ':'))
vach = ''.join(f'<s style="left:{pc(n)}">{t}</s>' for n, t in truc(T0, T1 - 8, (1,)))
chu = lambda ho, tep, w: f"@font-face{{font-family:'{ho}';font-weight:{w};font-display:swap;src:url(chu/{tep}-{w}.woff2) format('woff2')}}"
CSS = open(os.path.join(GOC, 'tools', 'trang.css'), encoding='utf-8').read()
JS = open(os.path.join(GOC, 'tools', 'trang.js'), encoding='utf-8').read()
b, s, g, l, t = (H[i] for i in THU_TU)

html = f'''<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><title>Hoa Hà Nội bao giờ nở</title>
<meta name="claude:search" content="Trang xem mùa hoa đường phố Hà Nội {MUA}: hoa ban, hoa sưa, hoa gạo, loa kèn, bằng lăng thường nở từ ngày nào đến ngày nào, tính từ tin báo 2010 đến 2026. Kéo thanh ngày để biết hôm đó mấy năm đã có hoa. Có phần thử xem nhiệt độ mùa đông đoán được ngày nở không. Nền tường vôi vàng, cửa chớp xanh, tranh vẽ cành hoa. Tên khác: dự báo hoa nở, lịch hoa Hà Nội, bloom calendar.">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light">
<style>{chu('Phudu', 'phudu', 700)}{chu('Be Vietnam Pro', 'be-vietnam-pro', 400)}{chu('Be Vietnam Pro', 'be-vietnam-pro', 600)}
{CSS}</style>
<link rel="stylesheet" href="/retro/retro.css?v=3">
<script src="/retro/retro.js?v=3" defer></script>
</head><body>
<header><div class="giua"><div class="chu"><h1>Hoa Hà Nội bao giờ nở?</h1>
<p class="dan">Mùa xuân {MUA}, hoa ban nhiều khả năng bắt đầu nở trong khoảng <b>{ng(b['tu'])} đến {ng(b['den'])}</b>, hoa sưa trong khoảng <b>{ng(s['tu'])} đến {ng(s['den'])}</b>.</p>
<p>{tom_dong()[0]}</p><p>{tom_dong()[1]} <a href="#nhiet-do">Vì sao</a></p></div>
<div class="canh"><img class="cua" src="hoa/cua.svg" alt="" width="700" height="900"><img class="nhanh" src="hoa/ban.svg" alt="Cành hoa ban trước cửa sổ chớp xanh" width="900" height="700"></div></div></header>
<main>
<section class="lich" id="lich"><div class="giua"><h2>Bạn ra phố ngày nào?</h2>
<div class="chon"><label for="ngay">Kéo để chọn ngày</label><output id="ngay-chu" for="ngay">{ng(MAC_DINH)}</output></div>
<div class="bang" style="--x:{pc(MAC_DINH)}"><div class="keo"><input id="ngay" type="range" min="{T0}" max="{T1}" value="{MAC_DINH}" aria-describedby="doc"></div>
<div class="hang vach"><b></b><div class="ray">{vach}</div><output>đang có hoa</output></div><ul>{''.join(hang_mua(i) for i in THU_TU)}</ul></div>
<p id="doc">Mỗi chấm là ngày hoa nở một năm, vạch dày là khoảng thường gặp. Cột bên phải đếm số năm có hoa vào ngày bạn chọn.</p>
<div class="ghi" id="ghi"><div><h3>Bạn vừa thấy hoa nở?</h3><p>Ghi lại loài hoa, phố và ngày bạn thấy, để năm sau trang đoán sát hơn.</p></div>
<div><a class="nut" href="https://github.com/{KHO}/issues/new?template=hoa-no.yml">Ghi ngày hoa nở</a><p>{'Đây là bản xem thử, nút sẽ chạy khi trang lên GitHub. ' if XEM_THU else ''}Nút mở một mẫu trên GitHub, cần có tài khoản. Ai cũng xem được phần bạn ghi.</p></div></div></div></section>
{lon('ban', 19, 119, f"Ban ở Bắc Sơn, Hoàng Diệu, Thanh Niên thường nở trước nhất. Nửa số năm đã có hoa từ {ng(b['giua'])}, và mỗi mùa kéo dài chừng một tháng. Đây cũng là loài thất thường nhất, năm sớm và năm muộn cách nhau hai tháng.")}
{lon('sua', 49, 109, f"Sưa đến sau ban và tàn rất nhanh, báo mỗi năm nói một khác, từ một đến ba tuần. Nửa số năm đã có hoa từ {ng(s['giua'])}. Muốn chụp sưa ở Phan Đình Phùng hay Phan Chu Trinh thì nên xem tin mỗi ngày từ cuối tháng 2.")}
<section class="ba">
{nho('gao', f"Mới có {len(g['nam'])} năm số liệu, từ 2020, nên khoảng ngày này chỉ để tham khảo. Hoa đỏ trên cành trụi lá, đẹp ở chùa Thầy, Mỹ Đức và Bảo tàng Lịch sử quốc gia.")}
{nho('loaken', "Đây là ngày hoa bắt đầu bán trên phố. Người trồng để củ trong kho lạnh và thắp đèn ban đêm, nên mùa hoa theo tay người nhiều hơn theo trời. Trời vẫn có phần: rét dài năm 2011 đẩy mùa hoa đến 22/4.")}
{nho('banglang', f"Đều nhất trong năm loài, {len(t['nam'])} năm chỉ lệch nhau hơn hai tuần. Một phần có thể do báo quen đăng ảnh vào giữa tháng 5, nên hoa thật có thể nở sớm hơn vài ngày.")}
</section>
<section class="nhiet" id="nhiet-do"><div class="giua"><h2>Nhiệt độ có đoán được ngày nở?</h2>
<p class="dan">Chưa. Mình cho công thức nhiệt độ đoán từng năm mà không cho xem ngày thật của năm đó, rồi so với cách đơn giản là lấy ngày trung bình.</p>
<div class="hai">{tan('ban')}{tan('sua')}</div>
<p class="chuthich">Mỗi chấm là một năm. Càng sang phải thì tháng 1 và 2 càng ấm, càng xuống dưới thì hoa nở càng muộn. Đường liền là ngày trung bình, đường đứt là công thức nhiệt độ.</p>
<div class="cot"><p>Với hoa ban, nhiệt độ không giúp gì. Tháng 12 ấm cũng không báo trước hoa ban nở sớm.</p><p>Với hoa sưa, năm ấm có vẻ nở sớm hơn, mỗi độ sớm chừng {so(abs(s['do_doc']))} ngày. Nhưng xáo trộn ngẫu nhiên các năm thì khoảng 8 lần trong 100 cũng ra kết quả đẹp như vậy, và phải hết tháng 2 mới biết đủ nhiệt độ, lúc sưa đã sắp nở.</p><p>Vì thế trang này đưa khoảng ngày thật của các năm trước, không đưa một ngày chính xác. Khi có thêm ngày nở được ghi tận nơi, công thức sẽ được thử lại.</p></div></div></section>
<section class="tinh" id="cach-tinh"><div class="giua"><h2>Số liệu từ đâu</h2><div class="cot">
<p><b>Ngày nở:</b> mình chưa tìm thấy nơi nào ghi ngày hoa nở ở Hà Nội, nên lấy ngày báo đưa tin hoa đang nở trên phố. Khi bài viết nói rõ hoa nở từ bao giờ thì lấy ngày đó. Tin mới nở một cây hoặc vài nụ thì bỏ, trừ hoa sưa năm 2017 vì không có tin nào khác. Báo thường chậm hơn hoa, nên ngày thật có thể sớm hơn vài ngày đến hai tuần.</p>
<p><b>Khoảng thường gặp:</b> bỏ một phần mười số năm sớm nhất và một phần mười muộn nhất. Số ngày hoa còn đẹp là ước tính theo lời báo: ban 30, sưa 14, gạo 28 ngày. Loa kèn và bằng lăng tạm lấy 35 ngày.</p>
<p><b>Nhiệt độ:</b> <a href="https://open-meteo.com/">Open-Meteo.com</a> (CC BY 4.0), số liệu ERA5 của Copernicus và ECMWF, dự báo mùa của ECMWF lấy ngày {date.fromisoformat(S['du_bao_mua']['lay_ngay']).strftime('%d/%m/%Y')}. Kho ảnh iNaturalist chỉ có 19 lần ghi hoa ban quanh Hà Nội nên chưa dùng được.</p></div>
<details><summary>Xem ngày nở và tờ báo của từng năm</summary>{nguon()}</details></div></section></main>
<script>{{const SO={js_so};
{JS}}}</script></body></html>'''
open(os.path.join(GOC, 'xem-thu.html') if XEM_THU else os.path.join(GOC, 'docs', 'index.html'), 'w', encoding='utf-8').write(html)
print(len(html), 'ký tự')
