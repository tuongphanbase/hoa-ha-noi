import csv, json, os, sys, unittest
from datetime import date
GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(GOC, 'tools'))
import gom_ghi, lay_nhiet_do, tinh


class Trang(unittest.TestCase):
    def test_du_lieu(self):
        ds = tinh.doc('ngay-no.csv')
        self.assertEqual(len({(r['hoa'], r['nam']) for r in ds}), len(ds))
        for r in ds:
            no, dang = date.fromisoformat(r['ngay_no']), date.fromisoformat(r['ngay_dang'])
            self.assertLessEqual(no, dang, r); self.assertEqual(no.year, int(r['nam']))

    def test_nam_nhuan_khong_lech(self):
        self.assertEqual(tinh.thu_tu(date(2024, 3, 1)), tinh.thu_tu(date(2025, 3, 1)))

    def test_phan_vi(self):
        self.assertEqual(tinh.phan_vi(range(11), .1), 1)

    def test_nhiet_do_du_ngay(self):
        ngay = [r['ngay'] for r in tinh.doc('nhiet-do.csv')]
        for y in range(2010, 2027):
            n = sum(f'{y - 1}-12-01' <= d <= f'{y}-03-31' for d in ngay)
            self.assertEqual(n, 121 + (y % 4 == 0), y)

    def test_gop_bo_ngay_chua_co(self):
        moi = {'daily': {'time': ['2026-12-19', '2026-12-20'], 'temperature_2m_mean': [15.5, None]}}
        self.assertEqual(lay_nhiet_do.gop({'2026-12-19': '15.4'}, moi), {'2026-12-19': '15.5'})

    def test_doc_phieu(self):
        hn = date(2027, 3, 10)
        phieu = lambda hoa='Hoa sưa', ngay='5/3/2027', pho='Phố Phan Đình Phùng', muc='Nở nhiều': f'### Loài hoa\r\n\r\n{hoa}\r\n\r\n### Ngày bạn thấy\r\n\r\n{ngay}\r\n\r\n### Phố hoặc công viên\r\n\r\n{pho}\r\n\r\n### Hoa nở đến đâu\r\n\r\n{muc}\r\n\r\n### Ảnh hoặc ghi chú\r\n\r\n_No response_'
        self.assertEqual(gom_ghi.doc_phieu(7, phieu(), hn), {'so': 7, 'hoa': 'sua', 'ngay': '2027-03-05', 'pho': 'Phố Phan Đình Phùng', 'muc': 'Nở nhiều'})
        for sai in (phieu(ngay='31/2/2027'), phieu(ngay='11/3/2027'), phieu(ngay='hôm qua'), phieu(hoa='Hoa hồng'), phieu(muc='khác'), '', None):
            self.assertIsNone(gom_ghi.doc_phieu(1, sai, hn))
        self.assertEqual(gom_ghi.doc_phieu(1, phieu(pho='=HYPERLINK("x")<b>'), hn)['pho'], 'HYPERLINKxb')

    def test_mau_khop_script(self):
        with open(os.path.join(GOC, '.github', 'ISSUE_TEMPLATE', 'hoa-no.yml'), encoding='utf-8') as f: m = f.read()
        for chu in (*gom_ghi.HOA, *gom_ghi.MUC, 'label: Loài hoa', 'label: Ngày bạn thấy', 'label: Phố hoặc công viên', 'label: Hoa nở đến đâu'): self.assertIn(chu, m)

    def test_so_khop_trang(self):
        ra = tinh.main(); b = ra['hoa']['ban']
        self.assertEqual(len(b['nam']), len(b['ngay'])); self.assertTrue(b['tu'] < b['giua'] < b['den'])
        with open(os.path.join(GOC, 'docs', 'index.html'), encoding='utf-8') as f: self.assertIn('Hoa Hà Nội bao giờ nở', f.read())


if __name__ == '__main__':
    unittest.main()
