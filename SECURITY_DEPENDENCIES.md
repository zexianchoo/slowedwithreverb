# Dependency remediation evidence

Validated on December 17, 2026 PST (December 18 UTC), macOS arm64,
CPython 3.11.18, in two isolated virtual environments.

## Supplied GitHub alerts

| Alerts | Package | Highest supplied fixed-version floor | Installed |
| --- | --- | --- | --- |
| 12, 10, 9, 8, 7, 4 | yt-dlp | 2026.7.4 | 2026.12.12 |
| 11 | httplib2 | 0.32.0 | 0.32.1 |
| 6 | python-dotenv | 1.2.2 | 1.2.4 |
| 5, 3 | requests | 2.33.0 | 2.34.2 |

All ten vulnerable ranges in the supplied REST inventory are excluded by the
new exact direct pins. No alerts were dismissed. GitHub will only reevaluate
its default-branch dependency graph after these changes are merged.

Official PyPI metadata was checked for version availability and Python support.
The updated yt-dlp requires Python >=3.11. The host's default Python 3.9.6
cannot run that version, so `.python-version` and setup instructions now select
Python 3.11. Existing native audio pins installed successfully on that runtime.

## Transitive compatibility and audit

The entire 38-package resolved runtime graph is pinned and hashed in
`requirements.lock`. Initial exploration of MoviePy 2.2.1 resolved Pillow 11.3.0
because MoviePy 2.2.1 requires Pillow<12. The audit found known vulnerabilities
in that Pillow version. We instead retained the application's MoviePy 1.0.3
API, pinned Pillow 13.0.0 and replaced this application's one MoviePy resize
call with Pillow's supported `Image.Resampling.LANCZOS` implementation. The
real rendering regression confirms this path works without downgrading Pillow.

Final checks:

- A fresh CPython 3.11.18 venv installed all 38 packages from the hash-verified
  lock successfully using `uv pip install --require-hashes -r requirements.lock`.
- `uv pip check` reported all installed packages compatible.
- `pip-audit` 2.10.1 queried the complete pinned lock with
  `--no-deps --disable-pip -r requirements.lock --format json`: **zero known
  vulnerabilities**, with no ignored advisories. `--no-deps` disables extra
  resolution, not auditing: every resolved transitive package is in the lock.
- `python -m unittest discover -s tests -v`: **3 tests passed** in the fresh
  environment, including CLI and uploader imports, the download/extraction API
  contract, real yt-dlp construction, real stereo Pedalboard/SoundFile DSP,
  animated GIF decode/current-Pillow resize, H.264+audio encode and MP4 decode.
- `git diff --check` passed.

Offline tests mock the network download and the existing optional ImageMagick
text renderer only. No account access, downloads of remote media, public
uploads, Redis integration, or OAuth credential issuance were performed.
The new CI workflow repeats the hash-locked install, consistency check and
smoke suite on Python 3.11/Linux, but that hosted workflow has not run locally.

For dependency updates, regenerate the lock from `requirements.txt` on the
supported runtime with `uv pip compile --generate-hashes`, review all changes,
then repeat clean installation, smoke tests and the complete-lock audit.
