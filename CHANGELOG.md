# Changelog

## [0.10.4](https://github.com/unified-systems-com/rampart-20x-playground-tap/compare/v0.10.3...v0.10.4) (2027-01-02)


### Bug Fixes

* spell out re.MULTILINE in the new compose assertions ([735ce65](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/735ce653fefc06d34981fb2f9b38685afa624b5d))
* the compose files run the images built on tap 0.10.1 ([3c52405](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/3c5240571dddbe3dc32f9f3150ecf69bac2f70ff))
* the compose files run the images built on tap 0.10.1 ([23c7666](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/23c7666e6d04a4f4257edc7a55bafbf52cb8ed77))

## [0.10.3](https://github.com/unified-systems-com/rampart-20x-playground-tap/compare/v0.10.2...v0.10.3) (2027-01-02)


### Bug Fixes

* the local record signs in by passkey link and boots on tap 0.10 ([48bce47](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/48bce47addc299c52029dddee666f0ed637878eb))
* the local record signs in by passkey link and boots on tap 0.10 ([92270bf](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/92270bf3313fc665e6b79182804936097d15e70a))

## [0.10.2](https://github.com/unified-systems-com/rampart-20x-playground-tap/compare/v0.10.1...v0.10.2) (2027-01-02)


### Bug Fixes

* require tap 0.10.1 and pin the current plugin releases ([a199647](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/a199647448bc1fd23d7bb4fdedfcc8080f4f2776))
* require tap 0.10.1 and pin the current plugin releases ([0bd5005](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/0bd500548eb547e645e58624a842c2625edc1165))

## [0.10.1](https://github.com/unified-systems-com/rampart-20x-playground-tap/compare/v0.10.0...v0.10.1) (2027-01-01)


### Bug Fixes

* the records install this plugin's v0.10.0 ([fe499a0](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/fe499a0806425b89cb67d2a09b21176f21a4f94c))
* the records install this plugin's v0.10.0 ([b1a1544](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/b1a15440c5b0d8a8a990cdb7ec1576984f4f2f1f))

## [0.10.0](https://github.com/unified-systems-com/rampart-20x-playground-tap/compare/v0.9.7...v0.10.0) (2027-01-01)


### ⚠ BREAKING CHANGES

* requires tap 0.10, which boots fresh grids only. A grid built by an earlier tap must be rebuilt.
* a grid that holds evaluations must be reloaded; fedramp_20x_vdr's migration 0008 refuses a populated evaluations table.

### Features

