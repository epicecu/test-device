# Teensy 4.1 Ethernet qualification

A Teensy 4.1 with its Ethernet jack connected directly to an Intel I225 port
was tested from Ubuntu 26.04.1 LTS. The development probe used the FNET
network stack from Teensyduino 1.62 with its bundled TLS disabled, and
Mbed TLS 3.6.8 with a separate fixed memory arena. The probe used a local
test certificate and identified the board by its device UUID URI SAN.

| Check | Result |
| --- | --- |
| Static direct link | The host and Teensy communicated on `192.168.77.0/30` without a gateway on the test link. |
| LAN mode | A temporary DHCP server on the isolated host interface issued leases on two subnets. The client discovered the new address after each mode restart and authenticated the same TLS identity. |
| DNS-SD | The board returned PTR, SRV, A and TXT records for `_programmor-pfp._tcp.local`. The adapter's `mdns-sd` library resolved the service in 52–118 ms on the established direct link and about one second immediately after a DHCP lease. |
| TLS | Repeated TLS 1.3 sessions negotiated `programmor-pfp/1`, verified the URI SAN, and transferred an encrypted test payload. An untrusted CA failed verification. Incorrect or absent ALPN yielded no application payload. A subsequent valid connection succeeded. |
| Connection limits | Plaintext yielded no application payload. A second client could not finish its handshake while the first held the slot, and a later client connected successfully. |
| TLS resources | Successful direct-link handshakes took 39–40 ms and used a peak of 56,572 bytes from a 96 KiB TLS arena. The network stack used a separate 192 KiB arena. |

The initial 80 ms entropy deadline failed on the board. The successful probe
allowed up to 1.2 seconds per entropy request and included the post-read TRNG
workaround. A missing entropy source kept the TLS endpoint closed.

## Direct live App session

A temporary build combined the qualified TLS endpoint, the Test Device model
and the local Corelib frame-stream implementation. A disposable App profile
used a locally signed Config 1001 v8 with the Ethernet selector and the test
CA. The App discovered the Teensy over the direct link, opened a live session
and displayed the advancing hardware counter. Applying a starting number of
5 reached the board and a fresh App process read it back. The App applied the
original value of 0 and verified it after a second reconnect.

The shared firmware now has a development target for board boot and physical
link checks. See the [build and upload steps](../README.md#build-and-boot-ethernet-development-firmware).
On a Teensy 4.1, the diagnostics continued while the link went from down to
up and back to down. The directly connected host reported matching carrier
changes.

Integrating the TLS endpoint and pinning the reviewed Corelib stream revision
remain follow-up work. Recovery of an authenticated session after link loss,
manual endpoints and a live App session on a router LAN still need verification.
