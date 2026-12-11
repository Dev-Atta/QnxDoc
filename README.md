# QnxDoc

QnxDoc is a health report tool for QNX 8.0. It connects to a running QNX
system over SSH, reads process memory use and crash information, and
builds one HTML report.

## What it reports
- Top 5 programs by memory use (code + data size), read from QNX with pidin
- Crashes caught by the QNX dumper service: time, program, address, core file path (read from slog2info)

## Tested with
- Host: Windows 10, QNX SDP 8.0.3 (QNX Everywhere non-commercial license)
- Target: QNX 8.0 x86_64 running in QEMU 10.1.3 (image built with mkqnximage)
- Toolchain: qcc, target gcc_ntox86_64
- Host script: Python 3.12 and OpenSSH

## Files
- qnxdoctor.py: host tool, collects data from QNX and writes report.html
- crasher.c: QNX test program that crashes on purpose (null pointer write)
- leaky.c: QNX test program that uses more and more memory
- report.html: an example report

## Build and run
1. Build the QNX image and start it with network forwarding (host port 2222 to QNX port 22):
   mkqnximage --type=qemu --ssh-ident=C:/Users/<you>/.ssh/id_ed25519.pub --run
   (on Windows the generated start command fails on one random-number option, so run:)
   qemu-system-x86_64 -smp 2 -cpu max -m 1G -drive file=output/disk-qemu.vmdk,if=ide,id=drv0 -kernel output/ifs.bin -serial mon:stdio -nographic -netdev user,id=n0,hostfwd=tcp::2222-:22 -device virtio-net-pci,netdev=n0
2. Build the test programs on the host:
   qcc -Vgcc_ntox86_64 -o crasher crasher.c
   qcc -Vgcc_ntox86_64 -o leaky leaky.c
3. Copy them to QNX:
   scp -O -P 2222 -i <your key> crasher root@localhost:/tmp/crasher
   scp -O -P 2222 -i <your key> leaky root@localhost:/tmp/leaky
4. In the QNX shell, start the crash catcher and the test programs:
   mkdir /data/cores
   dumper -d /data/cores -n -v &
   chmod +x /tmp/crasher /tmp/leaky
   /tmp/leaky &
   /tmp/crasher
5. On the host, make the report:
   python qnxdoctor.py
   Then open report.html in a browser.

## QNX evidence
- crasher.c and leaky.c are built with the QNX qcc compiler for QNX 8.0 x86_64 and run inside QNX in QEMU.
- qnxdoctor.py reads QNX-only tools on the target: pidin (process memory), dumper (core dumps) and slog2info (the QNX system log).
- The crash row in the report comes from the dumper service writing a core file to /data/cores.

## License
MIT
