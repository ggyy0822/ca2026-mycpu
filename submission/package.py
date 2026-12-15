#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Package existing submission evidence without rerunning models or changing stamps."""
import csv
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/submission/20261215'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def read_json(path):
    return json.loads((ROOT / path).read_text())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = read_json('submission/manifest.json')
    compact = set()
    records = []

    def add(path, expected=None):
        path = Path(path)
        if not path.is_absolute():
            path = ROOT / path
        path = path.resolve()
        relative = path.relative_to(ROOT)
        if not path.is_file():
            raise RuntimeError(f'Missing evidence: {relative}')
        if expected and digest(path) != expected:
            raise RuntimeError(f'Changed evidence: {relative}')
        compact.add(relative)
        return relative.as_posix()

    for group in ('fresh_program_checks', 'existing_full_test_and_lint_records', 'existing_other_checks'):
        for item in manifest[group]:
            path = add(item['log'], item.get('sha256'))
            records.append({'group': group, 'name': item.get('name', item.get('label')),
                            'verdict': item.get('verdict', 'see original log'),
                            'exit_code': item.get('exit_code', ''), 'path': path,
                            'command': json.dumps(item.get('command', []), ensure_ascii=False)})
    for item in manifest['fresh_other_logs']:
        add(item['path'], item['sha256'])
    for item in manifest['files']:
        add(item['path'], item['sha256'])
    for name in ('test-riscv-tests.log', 'test-riscv-tests-sra.log'):
        path = add('build/validation/t1/' + name)
        records.append({'group': 'prior_T1_ISA_record', 'name': name,
                        'verdict': 'see original log; sra mutant must fail',
                        'exit_code': '', 'path': path, 'command': ''})
    for directory in ('reports', 'notes', 'submission'):
        for path in (ROOT / directory).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts:
                add(path)
    for path in ROOT.glob('software/programs/report-*/*'):
        if path.is_file():
            add(path)
    for path in [ROOT / 'README.md', ROOT / 'AGENTS.md', ROOT / 'STUDENT_ID', *ROOT.glob('[1-5]-*/README.md')]:
        add(path)
    benchmarks = []
    for task in range(1, 6):
        path = ROOT / f'build/bench/t{task}.csv'
        add(path)
        with path.open(newline='') as stream:
            rows = list(csv.DictReader(stream))
        if not rows:
            raise RuntimeError(f'Empty benchmark: {path}')
        benchmarks.append({'task': task, 'path': str(path.relative_to(ROOT)), 'rows': len(rows),
                           'sha256': digest(path)})
    act4 = list((ROOT / 'build/act4/run').glob('*/summary.log'))
    required = {'mycpu-t3', 'mycpu-t4-stall', 'mycpu-t4-forward', 'mycpu-t4-earlybranch', 'mycpu-t5-forward'}
    if not required.issubset({path.parent.name for path in act4}):
        raise RuntimeError('Missing required ACT4 summary')
    for path in act4:
        add(path)
    for name in ('diagnosis.json', 'main-ci-success.json', 'main-ci-success.log', 'ci-49496696585-failed.log'):
        add('build/validation/actions-diagnosis-20261215/' + name)

    raw = read_json('reports/evidence/artifact-manifest.json')
    for item in raw:
        path = ROOT / item['path']
        if not path.is_file() or digest(path) != item['sha256']:
            raise RuntimeError(f'Missing or changed raw artifact: {path}')
    inventory = []

    def archive(name, paths):
        destination = OUT / name
        with zipfile.ZipFile(destination, 'w', zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as archive_file:
            for relative in sorted(set(paths)):
                path = ROOT / relative
                archive_file.write(path, str(relative))
                inventory.append({'archive': name, 'path': str(relative), 'bytes': path.stat().st_size,
                                  'sha256': digest(path)})
        with zipfile.ZipFile(destination) as archive_file:
            if archive_file.testzip() is not None:
                raise RuntimeError(f'Archive CRC validation failed: {name}')
        print(f'{name}: {destination.stat().st_size:,} bytes', flush=True)

    with (OUT / 'test-index.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=['group', 'name', 'verdict', 'exit_code', 'path', 'command'])
        writer.writeheader()
        writer.writerows(records)
    (OUT / 'benchmark-index.json').write_text(json.dumps(benchmarks, indent=2) + '\n')
    # Preserve both histories and notes for provenance; this is an ordinary Git bundle, not a trace bundle.
    bundle = OUT / 'repository-history.bundle'
    subprocess.run(['git', 'bundle', 'create', str(bundle), 'main',
                    'codex/backup-before-ci-message-fix-20261215', 'refs/notes/mycpu-review'], cwd=ROOT, check=True)
    subprocess.run(['git', 'bundle', 'verify', str(bundle)], cwd=ROOT, check=True, capture_output=True)
    archive('submission-materials.zip', compact)
    archive('raw-measurement-evidence.zip', [Path(item['path']) for item in raw])
    (OUT / 'file-manifest.json').write_text(json.dumps(inventory, indent=2) + '\n')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    (OUT / 'README.md').write_text(f'''# 繳交附件索引

程式基準：{manifest['implementation_commit']}。封裝時 HEAD：{head}。
本次文件更新尚未提交時，以資料包內的 README／manifest 為準。

- submission-materials.zip：報告、未修改的預測副本、來源清單、原始測試 log、T1～T5 benchmark CSV、ACT4 摘要及 CI 紀錄。
- raw-measurement-evidence.zip：reports/evidence/artifact-manifest.json 所列原始資料，含 FST、retire、obs 及實驗產物。
- repository-history.bundle：目前 main、舊歷史備份及 review notes；保留原始 SHA 的查找能力。
- test-index.csv：歷史完整測試、本輪補跑與預期失敗 mutant 的索引；不是新的測試結果。
- benchmark-index.json：五份 CSV 的列數與 SHA256。
- file-manifest.json：兩個 ZIP 的逐檔大小與 SHA256；SHA256SUMS 驗證外層附件。

將兩個 ZIP 解壓到同一個目錄，以維持 reports/ 到 build/ 的相對連結。
一般資料包未附原始波形時，指向原始資料的連結需等第二包解壓後才能開啟。
來源與 notebook 的完整內容可由 Git bundle 或 GitHub 取得；本包沒有證明 notebook 全部執行過。

本人仍需：依 handout 完成每任務 HackMD 與正式送出，核對每任務至少兩個 exercise 的本人逐週期解釋，
確認附件分享權限與大小限制，說明 T5 Q1 預測先後限制、T3 Q2 粗估限制，準備離線現場答辯。
原始預測、錯誤估計與 trace stamp 未改寫；重新對照 SHA 請見 submission/commit-map.md。
''')
    outputs = [path for path in OUT.iterdir() if path.is_file() and path.name != 'SHA256SUMS']
    (OUT / 'SHA256SUMS').write_text(''.join(f'{digest(path)}  {path.name}\n' for path in sorted(outputs)))
    print(f'Validated {len(inventory)} archived files; output: {OUT}', flush=True)


if __name__ == '__main__':
    main()
