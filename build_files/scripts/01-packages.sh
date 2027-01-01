#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only

### script setup

source /config/00-functions
set -ouex pipefail

### system packages

syspkgs_setup() {
    mapfile -t packages < <(grep -vE '^[[:space:]]*(#|$)' /config/02-packages)
    
    case "$IMAGE_EDITION" in
        burcombe|crysmawe)
            packages+=("linux")
            ;;
        reverchon|verachocq)
            packages+=("linux-cachyos-bore" "scx-scheds" "scx-manager")
            ;;
    esac
}

syspkgs_install() {
    retry pacman -Syu --noconfirm --needed "${packages[@]}" >/dev/null
    retry pacman -S --noconfirm --needed libva-mesa-driver >/dev/null

    unset packages
}

syspkgs_ambrunes() {
    mkdir -p /usr/lib/ambrunes/seeds /etc/profile.d
    retry git clone -b "$IMAGE_CHANNEL" https://github.com/tartaria-dev/ambrunes /tmp/ambrunes

    cp -R /tmp/ambrunes/src/. /usr/lib/ambrunes
    python3 -m compileall -j 0 -f -o 0 -o 1 --hardlink-dupes --invalidation-mode checked-hash /usr/lib/ambrunes
    
    cp /tmp/ambrunes/scripts/amb-handoff.sh /etc/profile.d/
    cp -R /tmp/ambrunes/scripts/ambour* /usr/bin/

    cp -R /tmp/ambrunes/services/. /usr/lib/systemd

    sed -i 's/^#DisableSandbox/DisableSandbox/' /etc/pacman.conf
    
    mkfs.erofs -zzstd,19 -C65536 -Eall-fragments,dedupe,fragdedupe=inode -T0 -Uclear -L etc /usr/lib/ambrunes/seeds/etc.dsk /etc >/dev/null
    mkfs.erofs -zzstd,19 -C65536 -Eall-fragments,dedupe,fragdedupe=inode -T0 -Uclear -L var /usr/lib/ambrunes/seeds/var.dsk /var >/dev/null

    sed -i 's/^DisableSandbox/#DisableSandbox/' /etc/pacman.conf
    sed -i 's/#DisableSandboxNetwork/DisableSandboxNetwork/' /etc/pacman.conf
}

syspkgs_misc() {
    retry wget -q https://github.com/1player/host-spawn/releases/download/v1.6.2/host-spawn-x86_64 -O /usr/libexec/host-spawn
    chmod +x /usr/libexec/host-spawn
    
    retry git clone https://github.com/vinceliuice/MacTahoe-icon-theme /tmp/macicons
    bash /tmp/macicons/install.sh -t grey -n default-icons -d /usr/share/icons
    
    retry git clone https://github.com/pure-fish/pure /tmp/purefish
    cp -R /tmp/purefish/functions/* /usr/share/fish/vendor_functions.d/
    cp -R /tmp/purefish/conf.d/* /usr/share/fish/vendor_conf.d/

    for file in MapleMono-NF-unhinted MapleMono-TTF; do
        retry curl -fsSL -o "/tmp/$file.zip" "https://github.com/subframe7536/maple-font/releases/latest/download/$file.zip"
        mkdir -p "/usr/share/fonts/$file"
        unzip -qo "/tmp/$file.zip" -d "/usr/share/fonts/$file"
    done

    rm -rf /tmp/{macicons,purefish,MapleMono-*.zip}
}

### main logic

main() {
    echo "::group::=== Install system packages ==="

    syspkgs_setup
    syspkgs_install
    syspkgs_ambrunes
    syspkgs_misc

    script_cleanup

    echo "::endgroup::"
}

main
