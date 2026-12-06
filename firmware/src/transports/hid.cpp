// SPDX-License-Identifier: Apache-2.0
#include "transport.h"

#include <Arduino.h>

namespace transport {
const bool has_initial_link = true;

void begin() {}

void poll(ReceiveFrame receive, uint64_t now_ms) {
  uint8_t frame[CORELIB_FRAME_SIZE];
  if (RawHID.recv(frame, 0) == CORELIB_FRAME_SIZE) {
    receive(frame, now_ms);
  }
}

corelib_send_result_t send(const uint8_t frame[CORELIB_FRAME_SIZE]) {
  const int result = RawHID.send(frame, 0);
  if (result == CORELIB_FRAME_SIZE) {
    return CORELIB_SEND_ACCEPTED;
  }
  return result == 0 ? CORELIB_SEND_BUSY : CORELIB_SEND_FAILED;
}
} // namespace transport
