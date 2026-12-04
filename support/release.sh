#!/bin/sh
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
version=$(tr -d '\r\n' < "$root/VERSION")

if ! printf '%s\n' "$version" |
  grep -Eq '^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$'; then
  echo "VERSION must be stable SemVer X.Y.Z without leading zeroes." >&2
  exit 1
fi

validate() {
  tag=${RELEASE_TAG:-}
  test "$tag" = "v$version" || {
    echo "Release tag must equal v$version." >&2
    exit 1
  }
  git -C "$root" fetch --quiet origin main
  tagged_commit=$(git -C "$root" rev-list -n 1 "$tag")
  git -C "$root" merge-base --is-ancestor "$tagged_commit" origin/main || {
    echo "Release tag must identify a commit already reachable from origin/main." >&2
    exit 1
  }
  printf '%s\n' "$version"
}

check_identities() {
  "$root/.venv/bin/python" "$root/support/check-transport-identities.py"
}

package() {
  check_identities
  hid_source="$root/.pio/build/teensy41/firmware.hex"
  serial_source="$root/.pio/build/teensy41-serial/firmware.hex"
  hid_destination="$root/release/programmor-test-device-teensy41-rawhid-v$version.hex"
  serial_destination="$root/release/programmor-test-device-teensy41-serial-v$version.hex"
  test -f "$hid_source"
  test -f "$serial_source"
  mkdir -p "$root/release"
  cp "$hid_source" "$hid_destination"
  cp "$serial_source" "$serial_destination"
  (cd "$root/release" && sha256sum "$(basename "$hid_destination")" > "$(basename "$hid_destination").sha256")
  (cd "$root/release" && sha256sum "$(basename "$serial_destination")" > "$(basename "$serial_destination").sha256")
}

case "${1:-}" in
  validate) validate ;;
  check-identities) check_identities ;;
  package) package ;;
  *) echo "Use: support/release.sh validate|check-identities|package" >&2; exit 2 ;;
esac
