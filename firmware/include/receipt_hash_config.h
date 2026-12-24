// SPDX-License-Identifier: Apache-2.0
#ifndef PROGRAMMOR_RECEIPT_HASH_CONFIG_H
#define PROGRAMMOR_RECEIPT_HASH_CONFIG_H

// Use only the streaming SHA-256 implementation from the pinned Teensy
// framework. No Arduino platform dependencies are needed by the native model.
#define MBEDTLS_SHA256_C
#define MBEDTLSFLASHMEM
#define MBEDTLSPROGMEM

#endif
