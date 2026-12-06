# Programmor Test Device

The Programmor Test Device is the official open-source firmware for exercising
the Programmor App with a real microcontroller. It runs on a Teensy 4.1,
connects through USB RawHID or USB serial, identifies as Configuration 1001,
and implements all nine demonstration Shares.

The repository keeps a reviewed public example of Config 1001 beside the
firmware. Programmor Cloud is the authoritative online source; `programmor.yaml`
links the `device-config/` working folder to that project. The CLI synchronises
only managed Device Config files and never touches firmware, tests, Git history,
or build output.

## Supported hardware

- PJRC Teensy 4.1
- USB RawHID `16c0:0486`
- USB serial `16c0:0483`
- Programmor Config 1001, development version 8

Firmware `v0.2.0` supports RawHID and USB serial. The Ethernet development
target supports bench testing of boot and link status.

## Flash a release

1. Download the RawHID or serial `.hex` and matching `.sha256` from the GitHub
   Release.
2. Verify it with `sha256sum --check <file>.sha256`.
3. Open the official PJRC Teensy Loader, select the `.hex`, connect a Teensy
   4.1 and program it. Press the board's PROGRAM button if the loader asks.

The `.hex` is data and does not need executable permissions. Linux users must
install PJRC's Teensy udev rules before the loader can access the board.
Reflashing a newer release is the update process; firmware `v0.2.0` does not
self-update.

After boot, three short LED flashes indicate successful initialisation. A
repeating seven- or eight-flash code indicates model or Corelib setup failure.

## Build and upload

The supported entry point is [Task](https://taskfile.dev/). Tooling and
microcontroller dependencies are pinned locally.

```sh
task setup
task all
task upload
task upload:serial
```

`task all` builds all three transport images. `task upload` and `task upload:hid`
upload RawHID. `task upload:serial` uploads USB serial. Each command uses
PlatformIO's headless Teensy loader. The Teensy may require one physical
PROGRAM-button press when first entering loader mode.

The firmware integrates:

- [EpicECU Corelib](https://github.com/epicecu/corelib) for PFP, Transaction
  Protocol v2, sessions, subscriptions and bounded transport state.
- [EpicECU Table](https://github.com/epicecu/table) for validated curve/map
  storage, interpolation and atomic Nanopb snapshots.

Neither protocol handling nor lookup-table validation is reimplemented here.
Each PlatformIO profile selects its own transport module. All three share the
same device model and Corelib loop.

### Reported device identities

Each firmware target has a fixed demo identity. The USB targets show their
identity in Programmor. The Ethernet target prints its identity in the boot
diagnostics.

| Transport | Firmware number | Serial number |
| --- | ---: | ---: |
| USB RawHID | 2001 | 21660310 |
| USB serial | 2002 | 21660320 |
| Ethernet development | 2003 | 21660330 |

The Corelib node UUID still comes from the physical Teensy serial number.
The fixed demo identities distinguish one board per transport in Programmor.

### Build and boot Ethernet development firmware

Connect the intended Teensy 4.1 over USB and disconnect other Teensy boards
before uploading with the headless loader.

```sh
task build:ethernet
task upload:ethernet
```

The image is `.pio/build/teensy41-ethernet/firmware.hex`. Watch for the three
boot flashes, then open the Teensy's USB serial diagnostics at 115200 baud.
The firmware prints `Ethernet dev: firmware=2003 serial=21660330 link=down`
once a second with the cable unplugged. Connect the Ethernet cable to an
active port and check for `link=up`. Unplug it and check that `link=down`
returns. `link=error` means Ethernet hardware initialisation failed.

The Ethernet target uses the FNET driver bundled with Teensyduino. It starts
without an IP address or TLS configuration. USB serial carries diagnostics.
GitHub releases continue to package the RawHID and USB serial images.

### Prepare Ethernet test credentials

The TLS credential helper is available for later secure connection work.
The Ethernet boot and link checks use no certificates.

```sh
task ethernet:credentials SERIAL=12345670
```

Use the physical board serial number shown by the USB host. OpenSSL creates a
new private directory under the ignored `build/` directory. The board's test
certificate uses the same device UUID as the firmware. Import only
`ca.cert.pem` into App Developer Mode. Keep `ca.key.pem` and `device.key.pem`
private and never publish a firmware image containing a local device key.

See [Ethernet qualification](docs/ethernet-qualification.md) for the probe
results and the checks required for a complete Programmor session.

## Test

```sh
task test
task build
task build:hid
task build:serial
task build:ethernet
```

Native tests exercise every Share and invalid-update preservation. The physical
adapter acceptance additionally requires the private adapter development
workspace and a connected, freshly programmed Teensy:

```sh
task e2e PROGRAMMOR_ADAPTERS_DIR=../programmor-adapters-private
task e2e:serial PROGRAMMOR_ADAPTERS_DIR=../programmor-adapters-private
```

## Synchronise Config 1001

Production Cloud is authoritative. Git remains useful for this public example,
firmware review and release evidence. Sign in with the Programmor CLI, then use
this sequence:

```sh
programmor-cli version
programmor-cli status
programmor-cli pull
# Review and edit device-config/ and firmware together.
git diff
programmor-cli check
programmor-cli push
```

Always pull before editing when Cloud may have changed. The CLI preserves
conflicts instead of merging them. This workflow requires CLI 0.2.1 or later;
`project status` remains available as a compatibility spelling. In this command
set, `programmor-cli check` uploads the exact local snapshot for transient Cloud
validation without saving the workspace, creating an immutable revision or
changing the active development build. `programmor-cli push` is the explicit
durable save, revision, validation, unsigned development-package and activation
workflow. Neither command publishes Config 1001 to the public catalogue.

See [the Config 1001 source note](device-config/README.md) for the authority and
release-reconciliation boundary.

Public CI performs repository identity, Protobuf and schema-provenance checks.
It intentionally has no user OAuth credentials and cannot push to Cloud.

## Version identity

The release version in `VERSION` determines Git tags and the version in the
download filenames. Common1 reports the firmware and serial numbers selected
for each transport, as listed above. The release gate checks the effective
PlatformIO settings with `task release:identities:check`.

The firmware reports Config `1001` and `shares_version = 8`, matching the
repository-owned Device Config source. App development stages this source
directly. Publishing Config 1001 is a separate reviewed Cloud operation.

Device state is held in RAM and returns to documented defaults after reset.
This firmware is for Programmor testing and demonstration, not production ECU
control.
