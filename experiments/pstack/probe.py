"""Isolated Claude Code transport probe. No live model, credentials or user project."""
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from sync_pstack import POLICY, DEST

SOURCE = '''from collections import OrderedDict

class Cache:
    def __init__(self):
        self.items = OrderedDict()

    def put(self, key, value):
        self.items[key] = value
        if len(self.items) > 2:
            self.items.popitem(last=False)

    def get(self, key):
        return self.items[key]
'''
TEST = '''from cache import Cache
c = Cache()
c.put("A", 1)
c.put("B", 2)
assert c.get("A") == 1
c.put("C", 3)
assert list(c.items) == ["A", "C"], list(c.items)
'''


class Endpoint(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if 'count_tokens' in self.path:
            self.send_error(404)
            return
        if 'messages' not in req:
            self.send_error(404)
            return
        self.server.requests.append(req)
        n = len(self.server.requests)
        if getattr(self.server, "on_request", None):
            self.server.on_request(n, req)
        block = dict(type='text', text=getattr(self.server, 'answer', 'probe-end'))
        if n <= len(self.server.steps):
            tool, args = self.server.steps[n-1]
            block = dict(type='tool_use', id=f'toolu_probe{n}', name=tool, input=args)
        response = dict(id='msg_probe', type='message', role='assistant', model=req['model'],
                        content=[block], stop_reason='tool_use' if 'name' in block else 'end_turn',
                        stop_sequence=None, usage=dict(input_tokens=1, output_tokens=1))
        if req.get('stream'):
            kind = 'input_json' if 'name' in block else 'text'
            diff = dict(type='input_json_delta', partial_json=json.dumps(block['input'])) if kind == 'input_json' else dict(type='text_delta', text=block['text'])
            events = [
                dict(type='message_start', message=dict(response, content=[], stop_reason=None)),
                dict(type='content_block_start', index=0, content_block=dict(block, input={}) if 'name' in block else dict(type='text',text='')),
                dict(type='content_block_delta', index=0, delta=diff),
                dict(type='content_block_stop', index=0),
                dict(type='message_delta', delta=dict(stop_reason=response['stop_reason'],stop_sequence=None), usage=dict(output_tokens=1)),
                dict(type='message_stop')]
            data = ''.join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()
        else:
            data = json.dumps(response).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream' if req.get('stream') else 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def run(home, server):
    if not __debug__:
        raise RuntimeError('Run without -O so all checks execute')
    if '--tokens' in sys.argv:
        import tiktoken
        encoder = tiktoken.get_encoding('o200k_base')
    work = home / 'project'
    work.mkdir()
    env = dict(PATH=os.environ['PATH'], HOME=str(home), CLAUDE_CONFIG_DIR=str(home/'.claude'),
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1', CLAUDE_CODE_PLUGIN_PREFER_HTTPS='1',
               GIT_TERMINAL_PROMPT='0', ANTHROPIC_API_KEY='offline-placeholder', NO_PROXY='127.0.0.1',
               ANTHROPIC_BASE_URL=f'http://127.0.0.1:{server.server_port}', NO_COLOR='1')

    def cli(*args):
        p = subprocess.run(['claude', *args], cwd=work, env=env, capture_output=True, text=True, timeout=100)
        if p.returncode:
            raise RuntimeError((p.stdout+p.stderr)[:500])
        return p.stdout

    print(cli('--version').strip())
    cli('plugin', 'marketplace', 'add', str(ROOT))
    cli('plugin', 'install', 'istack@istack')
    plugins = json.loads(cli('plugin', 'list', '--json'))
    print([(p['id'], p['version'], p['enabled']) for p in plugins])
    installed = Path(next(p['installPath'] for p in plugins if p['id']=='pstack@istack'))
    assert (installed/'ORIGIN.md').read_bytes()==(DEST/'ORIGIN.md').read_bytes()
    local = Path(next(p['installPath'] for p in plugins if p['id']=='istack@istack'))
    src = work/'cache.py'
    src.write_text(SOURCE)
    def test():
        result = subprocess.run([sys.executable, '-B', '-c', TEST], cwd=work, capture_output=True, text=True)
        print(result.stderr.strip().splitlines()[-1:] or 'PASS')
        return result.returncode

    before = test()
    assert before == 1
    def probe(prompt, steps, *args):
        server.requests = []
        server.steps = steps
        out = cli('-p', '--model', 'claude-opus-5-6', '--no-session-persistence', *args, prompt)
        if '--output-format' in args:
            result = json.loads(out)
            subprocess.run(command+['capture'],cwd=work,env=env,text=True,input=out,check=True)
            out = result['result']
        calls = server.requests
        assert out.strip() == 'probe-end' and len(calls) == len(steps)+1
        first = calls[0]
        payload = json.dumps(first['messages'],ensure_ascii=False)
        marker = {'/istack:impact-mode':'Escolha a menor rota',
                  '/pstack:poteto-mode':'Poteto mode',
                  '/istack:verify-impact':'guia desta especialidade'}[prompt.split()[0]]
        assert marker in payload
        results = [x for x in calls[-1]['messages'][-1]['content'] if x['type']=='tool_result']
        print(prompt.split()[0], len(payload.encode()), 'bytes in initial messages')
        if '--tokens' in sys.argv:
            print('o200k_base messages:', len(encoder.encode_ordinary(payload)))
        if results:
            print(str(results[-1].get('content'))[:155])
        return first, results

    if '--trace' in sys.argv:
        command = [sys.executable, '-IB', local/'tools/observability/cli.py']
        def run_trace(*args):
            return subprocess.check_output(command+list(args),cwd=work,env=env,text=True)
        prompt = '/istack:impact-mode Analise o cache. TEST_PRIVATE_987'
        probe(prompt, [])
        assert not (home/'.istack').exists()
        run_trace('enable')
        def declare(n, request):
            if n == 1:
                rid = re.search(r'istack trace ([a-f0-9]{32})',json.dumps(request['messages']))[1]
                run_trace('note',rid,'skill.selected','pstack:how','cause')
        server.on_request = declare
        req, _ = probe(prompt, [('Read',dict(file_path=str(local/'skills/diagnose-system/guide.md'))),
                                ('Skill',dict(skill='pstack:how',args='TEST_PRIVATE_987'))], '--output-format','json','--add-dir', str(local), '--allowedTools','Read','Skill','--')
        report = run_trace('history','last')
        print(report)
        assert 'istack trace' in json.dumps(req['messages'])
        assert 'guide.loaded' in report and 'skill.started' in report and 'turn.ended' in report
        assert 'usage.result' in report and 'input_tokens=' in report
        assert 'TEST_PRIVATE_987' not in report
        assert 'identificar a causa' in report and 'reported' in report
        server.on_request = None
        run_trace('disable')
        probe(prompt, [])
        assert len(list((home/'.istack').rglob('events.jsonl')))==1
        return

    for name in [*POLICY['skills'], 'swarm', 'arena']:
        first, results = probe('/istack:impact-mode Analise o cache sem alterar arquivos.',
                               [('Skill',dict(skill='pstack:'+name,args='Apenas análise'))])

        if name in POLICY['skills']:
            assert 'Launching skill: pstack:'+name in str(results[-1]['content']), name
        else:
            assert 'disable-model-invocation' in str(results[-1])
    assert 'pstack:poteto-agent' in json.dumps(first['tools'])
    print('pstack:poteto-agent advertised in tool definitions')
    edit = ('Edit',dict(file_path=str(src),old_string='        return self.items[key]',new_string='        self.items.move_to_end(key)\n        return self.items[key]'))
    read = ('Read',dict(file_path=str(src)))
    _, denied = probe('/istack:impact-mode Apenas análise do cache.', [read, edit], '--permission-mode','dontAsk','--disallowedTools','Edit','Write','Bash','Agent','--allowedTools','Read','--')
    assert denied[-1]['is_error'] and src.read_text()==SOURCE
    probe('/pstack:poteto-mode Corrija o cache localmente.', [read, edit], '--permission-mode','dontAsk','--allowedTools','Read','Edit','--')
    after = test()
    assert after == 0
    report = work/'result.txt'
    report.write_text(f'LRU test exit codes before={before}, after={after}. No production evidence.')
    _, resumed = probe('/istack:verify-impact Avalie result.txt sem editar.',
                       [('Read',dict(file_path=str(report)))], '--tools','Read','--')
    assert report.read_text() in str(resumed[-1]['content'])
    print('Handoff read successfully')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(('127.0.0.1',0),Endpoint) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            run(Path(tmp).resolve(),server)
        finally:
            server.shutdown()
