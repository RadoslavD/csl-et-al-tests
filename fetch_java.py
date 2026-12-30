"""Download the pinned Java dependencies from Maven Central. Run once."""
import hashlib
from pathlib import Path
from urllib.request import urlopen

root = Path(__file__).resolve().parent
(root / "jars").mkdir(exist_ok=True)
for line in (root / "java-lock.txt").read_text().splitlines():
    group, artifact, version, digest = line.split()
    url = (f"https://repo.maven.apache.org/maven2/{group.replace('.', '/')}/"
           f"{artifact}/{version}/{artifact}-{version}.jar")
    print(url)
    with urlopen(url, timeout=60) as stream:
        data = stream.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit(f"Checksum mismatch for {artifact}")
    (root / "jars" / f"{artifact}.jar").write_bytes(data)
