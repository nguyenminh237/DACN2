"""Create separate local demo configuration without displaying or overwriting secrets."""
import argparse
import base64
from pathlib import Path
import secrets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('.env.demo'))
    parser.add_argument('--port', type=int, default=8082)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('port must be 1..65535')
    values = {
        'MYSQL_ROOT_PASSWORD': secrets.token_urlsafe(32),
        'DB_NAME': 'personal_finance_demo',
        'DB_USERNAME': 'finance_demo',
        'DB_PASSWORD': secrets.token_urlsafe(32),
        'JWT_SECRET_BASE64': base64.b64encode(secrets.token_bytes(48)).decode(),
        'DEMO_BIND_ADDRESS': '127.0.0.1',
        'DEMO_PORT': str(args.port),
        'VOICE_PROVIDER': 'stub',
        'GROQ_API_KEY': '',
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        with args.output.open('x', encoding='utf-8', newline='\n') as out:
            out.write('# Private local demo configuration. Do not share or commit.\n')
            out.write(''.join(f'{key}={value}\n' for key, value in values.items()))
        args.output.chmod(0o600)
    except FileExistsError:
        raise SystemExit('File already exists; preserved without changes.')
    print('Created separate demo configuration; no secret values displayed.')


if __name__ == '__main__':
    main()
