"""Behaviour tests for digest.py on a made-up Claude folder. Run: python3 tests/digest.test.py"""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL=str(Path(__file__).resolve().parent.parent/'skills'/'mine-sessions'/'scripts'/'digest.py')
PY=os.environ.get('PY',sys.executable)
FAKE='glc_'+'aB3dE5fG7h'*8   # invented token
def user(text,at,uid,**k): return dict(type='user',uuid=uid,timestamp=at,cwd='/w/shop-api',gitBranch='main',message=dict(role='user',content=text),**k)
def human(text,at,uid,src='typed',**k): return user(text,at,uid,origin={'kind':'human'},promptSource=src,entrypoint='cli',**k)
def claude(blocks,at,uid): return dict(type='assistant',uuid=uid,timestamp=at,message=dict(role='assistant',content=blocks))
def queued(text,at,did,kind='human'): return dict(type='attachment',uuid='q'+did,timestamp=at,attachment=dict(type='queued_command',prompt=text,delivery_id=did,origin={'kind':kind}))
T='2026-01-0%dT10:%02d:00.000Z'
Q=dict(questions=[dict(question='Ship it?',header='h',multiSelect=False,options=[dict(label='Yes (Recommended)',description='d'),dict(label='No',description='d')]),dict(question='Name?',header='h',multiSelect=False,options=[dict(label='A',description='d')])])
class Digest(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.home=Path(self.t.name).resolve(); self.c=self.home/'.claude'
        p=self.c/'projects'/'-w-shop-api'; p.mkdir(parents=True); self.p=p
        main=[
         human('first request',T%(1,0),'u1'),
         user('<task-notification>done</task-notification>',T%(1,1),'u2',origin={'kind':'task-notification'}),
         user('<task-notification>old log, no origin</task-notification>',T%(1,1),'u3'),
         user('Another Claude session sent a message:\n<agent-message>report</agent-message>',T%(1,1),'u4',isMeta=True,origin={'kind':'peer'}),
         user('This session is being continued from a previous conversation that ran out',T%(1,2),'u5',isCompactSummary=True),
         user('<local-command-stdout>noise-out</local-command-stdout>',T%(1,2),'u6'),
         user('<command-name>/deploy</command-name>\n<command-message>deploy</command-message>\n<command-args>to staging</command-args>',T%(1,3),'u7'),
         human('yes go on',T%(1,4),'u8',src='suggestion_accepted'),
         user('[Request interrupted by user]',T%(1,5),'u9'),
         claude([dict(type='text',text='x'*7000)],T%(1,6),'a1'),
         claude([dict(type='tool_use',id='t1',name='AskUserQuestion',input=Q)],T%(1,7),'a2'),
         dict(type='user',uuid='u10',timestamp=T%(1,8),toolUseResult=dict(questions=[],answers={'Ship it?':'Yes (Recommended)','Name?':'call it Bob'}),message=dict(content=[dict(type='tool_result',tool_use_id='t1',content='Your questions have been answered')])),
         dict(type='api-request-blob',message=dict(content=[dict(type='tool_result',tool_use_id='t1',content='Your questions have been answered')])),
         claude([dict(type='tool_use',id='t2',name='Agent',input=dict(description='map',prompt='b'*6000,model='m',subagent_type='s'))],T%(1,9),'a3'),
         queued('status?',T%(1,10),'d1'), queued('status?',T%(1,10),'d1'), queued('status?',T%(1,40),'d2'),
         queued('<agent-message from="x">hand-back</agent-message>',T%(1,11),'d3','peer'), queued('<task-notification>n</task-notification>',T%(1,11),'d4','task-notification'),
         claude([dict(type='tool_use',id='t3',name='Bash',input={})],T%(1,12),'a4'),
         dict(type='user',uuid='u11',timestamp=T%(1,13),message=dict(content=[dict(type='tool_result',tool_use_id='t3',content="The user doesn't want to proceed with this tool use. To tell you how to proceed, the user said:\nnever touch prod")])),
         human('my token is '+FAKE,T%(3,0),'u12'), human('broken \ud800 text',T%(3,1),'u13')]
        fork=main[:1]+main[9:10]+[human('only in the fork',T%(4,0),'f1')]
        sdk=[user('from a script',T%(4,0),'s1',entrypoint='sdk-cli',promptSource='sdk')]
        for n,recs in(('aaaaaaaa-1',main),('bbbbbbbb-1',fork),('cccccccc-1',sdk),('dddddddd-1',main[:2])):
            (p/(n+'.jsonl')).write_text('not json\n'+'\n'.join(json.dumps(r) for r in recs))
        o=self.c/'projects'/'-w-other'; o.mkdir(); (o/'eeeeeeee-1.jsonl').write_text(json.dumps(human('other project',T%(1,0),'o1')|{'cwd':'/w/other'}))
        (self.c/'paste-cache').mkdir(); (self.c/'paste-cache'/'h1.txt').write_text('cached paste')
        ms=lambda d:1767261600000+d*86400000
        (self.c/'history.jsonl').write_text('\n'.join(json.dumps(r) for r in[
         dict(display='old prompt [Pasted text #1]',project='/w/shop-api',sessionId='gone',timestamp=ms(-60),pastedContents={'1':dict(id=1,type='text',contentHash='h1'),'2':dict(id=2,type='text',contentHash='nope')}),
         dict(display='newer',project='/w/shop-api',sessionId='aaaaaaaa-1',timestamp=ms(0),pastedContents={}),
         dict(display='elsewhere',project='/w/other',sessionId='x',timestamp=ms(0),pastedContents={})]))
    def tearDown(self): self.t.cleanup()
    def run_tool(self,*a,ok=True):
        r=subprocess.run([PY,TOOL,*map(str,a)],capture_output=True,text=True,env={**os.environ,'HOME':str(self.home),'CLAUDE_CONFIG_DIR':'','PYTHONDONTWRITEBYTECODE':'1'})
        self.assertEqual(r.returncode==0,ok,r.stderr); return r
    def read(self,sid,suf):
        f=list(self.out.glob(f'*_{sid}.{suf}.md')); return f[0].read_text() if f else ''
    def go(self,*a): self.out=self.home/'out'; return self.run_tool('--match','shop-api','--out',self.out,*a).stdout
    def test_user_file_holds_only_what_the_user_sent(self):
        self.go(); t=self.read('aaaaaaaa','user')
        for w in('first request','/deploy to staging','### USER-ACCEPTED-A-SUGGESTION'): self.assertIn(w,t)
        for w in('notification','agent-message','continued from','noise-out','interrupted','xxx'): self.assertNotIn(w,t)
    def test_dialog_is_trimmed_and_says_so(self):
        self.go(); t=self.read('aaaaaaaa','dialog')
        self.assertIn('[trimmed here, 7000 characters in the log]',t); self.assertIn('[trimmed here, 6000 characters in the log]',t); self.assertIn('- Q: Ship it?',t); self.assertIn('USER-INTERRUPTED',t)
    def test_answers(self):
        self.go(); t=self.read('aaaaaaaa','answers')
        self.assertIn('ANSWER (picked the recommended option): Yes (Recommended)',t); self.assertIn('ANSWER (own words): call it Bob',t); self.assertIn('REFUSED Bash: never touch prod',t)
        self.assertEqual(t.count('### ANSWER'),2); self.assertEqual(t.count('status?'),2); self.assertNotIn('hand-back',t)
    def test_copies_are_counted_once(self):
        s=self.go(); self.assertNotIn('first request',self.read('bbbbbbbb','user')); self.assertIn('only in the fork',self.read('bbbbbbbb','user'))
        self.assertIn('2 entries it shares with aaaaaaaa',s); self.assertIn('only repeat another session: dddddddd',s); self.assertIn('typed 4,',s.split('Total')[1])
    def test_program_prompts_are_not_typed(self):
        self.go(); self.assertEqual(self.read('cccccccc','user'),''); self.assertIn('SENT-BY-A-PROGRAM',self.read('cccccccc','dialog'))
    def test_dates(self):
        self.go('--since','2026-01-04'); self.assertEqual(self.read('aaaaaaaa','user'),''); self.assertIn('only in the fork',self.read('bbbbbbbb','user'))
    def test_history(self):
        s=self.go('--history'); t=(self.out/'history'/'w-shop-api.prompts.md').read_text()
        self.assertIn('1 of them have no transcript any more',s); self.assertIn('cached paste',t); self.assertIn('[paste 2 was not saved]',t); self.assertEqual(len(list((self.out/'history').iterdir())),1)
    def test_secret_value_never_reaches_the_screen(self):
        s=self.go('--scan-secrets'); self.assertNotIn(FAKE[:12],s); self.assertNotIn(FAKE[:12],(self.out/'INDEX.md').read_text())
        f=next(self.out.glob('*aaaaaaaa.user.md')); n=next(i for i,l in enumerate(f.read_text().split('\n'),1) if FAKE in l)
        self.assertIn(f'{f}:{n}\n',s); self.assertIn('2 places',s)
    def test_git(self):
        (self.home/'.git').mkdir(); r=self.run_tool('--match','shop-api',ok=False); self.assertIn('git repository',r.stderr); self.assertFalse((self.home/'session-mining').exists())
        self.assertIn('WARNING',self.go())
    def test_default_folder_is_outside_and_named(self):
        s=self.run_tool('--match','shop-api').stdout; self.assertIn(str(self.home/'session-mining'),s)
    def test_list_writes_nothing(self):
        b=sorted(self.home.rglob('*')); s=self.run_tool().stdout; self.assertIn('-w-other',s); self.assertEqual(b,sorted(self.home.rglob('*')))
    def test_logs_unchanged(self):
        b={f:f.read_bytes() for f in self.c.rglob('*') if f.is_file()}; self.go('--history','--scan-secrets'); self.assertEqual(b,{f:f.read_bytes() for f in self.c.rglob('*') if f.is_file()})
unittest.main()
