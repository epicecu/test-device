Import("env")

import os
from pathlib import Path


libdeps = Path(env.subst("$PROJECT_LIBDEPS_DIR")) / env.subst("$PIOENV")
table = libdeps / "Table"
corelib = libdeps / "Corelib"
table_nanopb = table / "extras" / "nanopb"
corelib_nanopb = corelib / "src" / "vendor" / "nanopb"

required = (
    table / "src" / "Table.h",
    table_nanopb / "table" / "nanopb.c",
    table_nanopb / "table" / "v1" / "table.pb.c",
    corelib / "src" / "Corelib.h",
    corelib_nanopb / "pb.h",
)
missing = [str(path) for path in required if not path.is_file()]
if missing:
    raise RuntimeError("Pinned firmware dependencies are incomplete: " + ", ".join(missing))

env.Append(
    CPPPATH=[
        str(table / "src"),
        str(table_nanopb),
        str(corelib / "src"),
        str(corelib_nanopb),
    ]
)
env.BuildSources(
    str(Path(env.subst("$BUILD_DIR")) / "table-nanopb"),
    str(table_nanopb / "table"),
)

# Lab-only overlay until the optional receipt service is in pinned Corelib.
# Never write a receipt-enabled binary into the release staging directories.
bench_corelib = os.environ.get("PROGRAMMOR_RECEIPT_CORELIB")
if bench_corelib:
    output = Path(env.subst("$BUILD_DIR"))
    target = env.subst("$PIOENV")
    if (target not in ("teensy41", "teensy41-serial") or
            output.resolve() != Path("build/receipt", target).resolve()):
        raise RuntimeError("Use task build:firmware for isolated USB bench builds")
    receipt = Path(bench_corelib).resolve() / "src"
    framework = Path(env.PioPlatform().get_package_dir("framework-arduinoteensy"))
    sha = framework / "libraries/FNET/src/third_party/mbedtls-2.12.0/src"
    if not (receipt / "corelib/receipt.c").is_file() or not (sha / "sha256.c").is_file():
        raise RuntimeError("Missing Corelib receipt service or Teensy SHA-256 provider")
    env.Append(
        CPPDEFINES=[
            ("PROGRAMMOR_RECEIPT_BENCH", 1),
            ("MBEDTLS_CONFIG_FILE", r'\"receipt_hash_config.h\"'),
        ],
        CPPPATH=[str(receipt), str(sha), env.subst("$PROJECT_INCLUDE_DIR")],
    )
    env.BuildSources(
        str(output / "receipt"), str(receipt / "corelib"), src_filter=["+<receipt.c>"]
    )
    env.BuildSources(
        str(output / "sha"), str(sha),
        src_filter=["+<sha256.c>", "+<platform_util.c>"],
    )
