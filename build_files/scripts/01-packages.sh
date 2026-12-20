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

syspkgs_misc() {
    retry git clone https://github.com/vinceliuice/MacTahoe-icon-theme /tmp/macicons
    bash /tmp/macicons/install.sh -t grey -n default-icons -d /usr/share/icons
    
    retry git clone https://github.com/pure-fish/pure /tmp/purefish
    cp -R /tmp/purefish/functions/* /usr/share/fish/vendor_functions.d/
    cp -R /tmp/purefish/conf.d/* /usr/share/fish/vendor_conf.d/

    retry curl -s https://api.github.com/repos/subframe7536/maple-font/releases/latest \
        | jq -r '.assets[].browser_download_url' \
        | grep -E '/MapleMono-(NF-unhinted|TTF)\.zip$' \
        | xargs -n 1 curl -sL --output-dir /tmp -O
    
    for z in /tmp/MapleMono-*.zip; do
        name=$(basename "$z" .zip)
        mkdir -p "/usr/share/fonts/maple-mono/$name"
        unzip -qo "$z" -d "/usr/share/fonts/maple-mono/$name"
    done

    rm -rf /tmp/{macicons,purefish,MapleMono-*.zip}
}

### main logic

main() {
    echo "::group::=== Install system packages ==="

    syspkgs_setup
    syspkgs_install
    syspkgs_misc

    script_cleanup

    echo "::endgroup::"
}

main
