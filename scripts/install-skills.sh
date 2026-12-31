#!/bin/sh
# Installs the local-only third-party skills into .agents/skills.
# The skills are ignored by Git. Run from the repository root.
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
dest="$root/.agents/skills"
mkdir -p "$dest"

blood_src=${BLOOD_SKILL_SRC:-"$HOME/.blood/toolchains/v0.0.28/share/skill"}
if [ -d "$blood_src" ]; then
    if [ ! -d "$dest/blood" ]; then
        cp -rL "$blood_src" "$dest/blood"
        echo "installed blood skill from $blood_src"
    else
        echo "blood skill already present at $dest/blood"
    fi
else
    echo "blood skill source not found at $blood_src" >&2
    echo "install Blood 0.0.28 or set BLOOD_SKILL_SRC" >&2
exit 1
fi

sec_commit=ff8913ca900023b4b50b7d0db54fb9c321d7d29f
sec_sha256=c52022ff392095f9c395cc785596716a69ed387e9a5b55561d2436493a508a1a
sec_dir="$dest/security-audit"
if [ ! -d "$sec_dir" ]; then
    tmp=$(mktemp -d)
    trap 'rm -rf "$tmp"' EXIT
    url="https://github.com/cloudflare/security-audit-skill/archive/$sec_commit.tar.gz"
    curl -fsSL "$url" -o "$tmp/skill.tar.gz"
    printf '%s  %s\n' "$sec_sha256" "$tmp/skill.tar.gz" | sha256sum -c -
    tar -xzf "$tmp/skill.tar.gz" -C "$tmp"
    cp -rL "$tmp/security-audit-skill-$sec_commit/skills/security-audit" "$sec_dir"
    echo "installed security-audit skill at commit $sec_commit"
else
    echo "security-audit skill already present at $sec_dir"
fi

echo "done"
