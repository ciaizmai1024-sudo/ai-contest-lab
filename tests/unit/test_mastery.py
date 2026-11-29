import json
import unittest
from datetime import datetime,timezone,timedelta
from types import SimpleNamespace as NS

from portal.app.services.mastery import calculate_point,summarize_student

NOW=datetime(2026,11,29,tzinfo=timezone.utc)
ENTRY={'id':'topic-x','name':'缺失值','module':'Pandas','source_topic':'Pandas/缺失值','question_ids':['q1','q2','q3']}
QUESTIONS=[NS(qid='q1',kind='output',level='基础'),NS(qid='q2',kind='blank',level='基础'),NS(qid='q3',kind='blank',level='进阶')]
def action(i,qid,correct,independent=True,action='submit',dt=None):
 return NS(id=i,qid=qid,correct=correct,independent=independent,action=action,created_at=dt or NOW)
def review(qid,state,due=None,streak=0):
 return NS(qid=qid,state=state,due_at=due or NOW-timedelta(days=1),streak=streak)

class MasteryTests(unittest.TestCase):
 def test_no_evidence_is_not_failed_or_mastered(self):
  p=calculate_point(ENTRY,{q.qid:q for q in QUESTIONS},[],[],NOW)
  self.assertIsNone(p['score']);self.assertEqual(p['status'],'证据不足')

 def test_repeated_same_question_never_increases_distinct_variant_credit(self):
  events=[action(1,'q1',True),action(2,'q1',True),action(3,'q1',True)]
  p=calculate_point(ENTRY,{q.qid:q for q in QUESTIONS},events,[],NOW)
  self.assertEqual(p['independent_questions'],1)
  self.assertEqual(p['independent_correct'],1)
  self.assertEqual(p['components']['independent_variants'],.5)

 def test_assisted_answers_are_excluded_and_reveals_count_separately(self):
  events=[action(1,'q1',True,False),action(2,'q2',True,False),NS(id=3,qid='q2',action='hint1',correct=None,independent=None,created_at=NOW)]
  p=calculate_point(ENTRY,{q.qid:q for q in QUESTIONS},events,[],NOW)
  self.assertEqual(p['independent_questions'],0)
  self.assertEqual(p['assisted_attempts'],2)
  self.assertEqual(p['hints_or_answers'],1)
  self.assertEqual(p['status'],'证据不足')

 def test_first_independent_attempt_per_distinct_question_is_used(self):
  events=[action(1,'q1',False),action(2,'q1',True),action(3,'q2',True),action(4,'q2',False)]
  p=calculate_point(ENTRY,{q.qid:q for q in QUESTIONS},events,[],NOW)
  self.assertEqual(p['independent_questions'],2)
  self.assertEqual(p['independent_correct'],1)
  self.assertAlmostEqual(p['components']['independent_accuracy'],.5)
  self.assertEqual(p['components']['independent_variants'],.5)
  self.assertEqual(p['status'],'复习待验证')

 def test_due_review_is_flagged_until_mastered(self):
  events=[action(1,'q1',True),action(2,'q2',True)]
  p=calculate_point(ENTRY,{q.qid:q for q in QUESTIONS},events,[review('q1','corrected')],NOW)
  self.assertEqual(p['pending_reviews'],1)
  self.assertEqual(p['status'],'有到期复习待验证')

 def test_mastery_needs_distinct_successes_and_spaced_review_evidence(self):
  events=[action(1,'q1',True),action(2,'q2',True),action(3,'q3',True)]
  reviews=[review('q1','mastered'),review('q2','mastered'),review('q3','mastered')]
  p=calculate_point(ENTRY,{q.qid:q for q in QUESTIONS},events,reviews,NOW)
  self.assertEqual(p['status'],'证据支持掌握')
  self.assertEqual(p['components']['independent_variants'],1)
  self.assertEqual(p['components']['spaced_review'],1)

 def test_notebook_score_is_linked_but_not_counted_as_independent_mastery(self):
  task=NS(notebook_id='day01-fill-code',result_json=json.dumps({'questions':[
   {'knowledge_ids':['topic-x'],'status':'accepted','points':2,'max_points':2}]}),finished_at=NOW,created_at=NOW)
  qmap={q.qid:q for q in QUESTIONS}
  none=calculate_point(ENTRY,qmap,[],[],NOW,[task])
  self.assertIsNone(none['score']);self.assertEqual(none['notebook_practice']['best_percent'],100)
  actions=[action(1,'q1',True),action(2,'q2',False)]
  base=calculate_point(ENTRY,qmap,actions,[],NOW)
  with_nb=calculate_point(ENTRY,qmap,actions,[],NOW,[task])
  self.assertEqual(base['score'],with_nb['score'])

 def test_summary_does_not_invent_points_for_legacy_attempts(self):
  registry={'entries':[ENTRY]}
  data=summarize_student(registry,QUESTIONS,[],[],NOW)
  self.assertEqual(data['evidence_points'],0)
  self.assertEqual(data['supported_mastery'],0)
  self.assertIsNone(data['points'][0]['score'])

if __name__=='__main__':unittest.main()
