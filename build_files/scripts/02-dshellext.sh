#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only

### script setup

source /config/00-functions
set -ouex pipefail

### sysext build

sysext_pkg_inst() {
    retry pacman -S --noconfirm --needed erofs-utils >/dev/null
    pacman -Qq | sort > /tmp/before

    case $1 in
        noctalia)
            pacman -S --noconfirm --needed noctalia noctalia-greeter >/dev/null
            ;;
        duxshell)
            pacman -S --noconfirm --needed dux-{shell,gop} qt6-multimedia >/dev/null

            id builder &>/dev/null || useradd -m builder
            mkdir -p /etc/sudoers.d
            echo "builder ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/builder

            if ! retry runuser -u builder -- bash -c "yay -S --noconfirm --needed --removemake dux-{greeter,search-bin} >/output/logs/yay.log 2>&1"; then
                cat /output/logs/yay.log
                exit 1
            fi

            userdel builder
            ;;
    esac
}

sysext_build_comp() {
    comm -13 /tmp/before <(pacman -Qq | sort) > /tmp/new

    if [[ ! -s /tmp/new ]]; then
        echo "Nothing got installed."
        exit 1
    fi

    xargs -r -a /tmp/new pacman -Qlq | grep -E '^/(usr|opt)/' | grep -v '/$' | sort -u > /tmp/files
    mkdir -p /out/root{,/usr{/share/tartaria/cherries,/lib/extension-release.d}}

    xargs -r -a /tmp/new pacman -Qlq | grep -E '^/(etc|var)/' | grep -v '/$' \
        | sed 's|^|::warning::not in sysext: |' || true # debug, remove later

    sed 's|^/||' /tmp/files | tr '\n' '\0' \
        | tar -C / --null --no-recursion -T - -cf - \
        | tar -C /out/root -xpf -

    cp -R "/cherries/$1"/* /out/root/usr/share/tartaria/cherries/
    echo "ID=_any" > "/out/root/usr/lib/extension-release.d/extension-release.$1"

    mkfs.erofs -zzstd,19 -C 65536 -E all-fragments,dedupe,fragdedupe=inode -L "sysext-$1" "/out/${1}.raw" /out/root
}

### main logic

main() {
    sysext_pkg_inst "$1"
    sysext_build_comp "$1"
}

main "$1"