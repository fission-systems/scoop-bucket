# Fission Scoop bucket

[Scoop](https://scoop.sh) bucket for `fission_cli`, the [Fission](https://github.com/fission-systems/Fission) binary analysis CLI (Windows x86-64).

```powershell
scoop bucket add fission https://github.com/fission-systems/scoop-bucket
scoop install fission/fission-cli
fission_cli --version
```

`bucket/fission-cli.json` is the manifest Fission's release builds and smoke-installs (`fission-cli.scoop.json` on each release). When Fission publishes a release, `.github/workflows/update.yml` takes that manifest, checks it against the tag and the release's `SHA256SUMS` (`scripts/bucket.py`; never an older version), installs it with Scoop on Windows, checks that `fission_cli --version` reports the tag and the release's commit, and only then commits it. Do not edit the manifest by hand; fix it in Fission's `cd.yml`.

License: Apache-2.0
