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

The probe exercised the network stack and TLS independently of PFP. The
shared firmware still needs a profile pinned to a reviewed Corelib stream
revision. Acceptance for that profile includes exercising PFP framing,
verifying the memory budget with the full demo model, opening a live App
session, and testing physical link loss and recovery. Router LAN acceptance
remains separate from the isolated DHCP tests above.
