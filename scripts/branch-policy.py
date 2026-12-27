#!/usr/bin/env python3
"""Repository-local branch controls; Python 3.10+ and Git 2.55+."""

import argparse
from datetime import datetime, timezone
from functools import cache
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys


PERMANENT = {"main", "develop"}
WORK = re.compile(
    r"^(feature|bugfix|chore|hotfix)/(?:[A-Za-z]+-[0-9]+-)?[a-z0-9]+(?:-[a-z0-9]+){0,2}$"
)
EVENTS = ("prepare-commit-msg", "commit-msg", "reference-transaction", "pre-push")
BYPASS = "R14Z_USER_COMMANDED_BRANCH_BYPASS"
MERGE_HEADER = re.compile(r"^Merge branch '([^']+)' into '([^']+)'$")
SUBJECT = re.compile(r"^(feat|fix|refactor|docs|chore|test)(?:\(((?!TT-)[A-Z]+-\d+)\))?: ([A-Z].*)$")


class PolicyError(ValueError):
    pass


def git(*args: str, allow_missing: bool = False, input: str | None = None) -> str:
    result = subprocess.run(
        ["git", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        check=False, input=input.encode("utf-8") if input is not None else None,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"},
        timeout=30 if args[0] in {"fetch", "ls-remote"} else None,
    )
    if result.returncode:
        if allow_missing and result.returncode == 1:
            return ""
        raise PolicyError(result.stderr.decode("utf-8", errors="replace").strip()[-2000:] or "Git inspection failed")
    return result.stdout.decode("utf-8", errors="replace").strip()


def setting(name: str) -> str:
    return git("config", "--local", "--get", "r14z.branchPolicy." + name, allow_missing=True)


def oid(ref: str) -> str:
    return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")


def ancestor(older: str, newer: str) -> bool:
    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", older, newer],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    if result.returncode not in (0, 1):
        raise PolicyError("Cannot verify ancestry; fetch complete history")
    return result.returncode == 0


def valid_name(name: str) -> None:
    if name not in PERMANENT and not WORK.fullmatch(name):
        raise PolicyError("Use main/develop or feature/, bugfix/, chore/, hotfix/ with an optional "
                          "ticket ID and 1-3 lowercase hyphen-separated keywords")
    git("check-ref-format", "refs/heads/" + name)


def check_sync(main: str, develop: str) -> None:
    if git("rev-parse", "--is-shallow-repository") != "false":
        raise PolicyError("Fetch complete history before checking hotfix synchronization")
    main, develop = oid(main), oid(develop)
    missing = set()
    for line in git("log", "--first-parent", "--merges", "--format=%P", main).splitlines():
        parents = line.split()
        if len(parents) != 2:
            raise PolicyError("Octopus release merges are unsupported")
        if not ancestor(parents[1], develop):
            missing.add(parents[1])
    if missing:
        raise PolicyError("Released source tips missing from develop: " + ", ".join(sorted(missing)))


def check_route(source: str, target: str, head: str, base: str,
                source_project: str | None = None, target_project: str | None = None,
                develop: str = "refs/heads/develop") -> None:
    valid_name(source)
    allowed = (
        target == "main" and (source == "develop" or source.startswith("hotfix/"))
        or target == "develop" and (source == "main" or WORK.fullmatch(source) is not None)
    )
    if not allowed:
        raise PolicyError(f"Forbidden merge route: {source} -> {target}")
    if git("rev-parse", "--is-shallow-repository") != "false":
        raise PolicyError("Fetch complete history before checking a merge route")
    if source in PERMANENT or source.startswith("hotfix/"):
        if (source_project is not None or target_project is not None) and (
            not source_project or source_project != target_project
        ):
            raise PolicyError("Permanent/hotfix sources must belong to the authoritative project")
    head, base = oid(head), oid(base)
    git("merge-base", head, base)
    if source == "develop":
        check_sync(base, head)
    if target == "main" and not ancestor(base, head):
        raise PolicyError("Synchronize current main into the source before promotion/release")
    if target == "main" and source.startswith("hotfix/"):
        source_ref = "refs/heads/" + source
        if source_ref in git("for-each-ref", "--format=%(refname)", source_ref).splitlines():
            for entry in git("reflog", "show", "--format=%gs", source_ref).splitlines():
                renamed = re.fullmatch(r"Branch: renamed refs/heads/(\S+) to refs/heads/(\S+)", entry)
                if renamed and not renamed.group(1).startswith("hotfix/"):
                    raise PolicyError("Renaming ordinary work cannot authorize a hotfix release")
        development = oid(develop)
        common = git("merge-base", "--all", head, development).splitlines()
        if any(not ancestor(commit, base) for commit in common):
            raise PolicyError("Hotfix contains unreleased develop ancestry; isolate the fix from main")
        for line in git("log", "--format=%P", head, "--not", base).splitlines():
            if any(not ancestor(parent, base) for parent in line.split()[1:]):
                raise PolicyError("Hotfix merges may synchronize main only, not unreleased work")


def git_path(name: str) -> Path:
    return Path(git("rev-parse", "--git-path", name))


def mode() -> str:
    value = setting("mode")
    if value not in {"local", "hosted"}:
        raise PolicyError("Branch controls are not installed; run install --mode local|hosted")
    if value == "local" and git("remote"):
        raise PolicyError("A remote now exists; configure hosted mode before integrating")
    return value


def remember_publications(records: list[tuple[str, str]]) -> None:
    updates = {}
    for commit, branch in records:
        updates["refs/r14z/published-tips/" + commit] = commit
        if branch:
            updates["refs/r14z/published-branches/" + branch.encode("utf-8").hex()] = commit
    if updates:
        git("config", "--local", "r14z.branchPolicy.remoteSeen", "true")
        git("update-ref", "--stdin", input="".join(f"update {ref} {tip}\n" for ref, tip in updates.items()))


@cache
def publications() -> list[str]:
    remotes = git("remote").splitlines()
    known = git("for-each-ref", "--format=%(objectname)", "refs/r14z/published-tips").splitlines()
    if not remotes:
        if known or setting("remoteSeen") == "true" or setting("mode") == "hosted":
            raise PolicyError("Publication is unknown after remote removal; restore and verify the remote")
        return []
    git("config", "--local", "r14z.branchPolicy.remoteSeen", "true")
    records = []
    for remote in remotes:
        advertised = [line.split() for line in git("ls-remote", "--heads", "--tags", remote).splitlines()]
        refs = [ref for _, ref in advertised if not ref.endswith("^{}")]
        if refs:
            # Fetch objects only: do not update locked branch or remote-tracking refs.
            git("fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--refmap=",
                "--recurse-submodules=no", "--stdin", remote, input="\n".join(refs) + "\n")
        for tip, ref in advertised:
            if ref.endswith("^{}") or git("cat-file", "-t", tip + "^{}") != "commit":
                continue
            records.append((oid(tip), ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else ""))
    remember_publications(records)
    return git("for-each-ref", "--format=%(objectname)", "refs/r14z/published-tips").splitlines()


def protect_published(old: str, new: str) -> None:
    if git("rev-parse", "--is-shallow-repository") != "false":
        raise PolicyError("Fetch complete history before checking published commits")
    for published in publications():
        shared = git("merge-base", "--all", old, published, allow_missing=True).splitlines()
        if any(not ancestor(commit, new) for commit in shared):
            raise PolicyError("Published history cannot be rewritten; reword unpublished commits only")


def check_rename(source: str, target: str | None = None) -> None:
    if source in PERMANENT:
        raise PolicyError("Permanent branches cannot be renamed")
    if target is not None:
        valid_name(target)
        if target in PERMANENT or source.split("/")[0] != target.split("/")[0]:
            raise PolicyError("Branch renames must preserve their work-branch kind")
    publications()
    upstream = git("config", "--get", f"branch.{source}.merge", allow_missing=True)
    names = {source, upstream.removeprefix("refs/heads/")} - {""}
    published = set(git("for-each-ref", "--format=%(refname)", "refs/r14z/published-branches").splitlines())
    if any("refs/r14z/published-branches/" + name.encode("utf-8").hex() in published for name in names):
        raise PolicyError("Published branch rename requires explicit remote/upstream/PR coordination")


def files_rename(ref: str, tip: str) -> bool:
    temporary = git_path("logs/refs/.tmp-renamed-log")
    if not temporary.is_file() or git_path("logs/" + ref).exists():
        return False
    with temporary.open("rb") as stream:
        stream.seek(max(0, temporary.stat().st_size - 8192))
        lines = stream.read().splitlines()
    fields = lines[-1].split(maxsplit=2) if lines else []
    return len(fields) >= 2 and fields[1].decode("ascii") == tip


def reword_only(old: str, new: str) -> bool:
    pending, seen = [(old, new)], set()
    while pending:
        before, after = pending.pop()
        if before == after or (before, after) in seen:
            continue
        seen.add((before, after))
        left = git("show", "-s", "--format=%T %P", before).split()
        right = git("show", "-s", "--format=%T %P", after).split()
        if left[0] != right[0] or len(left) != len(right):
            return False
        if len(left) > 2:
            before_message = git("show", "-s", "--format=%B", before)
            after_message = git("show", "-s", "--format=%B", after)
            if before_message != after_message:
                old_header = re.fullmatch(r"Merge branch '([^']+)' into (?:'([^']+)'|(\S+))",
                                          before_message.splitlines()[0])
                if not old_header:
                    raise PolicyError("Keep legacy merge labels unchanged when rewording their ancestors")
                expected = (old_header.group(1), old_header.group(2) or old_header.group(3))
                if merge_message(after_message) != expected:
                    raise PolicyError("Rewording a merge must preserve its source and target labels")
        pending.extend(zip(left[1:], right[1:]))
    return True


def merge_message(message: str) -> tuple[str, str]:
    clean = git("stripspace", "--strip-comments", input=message)
    header, _, body = clean.partition("\n\n")
    match = MERGE_HEADER.fullmatch(header)
    if not match:
        raise PolicyError("Use merge header: Merge branch '<source>' into '<target>'")
    source, target = match.groups()
    # Historical labels survive style changes; live refs and routes enforce current naming.
    git("check-ref-format", "refs/heads/" + source)
    git("check-ref-format", "refs/heads/" + target)
    summary = body.splitlines()[0] if body else ""
    subject = SUBJECT.fullmatch(summary)
    if not subject or len(summary) > 50 or summary.endswith("."):
        raise PolicyError("Merge body must begin with a valid conventional subject of at most 50 characters")
    codes = {code for code in re.findall(r"(?:^|[/_-])([A-Z]+-\d+)(?=$|[/_-])", source)
             if not code.startswith("TT-")}
    if len(codes) > 1 or (codes and subject.group(2) not in codes):
        raise PolicyError("Merge body scope must match the source branch's commit code")
    return source, target


def check_integration(source: str, target: str, head: str, base: str) -> None:
    if target in PERMANENT:
        check_route(source, target, head, base)
    else:
        expected = "main" if target.startswith("hotfix/") else "develop"
        if source != expected or not ancestor(head, oid(expected)):
            raise PolicyError(f"Work-branch merges may synchronize {expected} only")


def prepare_message(path: Path) -> None:
    if not git_path("MERGE_HEAD").exists():
        return
    target = git("symbolic-ref", "--quiet", "--short", "HEAD", allow_missing=True)
    if not target:  # Rebase replays retain their original merge messages and topology.
        return
    heads = git_path("MERGE_HEAD").read_text(encoding="ascii").splitlines()
    if len(heads) != 1:
        raise PolicyError("Octopus merges are unsupported")
    message = git("stripspace", "--strip-comments", input=path.read_text(encoding="utf-8"))
    original = git_path("MERGE_MSG").read_text(encoding="utf-8")
    source = None
    for text in (message, original):
        match = re.match(r"^Merge branch '([^']+)'", text)
        if match:
            source = match.group(1)
            break
    if source is None:
        candidates = git("for-each-ref", "--points-at=" + heads[0],
                         "--format=%(refname:lstrip=2)", "refs/heads").splitlines()
        if len(candidates) != 1:
            raise PolicyError("Ambiguous merge source; supply the explicit Merge branch header")
        source = candidates[0]
    if oid("refs/heads/" + source) != heads[0]:
        raise PolicyError("Merge source changed; abort and prepare again")
    if target in PERMANENT and mode() != "local":
        raise PolicyError("Hosted integration requires a PR/MR")
    check_integration(source, target, heads[0], oid("HEAD"))
    header, _, body = message.partition("\n\n")
    if not header.startswith("Merge "):
        body = message
    if not body:
        body = git("log", "--no-merges", "-1", "--format=%s", heads[0])
    result = f"Merge branch '{source}' into '{target}'\n\n{body}\n"
    path.write_text(result, encoding="utf-8", newline="\n")


def check_ref(old: str, new: str, ref: str) -> None:
    if not ref.startswith("refs/heads/"):
        return
    branch = ref[len("refs/heads/"):]
    valid_name(branch)
    deleting = set(new) == {"0"}
    if branch in PERMANENT:
        if deleting:
            raise PolicyError("Permanent branches cannot be deleted or renamed")
        # Forced update-ref may supply zero as old even when the ref exists.
        current = oid(ref)
        if new == current:
            return
        if not ancestor(current, oid(new)):
            protect_published(current, new)
            if not reword_only(current, new):
                raise PolicyError("Permanent history rewording must preserve trees and merge topology")
            return
        if mode() == "hosted":
            remote = setting("remote") or "origin"
            if oid("refs/remotes/" + remote + "/" + branch) != new:
                raise PolicyError("Hosted branches may only fast-forward to their fetched remote tip")
            return
        parents = git("show", "-s", "--format=%P", new).split()
        if len(parents) != 2 or parents[0] != current:
            raise PolicyError("Use a merge commit; direct writes and fast-forwards are forbidden")
        source, target = merge_message(git("show", "-s", "--format=%B", new))
        if target != branch or oid("refs/heads/" + source) != parents[1]:
            raise PolicyError("Merge source/target does not match its parents; abort and prepare again")
        check_integration(source, target, parents[1], current)
    elif deleting:
        current = oid(ref)
        # shortcut: files-backend rename exposes only the old ref, replace when Git offers atomic rename hooks.
        if files_rename(ref, current):
            check_rename(branch)
            return
        if branch.startswith("hotfix/") and not ancestor(current, oid("main")):
            raise PolicyError("Unreleased hotfix deletion/rename requires a direct-user exception")
        if not ancestor(current, oid("develop")):
            raise PolicyError("Integrate work into develop before deleting or renaming its branch")
    elif set(old) == {"0"}:
        valid_name(branch)
        start = "main" if branch.startswith("hotfix/") else "develop"
        if new == oid("refs/heads/" + start):
            return
        if mode() == "hosted":
            remote = setting("remote") or "origin"
            if new == oid("refs/remotes/" + remote + "/" + branch):
                return
        raise PolicyError(f"New {branch} must start at {start}; use the start command")
    else:
        if not ancestor(old, new):
            protect_published(old, new)
            reword_only(old, new)
        parents = git("show", "-s", "--format=%P", new).split()
        start = "main" if branch.startswith("hotfix/") else "develop"
        base = oid("refs/heads/" + start)
        aliases = git("for-each-ref", "--format=%(refname)", "--contains", new, "refs/heads").splitlines()
        if any(other != ref for other in aliases) and not ancestor(new, base):
            raise PolicyError(f"Work cannot be fast-forwarded/reset from another branch; synchronize {start} only")
        if len(parents) > 1 and (
            len(parents) != 2 or not ancestor(parents[1], base)
        ):
            raise PolicyError(f"Work-branch merges may synchronize {start} only")


def hook(event: str, args: list[str]) -> None:
    if os.environ.get(BYPASS):
        return
    if event == "reference-transaction":
        records = [line.split() for line in sys.stdin]
        if any(len(fields) != 3 for fields in records):
            raise PolicyError("Invalid reference transaction")
        if args == ["committed"]:
            remote_records = []
            for _, new, ref in records:
                if ref.startswith("refs/remotes/") and not ref.endswith("/HEAD") and set(new) != {"0"}:
                    for remote in git("remote").splitlines():
                        prefix = f"refs/remotes/{remote}/"
                        if ref.startswith(prefix):
                            remote_records.append((new, ref[len(prefix):]))
                            break
            remember_publications(remote_records)
            return
        if args != ["prepared"]:
            return
        renamed = set()
        for old, new, ref in records:
            if not ref.startswith("refs/heads/") or set(old) != {"0"} or set(new) == {"0"}:
                continue
            for previous, removed, old_ref in records:
                if old_ref == ref or previous != new or set(removed) != {"0"} or not old_ref.startswith("refs/heads/"):
                    continue
                source, target = old_ref[len("refs/heads/"):], ref[len("refs/heads/"):]
                check_rename(source, target)
                renamed.update((ref, old_ref))
        for fields in records:
            if fields[2] not in renamed:
                check_ref(*fields)
    elif event == "prepare-commit-msg":
        prepare_message(Path(args[0]))
    elif event == "commit-msg":
        message = Path(args[0]).read_text(encoding="utf-8")
        if git_path("MERGE_HEAD").exists() or message.startswith("Merge branch"):
            merge_message(message)
    elif event == "pre-push":
        for line in sys.stdin:
            fields = line.split()
            if len(fields) != 4:
                raise PolicyError("Invalid push record")
            if fields[2] in {"refs/heads/main", "refs/heads/develop"}:
                raise PolicyError("Protected branch pushes are forbidden; use a PR/MR")
            if set(fields[1]) != {"0"} and set(fields[3]) != {"0"} and not ancestor(fields[3], fields[1]):
                raise PolicyError("Published history cannot be force-pushed")


def install(selected_mode: str, remote: str) -> None:
    version = re.search(r"(\d+)\.(\d+)", git("--version"))
    if version is None or tuple(map(int, version.groups())) < (2, 55):
        raise PolicyError("Git 2.55+ is required for native multiple-hook support")
    if git("rev-parse", "--show-ref-format") != "files":
        raise PolicyError("Native rename recognition requires Git's files reference backend")
    oid("refs/heads/main")
    oid("refs/heads/develop")
    if selected_mode == "local" and git("remote"):
        raise PolicyError("A repository with a remote requires hosted mode")
    if selected_mode == "hosted" and remote not in git("remote").splitlines():
        raise PolicyError("Configure the authoritative remote before hosted setup")
    configured = git(
        "config", "--type=bool", "--get-regexp",
        r"^hook\.(r14z-branch-)?(prepare-commit-msg|commit-msg|reference-transaction|pre-push)\.enabled$",
        allow_missing=True,
    )
    effective = dict(line.rsplit(" ", 1) for line in configured.splitlines())
    if "false" in effective.values():
        raise PolicyError("A native branch hook is explicitly disabled; setup is incomplete")
    for old_event in ("pre-commit", "pre-merge-commit"):
        if git("config", "--local", "--get-regexp", r"^hook\.r14z-branch-" + old_event + r"\.",
               allow_missing=True):
            git("config", "--local", "--remove-section", "hook.r14z-branch-" + old_event)
    hook_script = Path(git("rev-parse", "--git-common-dir")).resolve() / "r14z-branch-policy.py"
    hook_script.write_bytes(Path(__file__).read_bytes())
    for key, value in (("mode", selected_mode), ("remote", remote)):
        git("config", "--local", "r14z.branchPolicy." + key, value)
    for event in EVENTS:
        key = "hook.r14z-branch-" + event
        command = shlex.join([Path(sys.executable).as_posix(), hook_script.as_posix(), "hook", event])
        git("config", "--local", key + ".command", command)
        git("config", "--local", "--replace-all", key + ".event", event)
        if "r14z-branch-" + event not in git("hook", "list", event):
            raise PolicyError("Native hook registration could not be verified")
    if selected_mode == "hosted":
        git("config", "--local", "r14z.branchPolicy.remoteSeen", "true")
    print("Installed four native branch hooks; existing directory hooks are preserved.")


def prepare(source: str) -> None:
    if mode() != "local":
        raise PolicyError("Hosted integration requires a PR/MR")
    target = git("symbolic-ref", "--quiet", "--short", "HEAD")
    head, base = oid("refs/heads/" + source), oid("HEAD")
    check_route(source, target, head, base)
    if git("status", "--porcelain") or git_path("MERGE_HEAD").exists():
        raise PolicyError("Start with a clean worktree and no merge in progress")
    print(git("merge", "--no-ff", "--no-commit", "refs/heads/" + source))
    print("Merge prepared only. Review the diff and obtain commit approval before committing.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("install")
    setup.add_argument("--mode", required=True, choices=("local", "hosted"))
    setup.add_argument("--remote", default="origin")
    commands.add_parser("start").add_argument("branch")
    commands.add_parser("merge").add_argument("source")
    commands.add_parser("abort")
    route = commands.add_parser("check-route")
    for name in ("source", "target", "head", "base"):
        route.add_argument(name)
    route.add_argument("--source-project")
    route.add_argument("--target-project")
    route.add_argument("--develop", default="refs/heads/develop")
    sync = commands.add_parser("check-sync")
    sync.add_argument("main")
    sync.add_argument("develop")
    callback = commands.add_parser("hook")
    callback.add_argument("event", choices=EVENTS)
    callback.add_argument("args", nargs="*")
    bypass = commands.add_parser("bypass")
    bypass.add_argument("--reason", required=True)
    bypass.add_argument("git_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command == "install":
        install(args.mode, args.remote)
    elif args.command == "start":
        mode()
        valid_name(args.branch)
        if args.branch in PERMANENT or git("status", "--porcelain"):
            raise PolicyError("Start a work branch from a clean worktree")
        git("switch", "-c", args.branch, "main" if args.branch.startswith("hotfix/") else "develop")
    elif args.command == "merge":
        prepare(args.source)
    elif args.command == "abort":
        if not git_path("MERGE_HEAD").exists():
            raise PolicyError("No merge is active; inspect git status and git diff --cached. "
                              "A rejected raw operation may have changed the index/worktree; "
                              "do not discard changes without reviewing ownership and approval")
        git("merge", "--abort")
        git_path("r14z-merge-intent.json").unlink(missing_ok=True)
    elif args.command == "check-route":
        check_route(args.source, args.target, args.head, args.base,
                    args.source_project, args.target_project, args.develop)
    elif args.command == "check-sync":
        check_sync(args.main, args.develop)
    elif args.command == "hook":
        hook(args.event, args.args)
    elif args.command == "bypass":
        arguments = args.git_args[1:] if args.git_args[:1] == ["--"] else args.git_args
        if not args.reason.strip() or not arguments:
            raise PolicyError("A direct user command and its reason are required")
        with git_path("r14z-branch-bypass.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"time": datetime.now(timezone.utc).isoformat(), "reason": args.reason}) + "\n")
        print("WARNING: branch controls bypassed for this directly user-commanded Git operation.", file=sys.stderr)
        result = subprocess.run(["git", *arguments], env={**os.environ, BYPASS: args.reason}, check=False)
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print("Branch policy: " + str(error), file=sys.stderr)
        raise SystemExit(1)
