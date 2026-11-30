#!/usr/bin/env python3
"""Local regression: launch the real signed APP without SwiftPM resource bundles."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

app = Path(sys.argv[1]).resolve()
assert app.suffix == '.app'
assert not list(app.rglob('LightX2VAPP_*.bundle'))
with tempfile.TemporaryDirectory(prefix='lightx2v-packaged-startup-') as folder:
    root = Path(folder)

    def launch(package, label, configured=True, expect_probe=True, old_state=False, old_schema=False,
               old_runtimes=False, incomplete_source=False, timeout=40):
        fixture = root / label
        support = fixture / 'support'
        workspace = fixture / 'workspace'
        support.mkdir(parents=True)
        workspace.mkdir()
        marker = fixture / 'probe-ran'
        python = fixture / 'python'
        python.write_text('#!/bin/sh\nprintf probe > "' + str(marker) + '"\nprintf \'LIGHTX2V_ENV:{"python":"3.11.9","architecture":"arm64","mps":true}\\n\'\n')
        python.chmod(0o755)
        if old_state:
            (support / 'workspace.json').write_text(json.dumps({
                'settings': {'repository': '', 'model': '', 'config': '', 'python': str(python), 'workingDirectory': str(workspace)},
                'generations': [], 'creationSettings': {}, 'hasCompletedGeneralSetup': True,
            }))
            (support / 'location.json').write_text('invalid old location')
        original_files = {p: p.read_bytes() for p in support.iterdir() if p.is_file()}
        if configured:
            (support / 'workspace_location.json').write_text(json.dumps({'workingDirectory': str(workspace)}))
            (workspace / 'workspace.json').write_text(json.dumps({
                'settings': {'python': str(python), 'workingDirectory': str(workspace), 'Qwen-Image-2.1-Turbo': {'modelDirectory': '', 'modelDownloadSource': 'huggingFace', 'promptEnhancement': {'enabled': True, 't2iDirectory': '', 'i2iDirectory': ''}}},
                'generations': [], 'creationSettings': {}, 'hasCompletedGeneralSetup': True,
            }))
            if old_schema:
                (workspace / 'workspace.json').write_text(json.dumps({
                    'settings': {'repository': '', 'model': '', 'config': '', 'python': str(python), 'workingDirectory': str(workspace)},
                    'generations': [], 'creationSettings': {}, 'hasCompletedGeneralSetup': True,
                }))
        original_workspace = (workspace / 'workspace.json').read_bytes() if old_schema else None
        installed = workspace / 'runtimes/bundled-LightX2V-acc30da4434bdbf6f3fc825a6ad68d53382d7c70-minimal-v2-llama-b11583'
        source = installed / 'LightX2V-acc30da4434bdbf6f3fc825a6ad68d53382d7c70'
        previous_files = {}
        if old_runtimes:
            for version in ['0.6.0', '19c19614', '0.6.1']:
                previous = workspace / ('runtimes/bundled-LightX2V-' + version + '-minimal-v1-llama-b11583')
                previous.mkdir(parents=True)
                sentinel = previous / 'preserve-sentinel'
                sentinel.write_bytes(b'previous runtime')
                previous_files[sentinel] = sentinel.read_bytes()
        if incomplete_source:
            resources = package / 'Contents/Resources/Bundled'
            manifest = json.loads((resources / 'manifest.json').read_text())
            installed.mkdir(parents=True)
            for archive in manifest:
                subprocess.run(['tar', '-xzf', str(resources / archive), '-C', str(installed)], check=True)
            hashes = {name: entry.get('bundle_sha256', entry['sha256']) for name, entry in manifest.items()}
            (installed / '.bundled-resources.json').write_text(json.dumps(hashes))
            (source / 'lightx2v/infer.py').unlink()
            (source / 'source-sentinel').write_bytes(b'preserve source contents')
            sentinel = installed / 'preserve-sentinel'
            sentinel.write_bytes(b'preserve runtime sibling')
            previous_files[sentinel] = sentinel.read_bytes()
        log = fixture / 'startup.log'
        suite = 'local.lightx2v.packaged-startup.' + root.name + '.' + label
        with log.open('wb') as output:
            process = subprocess.Popen([str(package / 'Contents/MacOS/LightX2VApp')],
                env={**os.environ, 'LIGHTX2V_APP_STATE_DIR': str(support), 'LIGHTX2V_APP_PREFERENCES_SUITE': suite}, stdout=output, stderr=output)
            try:
                if configured and expect_probe:
                    for _ in range(int(timeout * 10)):
                        assert process.poll() is None, log.read_text(errors='replace')
                        if marker.exists():
                            break
                        time.sleep(0.1)
                    assert marker.exists(), 'Packaged APP did not prepare inference resources and reach the Python probe\n' + log.read_text(errors='replace')
                    assert (source / 'lightx2v/infer.py').is_file()
                    source_record = source / '.lightx2v-source.json'
                    if source_record.exists():
                        assert json.loads(source_record.read_text())['directory'] == str(source), 'Downloaded source marker retained a temporary path'
                    assert not (source / 'lightx2v_rl').exists(), 'Packaged source retained RL training files'
                    assert (source / 'lightx2v_kernel/apple/python/lightx2v_kernel_apple/int8_gemm/gemm.py').is_file()
                    assert (installed / 'llama-b11583/llama-completion').is_file()
                    assert all(path.read_bytes() == value for path, value in previous_files.items()), 'Packaged APP changed preserved runtime files'
                    if incomplete_source:
                        backups = list(installed.glob('LightX2V-acc30da4434bdbf6f3fc825a6ad68d53382d7c70-before-repair-*'))
                        assert len(backups) == 1 and (backups[0] / 'source-sentinel').read_bytes() == b'preserve source contents', 'Source repair discarded original source contents'
                time.sleep(3)
                assert process.poll() is None, log.read_text(errors='replace')
                assert 'Fatal error' not in log.read_text(errors='replace')
                if old_schema:
                    assert not marker.exists(), 'Packaged APP accepted the flat model configuration'
                    assert (workspace / 'workspace.json').read_bytes() == original_workspace, 'Packaged APP changed rejected old configuration'
                if old_state:
                    assert not marker.exists(), 'Packaged APP probed an ignored old environment'
                    assert not (workspace / 'outputs').exists(), 'Packaged APP prepared an ignored old workspace'
                    assert not (workspace / 'runtimes').exists(), 'Packaged APP prepared an ignored old workspace'
                    assert all(p.read_bytes() == value for p, value in original_files.items()), 'Packaged APP rewrote ignored old files'
                    assert not (support / 'workspace_location.json').exists(), 'Packaged APP recreated a locator from old files'
                print('PASS packaged APP stays running: ' + label, flush=True)
            finally:
                if process.poll() is None:
                    process.terminate()
                process.wait(timeout=15)
                subprocess.run(['defaults', 'delete', suite], capture_output=True)

    launch(app, 'first-launch', configured=False)
    launch(app, 'first-launch-with-old-files', configured=False, old_state=True)
    launch(app, 'configured-offline-startup')
    launch(app, 'upgrade-old-bundled-runtimes', old_runtimes=True)
    launch(app, 'reject-flat-model-settings', old_schema=True, expect_probe=False)
    broken = root / 'missing-resource.app'
    shutil.copytree(app, broken, symlinks=True)
    (broken / 'Contents/Resources/Bundled/llama-b11583-bin-macos-arm64.tar.gz').unlink()
    subprocess.run(['codesign', '--force', '--deep', '--sign', '-', str(broken)], check=True)
    launch(broken, 'missing-resource-error', expect_probe=False)

    missing_source = root / 'missing-source.app'
    shutil.copytree(app, missing_source, symlinks=True)
    (missing_source / 'Contents/Resources/Bundled/LightX2V-acc30da4434bdbf6f3fc825a6ad68d53382d7c70-minimal.tar.gz').unlink()
    subprocess.run(['codesign', '--force', '--deep', '--sign', '-', str(missing_source)], check=True)
    launch(missing_source, 'download-missing-source', timeout=180)
    launch(app, 'repair-incomplete-source', incomplete_source=True, timeout=180)
