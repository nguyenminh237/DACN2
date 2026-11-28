"""Seed two NEW demo accounts through HTTP and verify the handoff flow. Never resets a database."""
import argparse
from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
import secrets
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import uuid
import wave
import re


def sanitize(value):
    if isinstance(value, dict):
        return {k: 'redacted' if k in ('accessToken', 'refreshToken', 'transcript') else sanitize(v) for k, v in value.items()}
    if isinstance(value, list):
        return [sanitize(x) for x in value]
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default='http://localhost:8082')
    parser.add_argument('--output-dir', type=Path, default=Path('target/t11-demo'))
    parser.add_argument('--evidence-file', type=Path, default=Path('target/t11-http-examples.json'))
    parser.add_argument('--voice-mode', choices=['stub', 'groq'], default='stub')
    parser.add_argument('--audio', type=Path, help='Real WAV required only for an explicitly requested live Groq check')
    args = parser.parse_args()
    url = urlsplit(args.base_url)
    if url.scheme not in ('http', 'https') or not url.netloc or url.username or url.password or url.query or url.fragment or url.path not in ('', '/'):
        parser.error('base-url must be an HTTP(S) origin without credentials, path, query or fragment')
    if args.voice_mode == 'groq' and (args.audio is None or not args.audio.is_file()):
        parser.error('--voice-mode groq requires --audio with a real WAV recording')
    run = uuid.uuid4().hex[:12]
    folder = args.output_dir / run
    folder.mkdir(parents=True, exist_ok=False)
    credentials = [{'email': f't11-{run}-{name}@example.test', 'password': 'Demo!' + secrets.token_urlsafe(24)} for name in ('a', 'b')]
    private = folder / 'credentials.json'
    private.write_text(json.dumps({'accounts': credentials}, indent=2) + '\n', encoding='utf-8')
    private.chmod(0o600)
    samples = []
    today = datetime.now(timezone(timedelta(hours=7))).date()
    month = today.strftime('%Y-%m')

    def call(method, path, body=None, token=None, key=None, expected=200, content_type='application/json'):
        headers = {'Accept': 'application/json'}
        if token:
            headers['Authorization'] = 'Bearer ' + token
        if key:
            headers['Idempotency-Key'] = key
        payload = body if isinstance(body, bytes) else None if body is None else json.dumps(body, ensure_ascii=False).encode()
        if payload is not None:
            headers['Content-Type'] = content_type
        request = Request(args.base_url.rstrip('/') + path, data=payload, headers=headers, method=method)
        try:
            response = urlopen(request, timeout=65)
        except HTTPError as error:
            response = error
        with response:
            status = response.status if hasattr(response, 'status') else response.code
            data = response.read(2 * 1024 * 1024)
            result = json.loads(data) if data else None
            trace = response.headers.get('X-Trace-Id')
        assert trace and re.fullmatch(r'[0-9a-f-]{36}', trace), 'Missing trace header'
        canonical = re.sub(r'/(wallets|transactions|goals)/[0-9]+', r'/\1/{id}', path.split('?')[0])
        samples.append({'method': method.lower(), 'path': canonical, 'status': status, 'body': sanitize(result)})
        if status != expected:
            raise RuntimeError(f'{method} {canonical}: expected HTTP {expected}, received {status}; no response content displayed')
        return result

    def create(path, body, token, key=None):
        return call('POST', path, body, token, key or str(uuid.uuid4()), expected=201)

    def audio(hint=None):
        if args.audio:
            wav = args.audio.read_bytes()
        else:
            output = io.BytesIO()
            with wave.open(output, 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(bytes(32000))
            wav = output.getvalue()
        boundary = 'demo-' + uuid.uuid4().hex
        body = f'--{boundary}\r\nContent-Disposition: form-data; name="audio"; filename="audio.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode() + wav + b'\r\n'
        if hint:
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="walletId"\r\n\r\n{hint}\r\n'.encode()
        return body + f'--{boundary}--\r\n'.encode(), f'multipart/form-data; boundary={boundary}'

    passed = False
    try:
        assert call('GET', '/actuator/health') == {'status': 'UP'}
        for i, account in enumerate(credentials):
            call('POST', '/api/v1/auth/register', {**account, 'displayName': 'Demo ' + ('A' if i == 0 else 'B')}, expected=201)
        call('POST', '/api/v1/auth/register', {**credentials[0], 'displayName': 'Duplicate'}, expected=409)
        call('POST', '/api/v1/auth/login', {**credentials[1], 'password': 'incorrect-demo-input'}, expected=401)
        a = call('POST', '/api/v1/auth/login', credentials[0])
        b = call('POST', '/api/v1/auth/login', credentials[1])
        token, other = a['accessToken'], b['accessToken']
        assert call('GET', '/api/v1/me', token=token)['walletSetupRequired'] is True
        wallets = [create('/api/v1/wallets', {'name': name, 'kind': kind, 'openingBalance': amount}, token) for name, kind, amount in (
            ('BIDV', 'REGULAR', '300000'), ('MB', 'REGULAR', '500000'), ('Tiền mặt', 'REGULAR', '200000'), ('Tiết kiệm', 'SAVINGS', '0'))]
        bidv, mb, cash, savings = [w['id'] for w in wallets]
        create('/api/v1/wallets', {'name': 'Private B', 'kind': 'REGULAR', 'openingBalance': '20000'}, other)
        assert call('GET', '/api/v1/me', token=token)['walletSetupRequired'] is False
        call('GET', '/api/v1/wallets', token=token)
        detail = call('GET', f'/api/v1/wallets/{bidv}', token=token)
        call('PATCH', f'/api/v1/wallets/{bidv}', {'name': 'BIDV Demo', 'version': detail['version']}, token)
        call('GET', '/api/v1/categories', token=token)
        initial = call('GET', f'/api/v1/overview?month={month}', token=token)
        assert initial['totals']['balance'] == '1000000', 'Initial balance differs'
        payload = {'walletId': bidv, 'type': 'EXPENSE', 'amount': '50000', 'categoryCode': 'FOOD', 'occurredOn': str(today), 'note': 'Demo lunch', 'source': 'MANUAL'}
        key = str(uuid.uuid4()); expense = create('/api/v1/transactions', payload, token, key)
        assert create('/api/v1/transactions', payload, token, key) == expense, 'Replay differs'
        call('POST', '/api/v1/transactions', {**payload, 'amount': '60000'}, token, key, expected=409)
        call('POST', '/api/v1/transactions', {**payload, 'amount': '999999999'}, token, str(uuid.uuid4()), expected=409)
        call('GET', f"/api/v1/transactions/{expense['id']}", token=token)
        patch = {k: v for k, v in payload.items() if k != 'source'}
        updated = call('PATCH', f"/api/v1/transactions/{expense['id']}", {**patch, 'amount': '60000', 'version': expense['version']}, token)
        call('PATCH', f"/api/v1/transactions/{expense['id']}", {**patch, 'version': expense['version']}, token, expected=409)
        call('DELETE', f"/api/v1/transactions/{expense['id']}?version={updated['version']}", token=token, expected=204)
        expense = create('/api/v1/transactions', payload, token)
        call('GET', '/api/v1/transactions?page=0&size=20', token=token)
        transfer = create('/api/v1/transfers', {'sourceWalletId': mb, 'destinationWalletId': savings, 'amount': '100000', 'occurredOn': str(today), 'note': 'Demo savings'}, token)
        call('GET', '/api/v1/transfers', token=token)
        goal_form = {'walletId': savings, 'name': 'Demo goal', 'targetAmount': '200000', 'deadline': str(today + timedelta(days=30))}
        goal = create('/api/v1/goals', goal_form, token)
        goal = call('PATCH', f"/api/v1/goals/{goal['id']}", {k: v for k,v in {**goal_form, 'name': 'Demo goal updated', 'version': goal['version']}.items() if k != 'walletId'}, token)
        entry = f"/api/v1/goals/{goal['id']}/entries"
        create(entry, {'type': 'ALLOCATE', 'amount': '40000', 'note': None}, token)
        create(entry, {'type': 'RELEASE', 'amount': '10000'}, token)
        call('POST', f"/api/v1/goals/{goal['id']}/archive", {'version': goal['version']}, token, expected=409)
        create(entry, {'type': 'RELEASE', 'amount': '30000'}, token)
        goal = call('POST', f"/api/v1/goals/{goal['id']}/archive", {'version': goal['version']}, token)
        goal = call('POST', f"/api/v1/goals/{goal['id']}/restore", {'version': goal['version']}, token)
        create(entry, {'type': 'ALLOCATE', 'amount': '30000'}, token)
        call('GET', '/api/v1/goals', token=token)
        assert call('GET', f"/api/v1/goals/{goal['id']}", token=token)['currentAmount'] == '30000'
        assert len(call('GET', entry, token=token)['items']) == 4
        call('GET', entry, token=token)
        call('GET', '/api/v1/goals', token=token)
        assert call('GET', f"/api/v1/goals/{goal['id']}", token=token)['currentAmount'] == '30000'
        empty = create('/api/v1/wallets', {'name': 'Closed demo', 'kind': 'REGULAR', 'openingBalance': '0'}, token)
        call('POST', f"/api/v1/wallets/{empty['id']}/close", {'version': empty['version']}, token)
        call('POST', f'/api/v1/wallets/{mb}/close', {'version': 0}, token, expected=409)
        call('GET', '/api/v1/activities', token=token)
        final = call('GET', f'/api/v1/overview?month={month}', token=token)
        assert final['totals'] == {'balance': '950000', 'allocated': '30000', 'available': '920000', 'currency': 'VND'}, 'Final totals differ'
        report = call('GET', f'/api/v1/reports/monthly?month={month}', token=token)
        assert report['income'] == '0' and report['expense'] == '50000' and report['net'] == '-50000', 'Report includes transfer/allocation'
        for path in (f'/api/v1/wallets/{bidv}', f"/api/v1/transactions/{expense['id']}", f"/api/v1/goals/{goal['id']}", f'/api/v1/reports/monthly?month={month}&walletId={bidv}'):
            call('GET', path, token=other, expected=404)
        wav, mime = audio(bidv)
        voice = call('POST', '/api/v1/voice/parse', wav, token, expected=503 if args.voice_mode == 'stub' else 200, content_type=mime)
        if args.voice_mode == 'stub':
            assert voice['code'] == 'VOICE_UNAVAILABLE'
        assert call('GET', f'/api/v1/overview?month={month}', token=token)['totals'] == final['totals'], 'Voice changed money'
        rotated = call('POST', '/api/v1/auth/refresh', {'refreshToken': a['refreshToken']})
        call('POST', '/api/v1/auth/refresh', {'refreshToken': a['refreshToken']}, expected=401)
        call('GET', '/api/v1/me', token=rotated['accessToken'], expected=401)
        call('POST', '/api/v1/auth/logout', token=other, expected=204)
        call('GET', '/api/v1/me', token=other, expected=401)
        passed = True
    finally:
        evidence = {'contractVersion': '1.1.0', 'tokensRedacted': True, 'source': 'T11 Python HTTP smoke against packaged demo; not Android', 'samples': samples}
        (folder / 'http-examples.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        args.evidence_file.parent.mkdir(parents=True, exist_ok=True)
        args.evidence_file.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        (folder / 'summary.json').write_text(json.dumps({'passed': passed, 'baseUrl': args.base_url, 'voiceMode': args.voice_mode, 'androidVerified': False, 'responses': len(samples), 'runId': run}, indent=2) + '\n', encoding='utf-8')
        print('PASS' if passed else 'FAILED', '- evidence directory:', folder)
        print('Account credentials are in credentials.json locally; no passwords/tokens displayed.')


if __name__ == '__main__':
    try:
        main()
    except (AssertionError, RuntimeError, URLError, OSError, ValueError, KeyError) as error:
        # Avoid echoing request/response bodies, transcript, credentials, or tokens in error traces.
        print('Smoke failed:', type(error).__name__, '- inspect the sanitized evidence and backend status.')
        raise SystemExit(1)
