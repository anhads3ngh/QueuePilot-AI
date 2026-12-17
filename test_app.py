import unittest
from fastapi.testclient import TestClient
from api import app
from model import clean,load,route

class Tests(unittest.TestCase):
    def test_split(self):
        self.assertTrue(set(load('tickets.txt').text).isdisjoint(load('holdout.txt').text))
    def test_clean(self):
        self.assertEqual(clean('WIFI!! 123 foo@example.org'), 'wifi')
    def test_unknown(self):
        self.assertEqual(route('xyzzy')['team'],'Review')
    def test_threshold(self):
        self.assertEqual(route('wifi keeps dropping',.95)['team'],'Review')
    def test_api(self):
        self.assertEqual(TestClient(app).post('/route',json={'text':'install design app'}).json()['team'],'Software')
    def test_invalid(self):
        for data in [{'text':' '},{'text':'abc','threshold':2},{'text':'a'*501}]:
            self.assertEqual(TestClient(app).post('/route',json=data).status_code,422)
