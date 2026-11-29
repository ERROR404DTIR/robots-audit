import unittest
from main import parse,allowed
class Tests(unittest.TestCase):
 def test_longest_rule_and_allow_tie(self):
  g=parse('User-agent: *\nDisallow: /private\nAllow: /private/public$')
  self.assertTrue(allowed(g,'/private/public')[0]); self.assertFalse(allowed(g,'/private/x')[0])
 def test_specific_agent(self):
  g=parse('User-agent: *\nDisallow: /\n\nUser-agent: ExampleBot\nAllow: /')
  self.assertTrue(allowed(g,'/x','ExampleBot')[0])
if __name__=='__main__': unittest.main()