* MCP ships in a `local` record and image, on tap 0.8.0; the Codespace record carries none of it ([#209](https://github.com/unified-systems-com/rampart-20x-playground-tap/issues/209)) ([664bd55](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/664bd554cc557be88b0c3dea27de441b631e5259))
* VDR MAX is gone; likely exploitability comes from fedramp_20x_vdr's kev_epss_exploitability action ([#215](https://github.com/unified-systems-com/rampart-20x-playground-tap/issues/215)) ([45bba7e](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/45bba7e9e614474283b2910b5e1ce4443215f6af))


### Bug Fixes

* every seeded package states its distro, so the demo and codespace records boot again ([#217](https://github.com/unified-systems-com/rampart-20x-playground-tap/issues/217)) ([cf6014b](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/cf6014be2e2cb7aad4c1e33b88589000d80d7282))
* run on tap 0.10 ([3cf696d](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/3cf696d0fea025bc325eecb2889bb1baf4c16732))
* the demo and codespace records seed stackarmor_vdr and coalfire_vdr by named bundle ([#213](https://github.com/unified-systems-com/rampart-20x-playground-tap/issues/213)) ([ce5f72a](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/ce5f72a045443b244d4278925a291f2189e9573f))
* the developer Codespace says where the site is, on the same page and in the terminal ([b40c2b2](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/b40c2b26024d18c65451bee1e03a138959b10bde))
* the developer Codespace says where the site is, on the same page and in the terminal ([3bfb467](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/3bfb4673ea062d33f767202e2f40a45d37e12510))
* the local product image is published by its own workflow, so it publishes at all ([#219](https://github.com/unified-systems-com/rampart-20x-playground-tap/issues/219)) ([cd16e29](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/cd16e29e101c9704b46aabd3945b2b242362b846))


### Documentation

* the README gives the three ways to run the playground up front, each with its own heading ([48a5e4b](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/48a5e4be4709c3a768d406c78795ddaf689b8445))
* the README gives the three ways to run the playground up front, each with its own heading ([3ccf786](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/3ccf786e7ba6702c974a934c9eeac1216e45f6b0))
* the README's session-from-source section is headed "Run it from source" ([d3cd818](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/d3cd81886253b3a47e7196fb9a899adf7afbb729))
* the README's session-from-source section is headed "Run it from source" ([a0f42fb](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/a0f42fb0593b02af4ee50f104d4654d8be9fe08a))

## [0.9.7](https://github.com/unified-systems-com/rampart-20x-playground-tap/compare/v0.9.6...v0.9.7) (2026-12-13)


### Bug Fixes

* a Codespace visitor is sent to the Ports panel first and told to come back after GitHub ([6d937d9](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/6d937d9d211c9c6e66381ac48a8fe24a5ee4590a))
* a Codespace visitor is sent to the Ports panel first and told to come back after GitHub ([837933c](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/837933c5bcf9911cd55cd3a7d9b8c617a413af7f))

## [0.9.6](https://github.com/unified-systems-com/rampart-20x-playground-tap/compare/v0.9.5...v0.9.6) (2026-12-13)


### Bug Fixes

* a prebuilt Codespace looks its owner up at api.github.com, not at the prebuild's address ([21091b0](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/21091b041a53af52fb5b2e99ad56f1bcfb472658))
* a prebuilt Codespace looks its owner up at api.github.com, not at the prebuild's address ([c1310d6](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/c1310d68628eee7ab753d60df68921af27446efe))

## [0.9.5](https://github.com/unified-systems-com/rampart-20x-playground-tap/compare/v0.9.4...v0.9.5) (2026-12-12)


### Features

* sample Coalfire stamps on three assets; vuln_mosaic fetches four documents at once ([3ae5efe](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/3ae5efef60e6aa9c25ad150aa576e11f171594b4))
* sample Coalfire stamps on three assets; vuln_mosaic fetches four documents at once ([fc448cd](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/fc448cd809e1b2ea6f8aba1db3fcdfa56e61907a))


### Bug Fixes

* no sample asset states an agency scope ([b3f2fe1](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/b3f2fe155395aa8d34d238916138ea29f6ae5ef0))

## [0.9.4](https://github.com/unified-systems-com/rampart-20x-playground-tap/compare/v0.9.3...v0.9.4) (2026-12-12)


### Features

* show Coalfire's PAIN method beside StackArmor's ([1d80c60](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/1d80c60391d4ee19ff932fb6a953d913a1d33cba))
* show Coalfire's PAIN method beside StackArmor's ([4897425](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/489742571936fc98b7409890d47bed07cd3a5b16))


### Bug Fixes

* pin fedramp_20x_vdr v0.5.12 so the demo record boots beside fedramp_20x_ksi ([7f8d4dd](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/7f8d4ddedb3827865049129e0e68e8ada0a26b1e))
* the pin check names the origin and covers every plugin in every record ([549e0fd](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/549e0fd4887691f953ac7e29cdcfa02527769db4))

## [0.9.3](https://github.com/unified-systems-com/rampart-20x-playground-tap/compare/v0.9.2...v0.9.3) (2026-12-08)


### Bug Fixes

* call TAP's API at /api/tap_grid/ instead of the /api/v1/ transition ([7590a2e](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/7590a2ec5e34750c018bdecab78266245a2b9e1d))
* onboard release-please for rampart-20x-playground-tap (tap[#1760](https://github.com/unified-systems-com/rampart-20x-playground-tap/issues/1760)) ([4416270](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/4416270cfb8d91f1971357528204cf76ca4a0b46))
* onboard release-please for rampart-20x-playground-tap (tap[#1760](https://github.com/unified-systems-com/rampart-20x-playground-tap/issues/1760)) ([0c007df](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/0c007df643f3c7b169c453d8efac0d2f77f44294))
* pin rampart_20x at v0.2.1 and raise the coverage test's lower bounds ([0efd5c5](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/0efd5c51dd99a1c0848c4d891d5b5795b39e2474))
* raise the tap floor to v0.7.1 (tap[#1760](https://github.com/unified-systems-com/rampart-20x-playground-tap/issues/1760)) ([e96ff90](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/e96ff9032199f494141c3d48edd26248dfee297d))
* raise the tap floor to v0.7.1 (tap[#1760](https://github.com/unified-systems-com/rampart-20x-playground-tap/issues/1760)) ([1b95ed7](https://github.com/unified-systems-com/rampart-20x-playground-tap/commit/1b95ed7bd88a5ad286e4d1f5d424ddcaa963f706))
