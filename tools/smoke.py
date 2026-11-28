"""Bounded real-network smoke test for the no-key prototype.

Starts a fresh server with an isolated temporary database, exercises real HTTP
requests, then terminates only the child server it started. No speech or model
provider is called. This is not the in-process browser-test transport.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from uuid import uuid4

import httpx

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timeout', type=float, default=12, help='Startup deadline in seconds, between 1 and 30')
    args = parser.parse_args()
    if not 1 <= args.timeout <= 30:
        parser.error('--timeout must be between 1 and 30 seconds')

    checks: list[str] = []
    result = {'status': 'failed', 'transport': 'real loopback HTTP',
              'speech_recognition': 'not tested: no human microphone input',
              'optional_providers': 'disabled for this check'}
    process = None
    try:
        with tempfile.TemporaryDirectory(prefix='samajhcheck-smoke-') as directory:
            scratch = Path(directory)
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as reservation:
                reservation.bind(('127.0.0.1', 0))
                port = reservation.getsockname()[1]
            base = f'http://127.0.0.1:{port}'
            environment = os.environ.copy()
            for key in ('SARVAM_API_KEY', 'INTERPRETER_API_URL', 'INTERPRETER_API_KEY', 'INTERPRETER_MODEL'):
                environment.pop(key, None)
            environment['SAMJ_DB_PATH'] = str(scratch / 'sessions.sqlite3')
            environment['PYTHONIOENCODING'] = 'utf-8'
            with (scratch / 'server.log').open('w+', encoding='utf-8') as log:
                process = subprocess.Popen(
                    [sys.executable, '-m', 'uvicorn', 'app:app', '--host', '127.0.0.1',
                     '--port', str(port), '--log-level', 'warning'],
                    cwd=ROOT, env=environment, stdout=log, stderr=subprocess.STDOUT,
                )
                try:
                    with httpx.Client(base_url=base, trust_env=False, timeout=2) as client:
                        deadline = time.monotonic() + args.timeout
                        last_error = 'No response yet'
                        while time.monotonic() < deadline:
                            if process.poll() is not None:
                                log.seek(0)
                                raise RuntimeError('Server exited during startup: ' + log.read()[-1500:])
                            try:
                                response = client.get('/api/health', timeout=min(1, max(.1, deadline - time.monotonic())))
                                response.raise_for_status()
                                health = response.json()
                                if health.get('ok'):
                                    break
                            except (httpx.HTTPError, ValueError) as error:
                                last_error = type(error).__name__ + ': ' + str(error)
                            time.sleep(.1)
                        else:
                            raise RuntimeError('Loopback health check did not respond before the startup deadline. '
                                               'This can indicate a managed-sandbox network restriction. Last error: ' + last_error)
                        assert health['interpreter'] == 'guided local interpretation', health
                        assert health['sarvam'] is False, health
                        checks.append('server startup and no-key health')
                        assert client.get('/').status_code == 200
                        assert client.get('/static/app.js').status_code == 200
                        checks.append('HTML and JavaScript served over HTTP')

                        response = client.post('/api/sessions', json={'objective': 'U', 'language': 'en'})
                        response.raise_for_status()
                        session = response.json()
                        sid, token = session['id'], session['token']
                        headers = {'Authorization': 'Bearer ' + token}
                        assert client.get('/api/sessions/' + sid).status_code == 404
                        checks.append('session token required')

                        def submit(current):
                            item = current['item']
                            left, right = Fraction(item['left']), Fraction(item['right'])
                            choice = 'gt' if left > right else 'lt' if left < right else 'eq'
                            text = ('Both are equal because the fractions are identical.' if choice == 'eq'
                                    else 'Fewer equal pieces make a bigger piece.')
                            draft_response = client.post('/api/sessions/' + sid + '/interpretations', headers=headers,
                                json={'text': text, 'selected_answer': choice, 'revision': current['revision'], 'input_mode': 'typed'})
                            draft_response.raise_for_status()
                            draft = draft_response.json()
                            payload = {'draft_id': draft['draft_id'], 'event_id': uuid4().hex,
                                       'revision': current['revision']}
                            committed = client.post('/api/sessions/' + sid + '/answers', headers=headers, json=payload)
                            committed.raise_for_status()
                            return committed.json(), payload

                        session, first_commit = submit(session)
                        assert session['phase'] == 'independent', session
                        replay = client.post('/api/sessions/' + sid + '/answers', headers=headers, json=first_commit)
                        replay.raise_for_status()
                        assert replay.json()['revision'] == session['revision']
                        checks.append('confirmed first answer and idempotent retry')
                        session, _ = submit(session)
                        assert session['phase'] == 'independent' and session['evidence'] is None
                        checks.append('first independent answer does not reveal evidence')
                        session, _ = submit(session)
                        assert session['phase'] == 'evidence', session
                        assert session['evidence']['status'] == 'independent_checks_passed', session
                        assert session['evidence']['correct'] == 2
                        checks.append('complete independent block and final evidence')
                        deletion = client.delete('/api/sessions/' + sid, headers=headers)
                        deletion.raise_for_status()
                        assert deletion.json() == {'deleted': True}
                        assert client.get('/api/sessions/' + sid, headers=headers).status_code == 404
                        checks.append('delete revokes session access')
                        result.update(status='passed', checks=checks)
                finally:
                    if process.poll() is None:
                        process.terminate()
                        try:
                            process.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            process.kill()
                            process.wait(timeout=5)
    except Exception as error:
        result.update(error=str(error), checks=checks)
    finally:
        if process is not None and process.poll() is None:
            process.kill()
            process.wait(timeout=5)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
