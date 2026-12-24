// SPDX-License-Identifier: Apache-2.0
// Binary pipe for cross-repository acceptance. Each u16le length followed by
// that many Common 2 payload bytes produces one fresh status (zero = probe).
#include "test_device.h"

#if defined(_WIN32)
#include <fcntl.h>
#include <io.h>
#endif
#include <stdio.h>
#include <string.h>

int main(void) {
#if defined(_WIN32)
  if (_setmode(_fileno(stdin), _O_BINARY) == -1 ||
      _setmode(_fileno(stdout), _O_BINARY) == -1) {
    return 1;
  }
#endif
  programmor_test_device_t device;
  if (!programmor_test_device_init(&device, 21660310u, 2001u, 0u)) {
    return 1;
  }
  uint8_t identity[sizeof(device.common)];
  memcpy(identity, &device.common, sizeof(identity));
  for (;;) {
    uint8_t header[2];
    const size_t count = fread(header, 1, sizeof(header), stdin);
    if (count == 0u && feof(stdin)) {
      return 0;
    }
    if (count != sizeof(header)) {
      return 2;
    }
    const size_t length = (size_t)header[0] | ((size_t)header[1] << 8);
    uint8_t command[CORELIB_RECEIPT_MAX_COMMAND];
    if (length > sizeof(command) ||
        fread(command, 1, length, stdin) != length) {
      return 2;
    }
    if (length != 0u) {
      (void)programmor_test_device_publish(&device, true, 2u, command, length);
    }
    size_t size;
    uint8_t status[CORELIB_RECEIPT_STATUS_SIZE];
    if (!programmor_test_device_encode(&device, true, 2u, status,
                                       sizeof(status), &size) ||
        size != sizeof(status) ||
        memcmp(identity, &device.common, sizeof(identity)) != 0 ||
        fwrite(status, 1, size, stdout) != size || fflush(stdout) != 0) {
      return 3;
    }
  }
}
