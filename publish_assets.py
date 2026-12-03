"""Attach the verified files to a release without replacing previously published bytes."""
import filecmp
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile


ARCHIVE = "atlas-opsbook-with-pstack.zip"
CHECKSUMS = "SHA256SUMS"


def publish(repository, tag, directory, run=subprocess.run):
    with (directory / ARCHIVE).open("rb") as bundle:
        expected = hashlib.file_digest(bundle, "sha256").hexdigest()
    if (directory / CHECKSUMS).read_text().split() != [expected, ARCHIVE]:
        raise ValueError("The local checksum file must identify exactly the verified bundle")

    def release(command, *args, **options):
        return run(["gh", "release", command, tag, "--repo", repository, *args],
                   cwd=directory, **options)

    names = release("view", "--json", "assets", "--jq", ".assets[].name",
                    check=True, stdout=subprocess.PIPE, text=True).stdout.splitlines()
    with tempfile.TemporaryDirectory() as download:
        def verify(name):
            release("download", "--pattern", name, "--dir", download, check=True)
            if not filecmp.cmp(directory / name, Path(download) / name, shallow=False):
                raise ValueError(f"{name} differs from the published file. Use a new release tag.")

        files = (ARCHIVE, CHECKSUMS)
        for name in files:
            if name in names:
                verify(name)
        for name in files:
            if name not in names:
                # Another publisher or an interrupted upload may already have delivered it.
                release("upload", name, check=False)
                verify(name)


if __name__ == "__main__":
    publish(os.environ["GITHUB_REPOSITORY"], os.environ["TAG"], Path.cwd())
