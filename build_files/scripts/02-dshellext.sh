#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only

### script setup

source /config/00-functions
exec > >(sed -u "s/^/[$1] /") 2>&1
set -ouex pipefail

### sysext build

sysext_pkg_inst() {
    retry pacman -S --noconfirm --needed erofs-utils >/dev/null
    pacman -Qq | sort > /tmp/before

    case $1 in
        noctalia)
            retry pacman -S --noconfirm --needed noctalia noctalia-greeter >/dev/null
            ;;
        duxshell)
            retry pacman -S --noconfirm --needed dux-{shell,gop} qt6-multimedia >/dev/null

            id builder &>/dev/null || useradd -m builder
            mkdir -p /etc/sudoers.d
            echo "builder ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/builder

            if ! retry runuser -u builder -- bash -c "yay -S --noconfirm --needed --removemake dux-{greeter,search-bin} >/output/logs/yay.log 2>&1"; then
                cat /output/logs/yay.log
                exit 1
            fi
            ;;
    esac
}

sysext_build_comp() {
    mkdir -p /out/root{,/usr{/share/tartaria/cherries,/lib/extension-release.d}}

    comm -13 /tmp/before <(pacman -Qq | sort) > /tmp/new
    [[ -s /tmp/new ]] || { echo "Nothing got installed for $1" >&2; exit 1; }

    xargs -r -a /tmp/new pacman -Qlq | grep -E '^/(usr|opt)/' | grep -v '/$' | sort -u > /tmp/files
    xargs -r -d '\n' -a /tmp/files stat --printf '%n\0' -- 2>/dev/null | sed -z 's|^/||' > /tmp/files.null || true

    tar -C / --null --no-recursion -T /tmp/files.null -cf - | tar -C /out/root -xpf -

    retry git clone -b "$IMAGE_CHANNEL" https://github.com/tartaria-dev/cherrybush /cherries
    cp -R "/cherries/$1"/* /out/root/usr/share/tartaria/cherries/
    rm -rf /cherries
    
    echo "ID=_any" > "/out/root/usr/lib/extension-release.d/extension-release.$1"

    mkfs.erofs -zzstd,19 -C65536 -Eall-fragments,fragdedupe=inode -T0 -Uclear -L "sysext-$1" "/out/${1}.raw" /out/root >/dev/null
}

### main logic

main() {  
    sysext_pkg_inst "$1"
    sysext_build_comp "$1"

    script_cleanup
}

main "$1"