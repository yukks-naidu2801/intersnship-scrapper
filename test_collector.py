import unittest
from collector import normalized
class TestCollector(unittest.TestCase):
    def test_greenhouse(self):
        r=normalized('greenhouse','Example',{'id':1,'title':'Forensic Biology Intern','absolute_url':'https://example.com/job','content':'<p>DNA</p>'})
        self.assertEqual(r['eligibility'],'review'); self.assertEqual(r['description'],' DNA ')
    def test_senior(self):
        self.assertIsNone(normalized('lever','Example',{'text':'Senior Forensic Analyst','hostedUrl':'https://example.com'}))
    def test_ashby(self):
        self.assertEqual(normalized('ashby','Example',{'title':'DNA Laboratory Intern','jobUrl':'https://example.com/job'})['eligibility'],'review')
if __name__=='__main__': unittest.main()
