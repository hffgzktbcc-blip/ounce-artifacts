use std::arch::asm;
use std::io::Write;
unsafe fn sc(n: u64, a: [u64; 6]) -> i64 {
    let r: i64;
    unsafe { asm!("svc 0", in("x8") n, inlateout("x0") a[0] => r, in("x1") a[1], in("x2") a[2], in("x3") a[3], in("x4") a[4], in("x5") a[5]) };
    r
}
#[repr(C)]
struct Iov { base: *mut u8, len: usize }
static mut BUF: [u8; 64] = [0; 64];
fn rd(fd: i64, n: u64, off: i64, hi: u64, flags: u64) -> i64 {
    unsafe {
        BUF = [b'.'; 64];
        let p = &raw mut BUF as *mut u8;
        let v = [Iov { base: p, len: 3 }, Iov { base: p.add(3), len: 3 }];
        sc(286, [fd as u64, v.as_ptr() as u64, n, off as u64, hi, flags])
    }
}
fn wr(fd: i64, n: u64, off: i64, hi: u64, flags: u64) -> i64 {
    let v = [Iov { base: b"ab".as_ptr() as *mut u8, len: 2 }, Iov { base: b"cd".as_ptr() as *mut u8, len: 2 }];
    unsafe { sc(287, [fd as u64, v.as_ptr() as u64, n, off as u64, hi, flags]) }
}
fn open(flags: u64) -> i64 {
    unsafe { sc(56, [-100i64 as u64, b"/tmp/pv\0".as_ptr() as u64, flags, 0o600, 0, 0]) }
}
fn seek(fd: i64, off: i64, wh: u64) -> i64 { unsafe { sc(62, [fd as u64, off as u64, wh, 0, 0, 0]) } }
fn content(fd: i64) -> String {
    let mut b = [0u8; 64];
    let n = unsafe { sc(67, [fd as u64, b.as_mut_ptr() as u64, 64, 0, 0, 0]) };
    String::from_utf8_lossy(&b[..n.max(0) as usize]).replace('\0', "0")
}
fn reset(fd: i64) {
    unsafe {
        sc(46, [fd as u64, 0, 0, 0, 0, 0]);
        sc(68, [fd as u64, b"0123456789".as_ptr() as u64, 10, 0, 0, 0]);
    }
    seek(fd, 2, 0);
}
fn main() {
    let out = std::io::stdout();
    let mut out = out.lock();
    let fd = open(0o102);
    let flags: [u64; 13] = [0, 1, 2, 4, 8, 0x10, 0x20, 0x30, 0x40, 0x80, 0x100, 0x200, 1 << 32];
    for off in [4i64, -1, -2] {
        for f in flags {
            reset(fd);
            let r = rd(fd, 2, off, 0, f);
            let got = unsafe { String::from_utf8_lossy(&(&*(&raw const BUF))[..6]).into_owned() };
            writeln!(out, "read off={off} flags={f:#x}: r={r} got={got} pos={}", seek(fd, 0, 1)).unwrap();
            reset(fd);
            let r = wr(fd, 2, off, 0, f);
            writeln!(out, "write off={off} flags={f:#x}: r={r} file={} pos={}", content(fd), seek(fd, 0, 1)).unwrap();
        }
    }
    reset(fd);
    writeln!(out, "pos_h ignored: {} {}", rd(fd, 2, 4, 77, 0), wr(fd, 2, 4, 77, 0)).unwrap();
    writeln!(out, "bad flag, no buffers: {} {}", rd(fd, 0, 4, 0, 0x200), wr(fd, 0, 4, 0, 0x200)).unwrap();
    writeln!(out, "bad flag, no buffers, off -1: {} {}", rd(fd, 0, -1, 0, 0x200), wr(fd, 0, -1, 0, 0x200)).unwrap();
    writeln!(out, "bad fd, bad flag: {} {} {} {}", rd(99, 2, 0, 0, 0x200), wr(99, 2, 0, 0, 0x200), rd(99, 2, -1, 0, 0), wr(99, 2, -1, 0, 0)).unwrap();
    writeln!(out, "too many buffers: {} {}", rd(fd, 2000, 0, 0, 0), wr(fd, 2000, -1, 0, 0)).unwrap();
    writeln!(out, "past end: r={}", rd(fd, 2, 100, 0, 0)).unwrap();
    let ro = open(0);
    writeln!(out, "write to read-only: {} {} {}", wr(ro, 2, 0, 0, 0), wr(ro, 2, -1, 0, 0), wr(ro, 2, 0, 0, 0x200)).unwrap();
    let wo = open(1);
    writeln!(out, "read from write-only: {} {}", rd(wo, 2, 0, 0, 0), rd(wo, 2, -1, 0, 0)).unwrap();
    let ap = open(0o2002);
    for (off, f) in [(0i64, 0u64), (0, 0x20), (-1, 0), (-1, 0x20)] {
        reset(ap);
        let r = wr(ap, 2, off, 0, f);
        writeln!(out, "O_APPEND write off={off} flags={f:#x}: r={r} file={} pos={}", content(ap), seek(ap, 0, 1)).unwrap();
    }
    let mut p = [0i32; 2];
    unsafe { sc(59, [p.as_mut_ptr() as u64, 0, 0, 0, 0, 0]) };
    let (pr, pw) = (p[0] as i64, p[1] as i64);
    writeln!(out, "pipe with offset: {} {}", rd(pr, 2, 0, 0, 0), wr(pw, 2, 0, 0, 0)).unwrap();
    writeln!(out, "pipe off -1: write {} read {}", wr(pw, 2, -1, 0, 0), rd(pr, 2, -1, 0, 0)).unwrap();
    for f in flags {
        let w = wr(pw, 2, -1, 0, f);
        if w < 0 { wr(pw, 2, -1, 0, 0); }
        let r = rd(pr, 2, -1, 0, f);
        if r < 0 { rd(pr, 2, -1, 0, 0); }
        writeln!(out, "pipe flags={f:#x}: write {w} read {r}").unwrap();
    }
    writeln!(out, "empty pipe NOWAIT: {}", rd(pr, 2, -1, 0, 8)).unwrap();
    writeln!(out, "stdout off -1: {}", wr(1, 0, -1, 0, 0)).unwrap();
}
