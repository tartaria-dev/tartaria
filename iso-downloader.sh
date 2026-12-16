#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only

### set pipefail, nounset, errexit

set -oue pipefail

### dependency check


dl_depcheck() {
    if ! command -v podman >/dev/null; then
        echo "[!!!] Podman is not installed on this system, please install it."
        exit 1
    fi

    clear
}


### user prompt


dl_askbase() {
    local base_answer

    while true; do
        echo "[---] ISO Selection"
        echo -e "[---] What base of Tartaria do you want? (enter the corresponding number)\n"

        echo "[-1-] Arch Linux"
        echo -e "[-2-] CachyOS v3\n"

        read -n 1 -p "[-?-]: " base_answer
    
        case $base_answer in
            1)
                TAG="arch-sealed"
                NAME="Arch"
                break
                ;;
            2)
                TAG="cachy-sealed"
                NAME="CachyOS v3"
                break
                ;;
            *)
                echo -e "\n[-!-] Invalid input."
                sleep 2
                ;;
        esac
    done

    clear
}


### download steps


dl_prepare() {
    echo "[1/2] Preparing."

    trap 'dl_clean && echo -e "\n[!!!] Something went wrong during preparation. Please re-run this script."' ERR

    rm -rf "$HOME"/Downloads/tartaria-iso
    mkdir -p "$HOME"/Downloads/tartaria-iso

    podman pull ghcr.io/oras-project/oras:v1.3.4

    clear
}


dl_pulliso() {
    echo "[2/2] Downloading ${NAME} ISO."
    echo "[-i-] Please do not interrupt the download process. This may take a while."

    trap 'dl_clean && echo -e "\n[!!!] ISO did not pass verification. Report this issue immediately."' ERR

    podman run -it --rm ghcr.io/sigstore/cosign/cosign:v3.1.3 verify \
      "ghcr.io/tartaria-dev/tartaria-iso:${TAG}" \
      --certificate-identity="https://github.com/tartaria-dev/tartaria/.github/workflows/build-iso.yml@refs/heads/stable" \
      --certificate-oidc-issuer="https://token.actions.githubusercontent.com" >/dev/null

    trap 'dl_clean && echo "\n[!!!] ISO failed to download. Check your connection and re-run this script."' ERR

    podman run -it --rm -v "$HOME"/Downloads/tartaria-iso:/workspace ghcr.io/oras-project/oras:v1.3.4 \
        pull "ghcr.io/tartaria-dev/tartaria-iso:${TAG}"

    mv "$HOME"/Downloads/tartaria-iso/iso/tartaria-${TAG}.iso "$HOME"/Downloads/tartaria-iso/tartaria.iso
    rmdir "$HOME"/Downloads/tartaria-iso/iso

    dl_clean

    clear
}


dl_clean() {
    podman rmi -fi ghcr.io/oras-project/oras:v1.3.4

    trap - ERR
}


### main logic


main() {
    dl_depcheck
    
    dl_askbase

    dl_prepare
    dl_pulliso

    echo "[-i-] Success!"
    echo "[-i-] Your downloaded ISO is located at '$HOME/Downloads/tartaria-iso/tartaria.iso'."
}


main
