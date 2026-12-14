# lseek SEEK_DATA/SEEK_HOLE and virtual /dev listing — 2026-12-09

Reference: Apple M3, `docker run -i --rm --platform linux/arm64 rust:1-bookworm` (Linux 7.0). Engine: `ounce-core` before (`main` `2d9cb4e`) and after the fix (PR [#994](https://github.com/hffgzktbcc-blip/ounce-core/pull/994), `3bbf060`), interpreter, `tier3`, `tier4` (`--features native-jit`).

| Case | M3 | before | after |
|---|---|---|---|
| `bigmem_fileio_seek_torture.elf` | `data=0:0 hole=4096:0 dev=1` | `data=-1:22 hole=-1:22 dev=0` | `data=0:0 hole=65536:0 dev=1` |
| `seek_data_dev_break.elf` (162 lines + exit code) | `chip_output.txt` | differs on all 3 engines | byte-identical on all 3 engines |

Known gap: the repro file is 18 bytes written then `ftruncate`d to 65536; Linux reports the hole at the next 4096-byte boundary, `ounce-core` treats files as non-sparse and reports the length. The break-test uses non-sparse files only.

Notes from the M3 probe: a negative offset is `ENXIO` (not `EINVAL`); Docker's `/dev` is a tmpfs with the devices bind-mounted, so `readdir` shows `null` and `urandom` as `DT_REG` while `stat` shows character devices. Engines share one decoder, so agreement between them is regression evidence only.

Files: repro `.c`/`.elf` (from the War Room findings), break-test `.c`/`.elf`, `chip_output.txt`, `ounce_core_before.txt`, `ounce_core_after.txt`; checksums in `MANIFEST.txt`.

> 14 Dec 2026: binaries here were rebuilt to drop a home-folder path, so their SHA-256 changed. Running code is identical; see [`skeptic/rebuild-2026-12-14/`](../../rebuild-2026-12-14/).
