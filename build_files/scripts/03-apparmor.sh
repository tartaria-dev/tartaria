#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only

### script setup

source /config/00-functions
set -ouex pipefail

### AppArmor cache generation (so it isn't done on every boot)

apparmor_setup() {
    mkdir -p /usr/lib/apparmor/cache

    echo 'cache-loc /usr/lib/apparmor/cache' >> /etc/apparmor/parser.conf
    echo '@{HOMEDIRS}+=/var/home/' > /etc/apparmor.d/tunables/home.d/var-home # recognize /var/home as if it were /home
}

apparmor_kfdump(){
    retry pacman -S --noconfirm qemu-base virtiofsd virtme-ng busybox

    vng --force-9p -r "/usr/lib/modules/$(ls /usr/lib/modules)/vmlinuz" \
        --append "lsm=landlock,lockdown,yama,integrity,apparmor,bpf" \
        -- "aa-features-abi -x --stdout" > /apparmor.features

    retry pacman -Rns --noconfirm qemu-base virtiofsd virtme-ng busybox

    if [[ ! -s /apparmor.features ]]; then
        exit 1
    fi
}

apparmor_gencache() {
    apparmor_parser -QTWM /apparmor.features -L /usr/lib/apparmor/cache /etc/apparmor.d/
    rm -f /apparmor.features
}

### main logic

main() {
    echo "::group::=== Generate AA cache ==="

    apparmor_setup
    apparmor_kfdump
    apparmor_gencache

    script_cleanup

    echo "::endgroup::"
}

main
