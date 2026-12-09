<p align="center">
  <img src="system_files/usr/share/pixmaps/tartaria-text-logo.svg" alt="Tartaria Logo" width="450">
<h3 align="center">/tɑːrˈtɛəriə/</h3>
<h3 align="center">Arch/CachyV3 Bootc | Niri | Noctalia/Dux</h3>
<p align="center">
  <img width="1920" height="1080" alt="ame" src="https://github.com/user-attachments/assets/fa25ea63-b146-4626-8e5c-554a62549996" />
</p>

> [!WARNING]
> **NVIDIA variants have been replaced with Dux Shell variants** due to a lack of testing and need for space. If you would prefer to keep Noctalia Shell, **switch to `berbere`/`maraska` ASAP**.

## Description

Tartaria is a custom opinionated Arch/CachyV3 bootc image built for general day-to-day usage, offering both Noctalia and Dux Shell.

The name is inspired by the **[Black Tartarian](https://shop.arborday.org/treeguide/210)** cherry species; tastes great, and it sounds cool.


## Variants

Tartaria has eight variants that are composed as `<channel>-<edition>`.

### Channels

| Channel    | Description                                                                                            |
|------------|--------------------------------------------------------------------------------------------------------|
| `stable`   | **Built daily** based off of **the current release**; recommended option                               |
| `unstable` | **Built daily** and on **every new change**; may break at any moment, so use only for testing          |

### Editions

| Flavor    | Layout                                                                                           | Secure Boot | Base OS |
|-----------|--------------------------------------------------------------------------------------------------|:-----------:|:-------:|
| `crysmawe` | [Standard](https://docs.fedoraproject.org/uk/bootc/filesystem/)                                  | No         | Arch    |
| `verachocq` | [Standard](https://docs.fedoraproject.org/uk/bootc/filesystem/)                                  | No         | CachyV3 |
| `burcombe` | [Sealed](https://bootc.dev/bootc/bootc-experimental-composefs.7.html#how-sealed-images-work)     | Yes        | Arch    |
| `reverchon` | [Sealed](https://bootc.dev/bootc/bootc-experimental-composefs.7.html#how-sealed-images-work)     | Yes        | CachyV3 |

### Notes

**[Standard](https://bootc.dev/bootc/bootc-filesystem.7.html)** images are only installable via rebasing.

**[Sealed](https://bootc.dev/bootc/bootc-experimental-composefs.7.html#how-sealed-images-work)** images are only installable via ISO, **and are highly experimental.**

You **cannot** rebase to a sealed image, and **cannot** install a standard image via ISO.


## Installing

### ISO

ISO installation is **highly experimental**. Install with caution and an expectation for something to go **kaboom**.

Run the following in a Linux terminal and go through the selection/download process:

```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/tartaria-dev/tartaria/refs/heads/stable/iso-downloader.sh)"
```

On first boot, you will see a prompt for enrolling the secureboot key; the password is `tartaria`.

### Rebasing

If you are already running an OS such as Fedora Atomic or one of the Universal Blue projects, you can rebase with one of the following commands:

```
bootc switch ghcr.io/tartaria-dev/tartaria:<variant> # fedora atomic and universal blue projects
```
```
rpm-ostree rebase ostree-unverified-registry:ghcr.io/tartaria-dev/tartaria:<variant> # fedora atomic only
```

### Notes

Refer to the **[Variants](https://github.com/tartaria-dev/tartaria#Variants)** section above for choosing a variant.

Ensure you choose the **correct installation method** for the variant you choose, **otherwise things can and will go kaboom.**


## Credits

Thank you to the **[Bootcrew](https://discord.gg/52Qcb4x2w3)** team for making this project possible (and for general help)!

I'd also like to thank the super duper cool **[XeniaOS](https://github.com/XeniaMeraki/XeniaOS/)** and **[Zirconium](https://github.com/zirconium-dev/zirconium/)** projects for inspiring the creation of Tartaria!


## Stars

<a href="https://www.star-history.com/?repos=tartaria-dev%2Ftartaria&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=tartaria-dev/tartaria&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=tartaria-dev/tartaria&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=tartaria-dev/tartaria&type=date&legend=top-left" />
 </picture>
</a>
