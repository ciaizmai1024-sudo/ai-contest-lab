import hashlib,json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace as NS
from datetime import datetime,timezone,timedelta
try:
 from sqlalchemy import create_engine,select
 from sqlalchemy.orm import sessionmaker
 from portal.app.db import Base
 from portal.app import models
 from portal.app.services.notebook_grading import code_content_hash,grade_registered_notebook
 from workers.notebook_grader.worker import scan_once,grade_one,read_student_file,recover_stale_tasks
 HAVE_SQLALCHEMY=True
except ImportError:
 HAVE_SQLALCHEMY=False


def notebook(source,cell_id='cell-task',outputs=None):
 return {'nbformat':4,'nbformat_minor':5,'metadata':{'kernelspec':{'name':'python3'}},
         'cells':[{'cell_type':'code','id':cell_id,'metadata':{},'execution_count':None if outputs is None else 2,
                   'outputs':outputs or [],'source':source}]}

@unittest.skipUnless(HAVE_SQLALCHEMY,"run these worker/SQL tests inside the Portal dev image")
class NotebookGraderTests(unittest.TestCase):
 def test_ast_grader_locates_by_cell_id_or_unique_prompt_marker_and_scores_parts(self):
  definition={'notebook_id':'demo','template_sha256':'abc','rubric_version':1,'max_score':2,
   'questions':[{'question_id':'q1','cell_id':'cell-task','marker':'TASK A','points':1},
                {'question_id':'q2','cell_id':'missing-id','marker':'TASK B','points':1}]}
  rubric={'notebook_id':'demo','template_sha256':'abc','rubric_version':1,'questions':[
   {'question_id':'q1','cell_id':'cell-task','marker':'TASK A','target':'answer','grader':'rhs','expected_sources':['2'],'points':1},
   {'question_id':'q2','cell_id':'missing-id','marker':'TASK B','target':'result','grader':'rhs','expected_sources':['x * 2'],'points':1}]}
  nb=notebook('# TASK A\nanswer = (2)\n# TASK B\nx = 3\nresult = x*2')
  out=grade_registered_notebook(nb,definition,rubric)
  self.assertEqual((out['status'],out['score'],out['max_score']),('accepted',2,2))
  nb['cells'].insert(0,{'cell_type':'markdown','id':'inserted','source':['student inserted this'], 'metadata':{}})
  self.assertEqual(grade_registered_notebook(nb,definition,rubric)['score'],2)

 def test_ambiguous_prompt_marker_routes_to_manual_review(self):
  definition={'notebook_id':'demo','template_sha256':'abc','rubric_version':1,'max_score':1,
              'questions':[{'question_id':'q','cell_id':'gone','marker':'PROMPT','points':1}]}
  rubric={'notebook_id':'demo','template_sha256':'abc','rubric_version':1,
          'questions':[{'question_id':'q','cell_id':'gone','marker':'PROMPT','target':'x','grader':'rhs','expected_sources':['1'],'points':1}]}
  nb={'nbformat':4,'cells':[{'cell_type':'code','source':'# PROMPT\nx=1'},
                              {'cell_type':'code','source':'# PROMPT\nx=1'}]}
  result=grade_registered_notebook(nb,definition,rubric)
  self.assertEqual(result['status'],'manual_review')
  self.assertEqual(result['questions'][0]['status'],'manual_review')

 def test_code_hash_ignores_saved_outputs_but_changes_with_source(self):
  a=notebook('x=1',outputs=[]);b=notebook('x=1',outputs=[{'output_type':'stream','text':['arbitrary saved output']}])
  self.assertEqual(code_content_hash(a),code_content_hash(b))
  self.assertNotEqual(code_content_hash(a),code_content_hash(notebook('x=2')))

 def test_scanner_deduplicates_by_code_and_worker_grades_immutable_snapshot(self):
  with tempfile.TemporaryDirectory(prefix='nbgrader-test-') as tmp:
   root=Path(tmp);users=root/'users';curr=root/'curr';priv=root/'private';snaps=root/'snaps'
   rel='test-release';dest='course/day01';notebook_id='day01-demo';file='lesson.ipynb'
   nb=notebook('# TASK\nanswer = 2');raw=json.dumps(nb).encode();sha=hashlib.sha256(raw).hexdigest()
   template=curr/'releases'/rel/file;template.parent.mkdir(parents=True);template.write_bytes(raw)
   (curr/'grading').mkdir(parents=True);(curr/'manifest.json').write_text(json.dumps({'releases':[{'release_id':rel,'version':'1','destination':dest,'published':True}]}))
   definition={'notebook_id':notebook_id,'release_id':rel,'release_version':'1','relative_path':file,
               'template_sha256':sha,'rubric_version':1,'max_score':2,'private_rubric_ref':'demo.json',
               'questions':[{'question_id':'q1','cell_id':'cell-task','marker':'TASK','knowledge_ids':['numpy.test'], 'points':2,'grader':'ast_assignment_rhs'}]}
   (curr/'grading/notebooks.json').write_text(json.dumps({'version':1,'notebooks':[definition]}))
   priv.mkdir();(priv/'demo.json').write_text(json.dumps({'notebooks':[{'notebook_id':notebook_id,'template_sha256':sha,'rubric_version':1,'questions':[{'question_id':'q1','cell_id':'cell-task','marker':'TASK','target':'answer','grader':'rhs','expected_sources':['2'],'points':2}]}]}))
   userdir=users/'stu01'/dest;userdir.mkdir(parents=True);student_file=userdir/file;student_file.write_bytes(raw)
   engine=create_engine(f'sqlite:///{root}/test.db');Base.metadata.create_all(engine);Session=sessionmaker(bind=engine,expire_on_commit=False)
   with Session() as db:db.add(models.User(id=1,username='stu01',password_hash='x',role='student',active=True));db.commit()
   env={'CURRICULUM_ROOT':str(curr)}
   import os
   old=os.environ.get('CURRICULUM_ROOT');os.environ['CURRICULUM_ROOT']=str(curr)
   try:
    first=scan_once(str(users),str(curr),str(priv),str(snaps),Session,stability_seconds=0)
    self.assertEqual(first['queued'],1)
    second=scan_once(str(users),str(curr),str(priv),str(snaps),Session,stability_seconds=0)
    self.assertEqual(second['queued'],0);self.assertEqual(second['unchanged'],1)
    # Outputs-only save updates the whole-file hash but does not enqueue a duplicate semantic grade.
    nb['cells'][0]['outputs']=[{'output_type':'stream','text':['spoofed saved output']}];student_file.write_text(json.dumps(nb))
    third=scan_once(str(users),str(curr),str(priv),str(snaps),Session,stability_seconds=0)
    self.assertEqual(third['queued'],0)
    self.assertTrue(grade_one(Session,str(snaps),str(priv)))
    with Session() as db:
     tasks=list(db.scalars(select(models.NotebookGradeTask)))
     progress=db.scalar(select(models.NotebookProgress))
     self.assertEqual(len(tasks),1);self.assertEqual(tasks[0].status,'accepted');self.assertEqual(tasks[0].score,2)
     self.assertEqual(json.loads(tasks[0].result_json)['questions'][0]['knowledge_ids'],['numpy.test'])
     self.assertEqual(progress.latest_status,'accepted')
     snap=(snaps/tasks[0].snapshot_path)
     self.assertEqual(snap.stat().st_mode & 0o777,0o440)
     # A worker crash while a job is running makes it retryable after the stale timeout.
     stale=models.NotebookGradeTask(id='f'*32,user_id=1,notebook_id='day01-demo',release_id='test-release',
       release_version='1',rubric_version=2,relative_path='lesson.ipynb',template_sha256='a'*64,
       file_sha256='b'*64,code_sha256='c'*64,snapshot_path=tasks[0].snapshot_path,status='running',
       score=None,max_score=2,result_json='{}',created_at=datetime.now(timezone.utc),
       started_at=datetime.now(timezone.utc)-timedelta(minutes=20))
     db.add(stale);db.commit()
    self.assertEqual(recover_stale_tasks(Session,stale_after_minutes=15),1)
    with Session() as db:
     self.assertEqual(db.get(models.NotebookGradeTask,'f'*32).status,'queued')
     db.delete(db.get(models.NotebookGradeTask,'f'*32));db.commit()
    nb['cells'][0]['source']='\n'.join(['# TASK','answer = 9']);student_file.write_text(json.dumps(nb))
    fourth=scan_once(str(users),str(curr),str(priv),str(snaps),Session,stability_seconds=0)
    self.assertEqual(fourth['queued'],1)
    self.assertTrue(grade_one(Session,str(snaps),str(priv)))
    with Session() as db:
     statuses=sorted(t.status for t in db.scalars(select(models.NotebookGradeTask)))
     self.assertEqual(statuses,['accepted','wrong_answer'])
   finally:
    if old is None:os.environ.pop('CURRICULUM_ROOT',None)
    else:os.environ['CURRICULUM_ROOT']=old
    engine.dispose()

 def test_student_file_symlinks_are_refused(self):
  with tempfile.TemporaryDirectory(prefix='nbgrader-path-') as tmp:
   root=Path(tmp);(root/'stu'/'release').mkdir(parents=True);outside=root/'secret.ipynb';outside.write_text('{}')
   (root/'stu'/'release'/'x.ipynb').symlink_to(outside)
   with self.assertRaises(OSError):read_student_file(str(root),'stu','release','x.ipynb')

if __name__=='__main__':unittest.main()
