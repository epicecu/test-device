// SPDX-License-Identifier: Apache-2.0
#pragma once

#include <corelib/device.h>

namespace transport {
using ReceiveFrame = void (*)(const uint8_t (&frame)[CORELIB_FRAME_SIZE],
                              uint64_t now_ms);

// A build links one transport. Frames passed to receive are borrowed only for
// the duration of the callback.
void begin();
// USB has a fixed Corelib link. A stream transport adds links when peers are
// authenticated and removes them when the connection closes.
extern const bool has_initial_link;
void poll(ReceiveFrame receive, uint64_t now_ms);
corelib_send_result_t send(const uint8_t frame[CORELIB_FRAME_SIZE]);
} // namespace transport
