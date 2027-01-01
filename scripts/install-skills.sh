#!/bin/sh
# Installs and verifies the local-only third-party skills in .agents/skills.
# The skills are ignored by Git. Run from the repository root.
#
# Behavior:
# - Files are verified with SHA-256 against scripts/skills.sha256, which pins
#   the exact tree of the Blood 0.0.28 skill and the security-audit skill.
# - Existing directories are verified and never overwritten or deleted. A
#   mismatch is reported file by file and leaves the directory untouched.
# - Re-running the script is idempotent: verified skills are reported and kept.
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
dest="$root/.agents/skills"
manifest="$root/scripts/skills.sha256"
mkdir -p "$dest"

if [ ! -f "$manifest" ]; then
    echo "missing manifest: $manifest" >&2
    exit 1
fi

blood_src=${BLOOD_SKILL_SRC:-"$HOME/.blood/toolchains/v0.0.28/share/skill"}
sec_commit=ff8913ca900023b4b50b7d0db54fb9c321d7d29f
sec_sha256=c52022ff392095f9c395cc785596716a69ed387e9a5b55561d2436493a508a1a
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT HUP INT TERM
status=0

# Writes the expected manifest lines for one skill with paths relative to its
# directory (strips the "<skill>/" prefix).
expected_for() {
    skill=$1
    awk -v s="$skill" '
        substr($0, 1, 1) == "#" { next }
        substr($0, 67, length(s) + 1) == s "/" {
            print substr($0, 1, 64) "  " substr($0, 68 + length(s))
        }
    ' "$manifest" > "$2"
    if [ ! -s "$2" ]; then
        echo "error: no manifest entries for $skill" >&2
        return 1
    fi
}

# Verifies an existing skill directory against the pinned manifest.
# Returns 0 when identical, 1 on a mismatch (details printed), 2 if missing.
verify_tree() {
    skill=$1
    dir=$2
    if [ ! -e "$dir" ] && [ ! -L "$dir" ]; then
        return 2
    fi
    if [ -L "$dir" ]; then
        echo "$skill: $dir is a symlink; not following or replacing it" >&2
        return 1
    fi
    if [ ! -d "$dir" ]; then
        echo "$skill: $dir is not a directory; not touching it" >&2
        return 1
    fi
    links=$(find "$dir" -type l -print)
    if [ -n "$links" ]; then
        echo "$skill: symlinks inside $dir are not allowed:" >&2
        printf '%s\n' "$links" >&2
        return 1
    fi
    exp="$work/$skill.expected"
    expected_for "$skill" "$exp"
    bad=0
    if ! (cd "$dir" && sha256sum --quiet -c "$exp") >"$work/$skill.check" 2>&1; then
        echo "$skill: checksum differences in $dir:" >&2
        sed 's/^/  /' "$work/$skill.check" >&2
        bad=1
    fi
    cut -c67- "$exp" | LC_ALL=C sort > "$work/$skill.expected_paths"
    (cd "$dir" && find . -type f -print) | sed 's#^\./##' | LC_ALL=C sort > "$work/$skill.actual_paths"
    extras=$(comm -13 "$work/$skill.expected_paths" "$work/$skill.actual_paths")
    if [ -n "$extras" ]; then
        echo "$skill: extra files not in the pinned manifest under $dir:" >&2
        printf '%s\n' "$extras" | sed 's/^/  /' >&2
        bad=1
    fi
    missing=$(comm -23 "$work/$skill.expected_paths" "$work/$skill.actual_paths")
    if [ -n "$missing" ]; then
        echo "$skill: missing files under $dir:" >&2
        printf '%s\n' "$missing" | sed 's/^/  /' >&2
        bad=1
    fi
    if [ "$bad" -ne 0 ]; then
        echo "$skill: existing directory left unchanged; remove it yourself to reinstall" >&2
        return 1
    fi
    return 0
}

install_verified() {
    skill=$1
    src=$2
    target="$dest/$skill"
    tmp="$dest/.install-$skill.$$"
    rm -rf "$tmp"
    cp -rL "$src" "$tmp"
    # Verify the staged copy against the same manifest before moving it.
    if ! verify_tree "$skill" "$tmp" >/dev/null 2>&1; then
        rm -rf "$tmp"
        echo "$skill: staged copy failed verification; nothing installed" >&2
        return 1
    fi
    if [ -e "$target" ] || [ -L "$target" ]; then
        rm -rf "$tmp"
        echo "$skill: $target appeared while installing; left unchanged" >&2
        return 1
    fi
    mv "$tmp" "$target"
    return 0
}

# --- blood skill (pinned to the Blood 0.0.28 toolchain) ---
blood_dir="$dest/blood"
verified=0
if verify_tree blood "$blood_dir"; then
    verified=1
    echo "blood skill verified at $blood_dir"
else
    rc=$?
    if [ "$rc" -eq 1 ]; then
        status=1
    fi
fi
if [ "$verified" -eq 0 ] && [ ! -e "$blood_dir" ] && [ ! -L "$blood_dir" ]; then
    if [ ! -d "$blood_src" ]; then
        echo "blood skill source not found at $blood_src" >&2
        echo "install Blood 0.0.28 or set BLOOD_SKILL_SRC" >&2
        status=1
    elif verify_tree blood "$blood_src"; then
        if install_verified blood "$blood_src"; then
            echo "installed blood skill from $blood_src"
        else
            status=1
        fi
    else
        echo "blood skill source does not match the pinned manifest; nothing installed" >&2
        status=1
    fi
fi

# --- security-audit skill (pinned commit and archive SHA-256) ---
sec_dir="$dest/security-audit"
verified=0
if verify_tree security-audit "$sec_dir"; then
    verified=1
    echo "security-audit skill verified at $sec_dir"
else
    rc=$?
    if [ "$rc" -eq 1 ]; then
        status=1
    fi
fi
if [ "$verified" -eq 0 ] && [ ! -e "$sec_dir" ] && [ ! -L "$sec_dir" ]; then
    url="https://github.com/cloudflare/security-audit-skill/archive/$sec_commit.tar.gz"
    if ! curl -fsSL "$url" -o "$work/skill.tar.gz"; then
        echo "cannot download security-audit skill" >&2
        status=1
    else
        printf '%s  %s\n' "$sec_sha256" "$work/skill.tar.gz" | sha256sum -c -
        tar -xzf "$work/skill.tar.gz" -C "$work"
        sec_src="$work/security-audit-skill-$sec_commit/skills/security-audit"
        if ! verify_tree security-audit "$sec_src"; then
            echo "downloaded security-audit skill does not match the pinned manifest; nothing installed" >&2
            status=1
        elif install_verified security-audit "$sec_src"; then
            echo "installed security-audit skill at commit $sec_commit"
        else
            status=1
        fi
    fi
fi

if [ "$status" -ne 0 ]; then
    echo "skill verification failed; no existing directory was modified" >&2
    exit 1
fi
echo "done"
