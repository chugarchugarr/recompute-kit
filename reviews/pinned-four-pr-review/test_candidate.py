import unittest
from dataclasses import replace
from candidate import Evidence, IdentifierEvidence, mutation, aggregate, identifier
class Decisions(unittest.TestCase):
    def test_kill(self): self.assertEqual(mutation(Evidence(intended_assertion_failed=True)),'KILLED')
    def test_survivor(self): self.assertEqual(mutation(Evidence(suite_green=True)),'SURVIVED')
    def test_missing_evidence(self):
        for name in ('baseline_green','applied_once','same_subject','observed_semantically','adapter_admitted','completed'):
            for e in (Evidence(intended_assertion_failed=True),Evidence(suite_green=True)):
                with self.subTest(name=name,e=e): self.assertEqual(mutation(replace(e,**{name:False})),'UNVERIFIABLE')
    def test_unrelated(self): self.assertEqual(mutation(Evidence(intended_assertion_failed=True,unrelated_failure=True)),'UNVERIFIABLE')
    def test_conflict(self): self.assertEqual(mutation(Evidence(intended_assertion_failed=True,suite_green=True)),'UNVERIFIABLE')
    def test_no_result(self): self.assertEqual(mutation(Evidence()),'UNVERIFIABLE')
    def test_aggregate(self):
        for rows,code in [([],2),(['KILLED'],0),(['UNVERIFIABLE'],2),(['KILLED','UNVERIFIABLE'],2),(['SURVIVED','UNVERIFIABLE'],1),(['SURVIVED'],1)]:
            with self.subTest(rows=rows): self.assertEqual(aggregate(rows)[0],code)
    def test_identifier(self):
        e=IdentifierEvidence(); self.assertEqual(identifier(e),'PINNED')
        for name in vars(e):
            with self.subTest(name=name): self.assertNotEqual(identifier(replace(e,**{name:False})),'PINNED')
if __name__=='__main__': unittest.main(verbosity=2)
