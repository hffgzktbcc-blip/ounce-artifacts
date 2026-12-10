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
    let path = |p: &[u8], f: u64| unsafe { sc(56, [-100i64 as u64, p.as_ptr() as u64, f, 0, 0, 0]) };
    let null = path(b"/dev/null\0", 2);
    let rnd = path(b"/dev/urandom\0", 0);
    let ev = unsafe { sc(19, [7, 0o4000, 0, 0, 0, 0]) };
    let mut sp = [0i32; 2];
    unsafe { sc(199, [1, 1, 0, sp.as_mut_ptr() as u64, 0, 0]) };
    let ve = [Iov { base: b"abcdefgh".as_ptr() as *mut u8, len: 8 }];
    for f in [0u64, 1, 2, 8, 0x10, 0x20, 0x30, 0x100, 0x200] {
        println!("null flags={f:#x}: read {} write {}", rd(null, 2, -1, 0, f), wr(null, 2, -1, 0, f));
        println!("urandom flags={f:#x}: read {}", rd(rnd, 2, -1, 0, f));
        let w = unsafe { sc(287, [ev as u64, ve.as_ptr() as u64, 1, !0, 0, f]) };
        println!("eventfd flags={f:#x}: write {w} read {}", { let mut b = [0u8; 8]; let v = [Iov { base: b.as_mut_ptr(), len: 8 }]; unsafe { sc(286, [ev as u64, v.as_ptr() as u64, 1, !0, 0, f]) } });
        println!("socket flags={f:#x}: write {} read {}", wr(sp[0] as i64, 2, -1, 0, f), rd(sp[1] as i64, 2, -1, 0, f));
    }
    println!("null at offset: {} {}", rd(null, 2, 5, 0, 0), wr(null, 2, 5, 0, 0));
    println!("eventfd/socket at offset: {} {}", rd(ev, 2, 0, 0, 0), wr(sp[0] as i64, 2, 0, 0, 0));
    println!("empty socket NOWAIT: {}", rd(sp[0] as i64, 2, -1, 0, 8));
    let dir = path(b"/tmp\0", 0);
    println!("directory: {} {}", rd(dir, 2, 0, 0, 0), rd(dir, 2, -1, 0, 0));
}
