// SPDX-License-Identifier: Apache-2.0
#include "transport.h"

#include <Arduino.h>
#include <corelib/serial.h>

namespace {
constexpr size_t kMaximumBytesPerPoll = 2u * CORELIB_SERIAL_WIRE_SIZE;
corelib_serial_decoder_t decoder{};
} // namespace

namespace transport {
const bool has_initial_link = true;

void begin() { Serial.begin(115200); }

void poll(ReceiveFrame receive, uint64_t now_ms) {
  uint8_t frame[CORELIB_FRAME_SIZE];
  // Leave time for Corelib and the demo model even if USB always has data.
  for (size_t processed = 0u; processed < kMaximumBytesPerPoll; ++processed) {
    if (Serial.available() <= 0) {
      break;
    }
    const int byte = Serial.read();
    if (byte < 0) {
      break;
    }
    if (corelib_serial_decoder_push(&decoder, static_cast<uint8_t>(byte),
                                    frame) == CORELIB_SERIAL_FRAME) {
      receive(frame, now_ms);
    }
  }
}

corelib_send_result_t send(const uint8_t frame[CORELIB_FRAME_SIZE]) {
  uint8_t encoded[CORELIB_SERIAL_WIRE_SIZE];
  const size_t encoded_size = corelib_serial_encode(frame, encoded);
  if (encoded_size == 0u ||
      static_cast<size_t>(Serial.availableForWrite()) < encoded_size) {
    return CORELIB_SEND_BUSY;
  }
  return Serial.write(encoded, encoded_size) == encoded_size
             ? CORELIB_SEND_ACCEPTED
             : CORELIB_SEND_FAILED;
}
} // namespace transport
