"""Local atomic files or one data-only Git ref. Never check out code from the store."""

import hashlib
import json
import os
import re
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path

NAMES = (
    "preferences.md",
    "status.md",
    "goals.md",
    "constraints.md",
    "decisions.md",
    "events.jsonl",
)
LOG = NAMES[-1]
REF = "refs/heads/context/state"
MAX_LOG = 2 * 1024 * 1024
DEFAULT = Path(__file__).resolve().parent / "context"


class StoreError(Exception):
    pass


def check(ok, message):
    if not ok:
        raise StoreError(message)


def bounded(name, size):
    check(size <= (MAX_LOG if name == LOG else 8192), "file exceeds store limit")


def read_files(directory):
    root = Path(directory)
    check(root.is_dir() and not root.is_symlink(), "invalid context directory")
    files = {}
    for name in NAMES:
        path = root / name
        check(not path.is_symlink() and path.is_file(), f"missing or unsafe {name}")
        bounded(name, path.stat().st_size)
        files[name] = path.read_bytes().decode("utf-8")
        if name != LOG:
            check(files[name].strip(), f"empty {name}")
    return files


def version(files):
    raw = json.dumps(files, ensure_ascii=False, sort_keys=True).encode()
    return hashlib.sha256(raw).hexdigest()


class Local:
    def __init__(self, path):
        self.path = path
        self.files = read_files(path)
        self.revision = version(self.files)

    def save(self):
        raw = self.files[LOG].encode()
        bounded(LOG, len(raw))
        with tempfile.NamedTemporaryFile(dir=self.path, delete=False) as tmp:
            pending = Path(tmp.name)
            try:
                tmp.write(raw)
                tmp.flush()
                os.fsync(tmp.fileno())
                tmp.close()
                check(version(read_files(self.path)) == self.revision, "concurrent local change")
                os.replace(pending, self.path / LOG)
            finally:
                pending.unlink(missing_ok=True)
        return version(self.files)


def run(cwd, *args, data=None):
    env = {
        k: v
        for k, v in os.environ.items()
        if k
        not in {
            "GIT_DIR",
            "GIT_INDEX_FILE",
            "GIT_WORK_TREE",
            "GIT_COMMON_DIR",
            "GIT_OBJECT_DIRECTORY",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES",
            "GIT_AUTHOR_NAME",
            "GIT_AUTHOR_EMAIL",
            "GIT_COMMITTER_NAME",
            "GIT_COMMITTER_EMAIL",
        }
    }
    env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        proc = subprocess.run(
            args, cwd=cwd, input=data or b"", capture_output=True, env=env, timeout=30, check=True
        )
    except (OSError, subprocess.SubprocessError):
        raise StoreError("store command failed; check access and reread before retrying") from None
    return proc.stdout.decode("utf-8")


def destination(source, cwd):
    if source.startswith("git:"):
        path = Path(source[4:])
        check(
            path.is_absolute() and path.is_dir(), "expected trusted absolute bare repository path"
        )
        check(
            run(path, "git", "rev-parse", "--is-bare-repository").strip() == "true",
            "expected a bare repository",
        )
        check(run(path, "git", "symbolic-ref", "HEAD").strip() != REF, "ref is default branch")
        return str(path.resolve())
    repo = source[7:]
    check(
        re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9_][a-zA-Z0-9_.-]*", repo),
        "expected github:OWNER/REPO",
    )
    raw = run(
        cwd,
        "gh",
        "api",
        "--hostname",
        "github.com",
        "repos/" + repo,
        "--jq",
        "[.full_name,.visibility,.default_branch]",
    )
    try:
        name, visibility, default = json.loads(raw)
    except (TypeError, ValueError):
        raise StoreError("cannot verify repository metadata") from None
    check(
        isinstance(name, str) and name.lower() == repo.lower() and visibility == "private",
        "shared writes require a private repository with the exact configured name",
    )
    check(
        isinstance(default, str) and default and "refs/heads/" + default != REF,
        "unsafe default branch",
    )
    return "https://github.com/" + repo + ".git"


class Git:
    def __init__(self, cwd, source, seed):
        self.cwd = cwd
        self.source = source
        self.git("init", "--quiet", "--bare")
        self.url = destination(source, cwd)
        self.git("remote", "add", "ledger", self.url)
        self.check_urls()
        self.files = {}
        self.revision = ""
        if seed:
            if source.startswith("github:"):
                check(
                    self.git("ls-remote", self.url, "HEAD").strip(), "initialize private repo first"
                )
            return
        self.git("fetch", "--quiet", "--no-tags", "--depth=1", self.url, REF)
        self.revision = self.git("rev-parse", "FETCH_HEAD").strip()
        entries = self.git("ls-tree", "-rl", self.revision)
        for row in entries.splitlines():
            meta, path = row.split("\t", 1)
            mode, kind, obj, size = meta.split()
            check(
                path in {"context/" + n for n in NAMES} and mode == "100644" and kind == "blob",
                "unexpected data branch contents",
            )
            name = path.split("/")[1]
            bounded(name, int(size))
            self.files[name] = self.git("cat-file", "blob", obj)
            check(name == LOG or self.files[name].strip(), "empty note")
        check(set(self.files) == set(NAMES), "incomplete data branch")

    def check_urls(self):
        for flags in ([], ["--push"]):
            urls = self.git("remote", "get-url", *flags, "--all", "ledger").splitlines()
            check(urls == [self.url], "unexpected Git URL rewrite or additional destination")

    def git(self, *args, data=None):
        return run(
            self.cwd,
            "git",
            "-c",
            "http.followRedirects=false",
            "-c",
            "user.name=Context Ledger",
            "-c",
            "user.email=ledger@example.invalid",
            *args,
            data=data,
        )

    def save(self):
        # Rebuild exclusively from the six permitted flat blobs. Never stage a user's tree.
        for name in NAMES:
            raw = self.files[name].encode()
            bounded(name, len(raw))
            obj = self.git("hash-object", "-w", "--stdin", data=raw).strip()
            self.git("update-index", "--add", "--cacheinfo", "100644", obj, "context/" + name)
        tree = self.git("write-tree").strip()
        parent = ["-p", self.revision] if self.revision else []
        tip = self.git("commit-tree", tree, *parent, "-m", "Record context revision").strip()
        check(self.url == destination(self.source, self.cwd), "destination changed")
        self.check_urls()
        # Exact lease, including an empty lease on seed. tip always extends the expected parent.
        self.git(
            "push",
            "--quiet",
            "--force-with-lease=" + REF + ":" + self.revision,
            "ledger",
            tip + ":" + REF,
        )
        check(
            self.git("ls-remote", self.url, REF).split() == [tip, REF],
            "push may have succeeded; reread before retrying",
        )
        return tip


@contextmanager
def open_store(source=None, write=False, seed=False):
    if source and source.startswith(("git:", "github:")):
        with tempfile.TemporaryDirectory(prefix="ledger-") as cwd:
            yield Git(cwd, source, seed)
        return
    check(not seed, "seed needs an explicit shared store")
    path = DEFAULT if source is None else Path(source)
    check(path.is_absolute() and not path.is_symlink(), "expected absolute data directory")
    lock = path / ".hub-lock"
    if write:
        try:
            lock.mkdir()
        except FileExistsError:
            raise StoreError("another local write holds the lock") from None
    try:
        yield Local(path)
    finally:
        if write:
            lock.rmdir()
