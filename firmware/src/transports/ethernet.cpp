// SPDX-License-Identifier: Apache-2.0
#include "transport.h"

#include <Arduino.h>
#include <fnet.h>

namespace {
// The Teensyduino FNET driver owns the MAC/PHY and uses a fixed arena for
// its internal buffers. Poll the driver from the main loop.
alignas(32) DMAMEM uint8_t network_arena[192u * 1024u];
constexpr uint32_t kReportIntervalMs = 1000u;
constexpr int kReportBufferBytes = 80;
bool ethernet_ready;
uint32_t last_report_ms;

fnet_time_t clock_ms() { return millis(); }

const fnet_timer_api_t timer_api = {clock_ms, nullptr};
} // namespace

namespace transport {
const bool has_initial_link = false;

void begin() {
  Serial.begin(115200);
  const uint32_t mac_high = HW_OCOTP_MAC1;
  const uint32_t mac_low = HW_OCOTP_MAC0;
  uint8_t mac[] = {static_cast<uint8_t>(mac_high >> 8u),
                   static_cast<uint8_t>(mac_high),
                   static_cast<uint8_t>(mac_low >> 24u),
                   static_cast<uint8_t>(mac_low >> 16u),
                   static_cast<uint8_t>(mac_low >> 8u),
                   static_cast<uint8_t>(mac_low)};

  fnet_init_params params{};
  params.netheap_ptr = network_arena;
  params.netheap_size = sizeof(network_arena);
  params.timer_api = &timer_api;
  if (fnet_init(&params) != FNET_OK) {
    return;
  }
  ethernet_ready =
      fnet_netif_init(FNET_CPU_ETH0_IF, mac, sizeof(mac)) == FNET_OK;
  if (!ethernet_ready) {
    fnet_release();
  }
}

void poll(ReceiveFrame, uint64_t now_ms) {
  if (ethernet_ready) {
    fnet_poll();
  }
  const auto now = static_cast<uint32_t>(now_ms);
  if (now - last_report_ms < kReportIntervalMs || !Serial ||
      Serial.availableForWrite() < kReportBufferBytes) {
    return;
  }
  last_report_ms = now;
  Serial.print("Ethernet dev: firmware=");
  Serial.print(PROGRAMMOR_FIRMWARE_VERSION);
  Serial.print(" serial=");
  Serial.print(PROGRAMMOR_REPORTED_SERIAL_NUMBER);
  Serial.print(" link=");
  if (!ethernet_ready) {
    Serial.println("error");
    return;
  }
  Serial.println(fnet_netif_is_connected(FNET_CPU_ETH0_IF) ? "up" : "down");
}

corelib_send_result_t send(const uint8_t[CORELIB_FRAME_SIZE]) {
  return CORELIB_SEND_FAILED;
}
} // namespace transport
