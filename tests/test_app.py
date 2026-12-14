import os
import tempfile
import unittest

import app as travel_app


class TravelAppTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, 'test_travel.db')
        travel_app.app.config['TESTING'] = True
        travel_app.app.config['DATABASE_PATH'] = self.db_path
        travel_app.init_db()
        self.client = travel_app.app.test_client()

    def tearDown(self):
        travel_app.app.config.pop('DATABASE_PATH', None)
        self.temp_dir.cleanup()

    def test_home_lists_all_tours_and_security_headers(self):
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        body = res.get_data(as_text=True)
        for tour_name in (
            'Angkor Wat',
            'Koh Rong',
            'Royal Palace',
            'Kampot Escape',
            'Mondulkiri Highlands',
            'Battambang Heritage',
        ):
            self.assertIn(tour_name, body)

        self.assertIn("default-src 'self'", res.headers.get('Content-Security-Policy', ''))
        self.assertEqual(res.headers.get('X-Content-Type-Options'), 'nosniff')
        self.assertEqual(res.headers.get('X-Frame-Options'), 'DENY')
        self.assertEqual(
            res.headers.get('Referrer-Policy'), 'strict-origin-when-cross-origin'
        )

    def test_search_ordinary_inputs(self):
        res = self.client.get('/search', query_string={'q': 'Angkor'})
        self.assertEqual(res.status_code, 200)
        body = res.get_data(as_text=True)
        self.assertIn('Angkor Wat', body)
        self.assertNotIn('Koh Rong', body)
        self.assertIn('Showing results for Angkor', body)

        res_province = self.client.get('/search', query_string={'q': 'Siem Reap'})
        self.assertIn('Angkor Wat', res_province.get_data(as_text=True))

        res_empty = self.client.get('/search', query_string={'q': ''})
        self.assertEqual(res_empty.status_code, 200)
        self.assertIn('Angkor Wat', res_empty.get_data(as_text=True))
        self.assertIn('Koh Rong', res_empty.get_data(as_text=True))

    def test_search_blocks_sql_injection(self):
        payloads = [
            "' OR '1'='1",
            "' OR 1=1 --",
            "' UNION SELECT 1,'pwned','x','y',0,'temple' --",
            "O'Brien",
        ]
        for payload in payloads:
            with self.subTest(payload=payload):
                res = self.client.get('/search', query_string={'q': payload})
                self.assertEqual(res.status_code, 200)
                body = res.get_data(as_text=True)
                self.assertIn('No destinations found.', body)
                self.assertNotIn('Angkor Wat', body)
                self.assertNotIn('<article>', body)
                self.assertNotIn('<h3>pwned</h3>', body)

    def test_search_treats_like_wildcards_literally(self):
        for wildcard in ('%', '_', '\\'):
            with self.subTest(wildcard=wildcard):
                res = self.client.get('/search', query_string={'q': wildcard})
                self.assertEqual(res.status_code, 200)
                body = res.get_data(as_text=True)
                self.assertIn('No destinations found.', body)
                self.assertNotIn('Angkor Wat', body)

    def test_search_escapes_reflected_xss(self):
        payload = '"><script>alert(1)</script>'
        res = self.client.get('/search', query_string={'q': payload})
        self.assertEqual(res.status_code, 200)
        body = res.get_data(as_text=True)
        self.assertNotIn('<script>alert(1)</script>', body)
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', body)

    def test_welcome_ordinary_and_blank_inputs(self):
        res_default = self.client.get('/welcome')
        self.assertEqual(res_default.status_code, 200)
        self.assertIn('Welcome, Traveler!', res_default.get_data(as_text=True))

        res_blank = self.client.get('/welcome', query_string={'name': '   '})
        self.assertEqual(res_blank.status_code, 200)
        self.assertIn('Welcome, Traveler!', res_blank.get_data(as_text=True))

        res_name = self.client.get('/welcome', query_string={'name': 'Sokha'})
        self.assertEqual(res_name.status_code, 200)
        self.assertIn('Welcome, Sokha!', res_name.get_data(as_text=True))

    def test_welcome_escapes_reflected_xss(self):
        payload = '<img src=x onerror=alert(1)>'
        res = self.client.get('/welcome', query_string={'name': payload})
        self.assertEqual(res.status_code, 200)
        body = res.get_data(as_text=True)
        self.assertNotIn('<img src=x onerror=alert(1)>', body)
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;', body)

    def test_static_stylesheet_served(self):
        with self.client.get('/static/style.css') as res:
            self.assertEqual(res.status_code, 200)
            self.assertIn('box-sizing:border-box', res.get_data(as_text=True))


if __name__ == '__main__':
    unittest.main()
