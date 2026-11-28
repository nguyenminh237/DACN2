"""Check staged/untracked shareable files without printing credential values. Not a comprehensive secret detector."""
import argparse
from pathlib import Path
import re
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--staged', action='store_true', help='Check only the proposed Git index')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    command = ['git', '-C', str(root), 'ls-files', '-z']
    if not args.staged:
        command += ['--cached', '--others', '--exclude-standard']
    listing = subprocess.check_output(command)
    paths = sorted(set(x.decode('utf-8') for x in listing.split(b'\0') if x))
    local_values = []
    for filename in ('.env', '.env.demo'):
        private = root / 'backend_app' / filename
        if private.exists():
            for line in private.read_text(encoding='utf-8-sig').splitlines():
                key, separator, value = line.partition('=')
                if separator and key in ('DB_PASSWORD', 'MYSQL_ROOT_PASSWORD', 'JWT_SECRET_BASE64', 'GROQ_API_KEY'):
                    value = value.strip()
                    if len(value) >= 12 and not value.startswith('replace_'):
                        local_values.append(value.encode())
    patterns = [rb'gsk_[A-Za-z0-9]{20,}', rb'gh[pousr]_[A-Za-z0-9]{20,}',
                rb'github_pat_[A-Za-z0-9_]{20,}', rb'AKIA[0-9A-Z]{16}',
                rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
                rb'eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{20,}']
    issues = []
    total = 0
    for name in paths:
        path = root / name
        if not path.is_file():
            issues.append((name, 'missing file')); continue
        if any(part in ('target', 'node_modules', '.npm-cache', '.pdf-tools', '.vscode', '.git') for part in Path(name).parts):
            issues.append((name, 'local/generated path must not be shared'))
        if path.name.startswith('.env') and path.name not in ('.env.example', '.env.demo.example'):
            issues.append((name, 'private environment file'))
        data = subprocess.check_output(['git','-C',str(root),'show',':'+name]) if args.staged else path.read_bytes()
        total += len(data)
        if any(value in data for value in local_values):
            issues.append((name, 'matches a local credential value'))
        if any(re.search(pattern, data) for pattern in patterns):
            issues.append((name, 'credential/token/private-key signature detected'))
    if issues:
        for name, reason in issues:
            print(f'REVIEW: {name}: {reason}; value hidden')
        raise SystemExit(1)
    print(f'PASS: {len(paths)} files ({total} bytes); excluded private/build paths and checked credential signatures/local credential matches. No values displayed.')


if __name__ == '__main__':
    main()
