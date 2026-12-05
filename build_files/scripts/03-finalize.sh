#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only

### script setup

source /config/00-functions
set -ouex pipefail

### final stuffs

final_geninit() {
    local kernel_version
    
    kernel_version="$(basename "$(find /usr/lib/modules -maxdepth 1 -type d | grep -v -E "\.img$" | tail -n 1)")"
    DRACUT_NO_XATTR=1 dracut --force --no-hostonly --reproducible --zstd --verbose --kver "$kernel_version" "/usr/lib/modules/$kernel_version/initramfs.img"
}

final_sortrfs() {
    ## arrange filesystem for bootc and image-based systems,
    ## see https://bootc-dev.github.io/bootc/filesystem.html

    local dir
    
    rm -rf /{boot,home,root,srv,mnt,var,opt,output}
    rm -rf /usr/lib/sysimage/{log,cache/pacman/pkg}

    mkdir -p /sysroot /boot /usr/lib/ostree /var

    for dir in /{home,root,opt,mnt,srv}; do
        if [[ "$IMAGE_FLAVOR" == *berbere || "$IMAGE_FLAVOR" == *amchoor ]]; then
            if [[ $dir == /root ]]; then
                ln -sT "var${dir}home" "$dir"
            else
                ln -sT "var$dir" "$dir"
            fi
        else
            mkdir -p "$dir"
        fi
    done

    ln -sT sysroot/ostree /ostree
}

### main logic

main() {
    echo "::group::===========================> Finalize image build"

    final_geninit
    final_sortrfs

    script_cleanup

    echo "::endgroup::"
}

main
