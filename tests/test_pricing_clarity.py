"""Keep public pricing descriptions free of numeric examples and rates."""

import re
import unittest

from scripts.validate_site import ROOT, Document


class PricingClarityTests(unittest.TestCase):
    def test_public_content_has_no_numeric_prices_or_percentages(self):
        numeric_price = re.compile(r'\d[\d\s\u00a0]*\s*(?:₽|руб(?:\.|л\w*)?|%)', re.I)
        for path in sorted(ROOT.glob('*.html')):
            if path.name.startswith(('google', 'yandex_')):
                continue
            document = Document(path.read_text())
            public = ' '.join(node['text'] for node in document.select('body'))
            structured = ' '.join(node['text'] for node in document.select('script', type='application/ld+json'))
            with self.subTest(path=path.name):
                self.assertIsNone(numeric_price.search(public + ' ' + structured))
        for name in ('llms.txt', 'llms-full.txt'):
            with self.subTest(path=name):
                self.assertIsNone(numeric_price.search((ROOT / name).read_text()))

    def test_homepage_explains_individual_estimate(self):
        document = Document((ROOT / 'index.html').read_text())
        economics = document.select('section', id='economics')[0]['text']
        self.assertIn('Индивидуальный расчет', economics)
        self.assertIn('Цена рассчитывается индивидуально', economics)


if __name__ == '__main__':
    unittest.main()
