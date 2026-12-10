use std::arch::asm;
#[repr(C)]
struct Iov { base: *mut u8, len: usize }
unsafe fn sc(n: u64, a: [u64; 6]) -> i64 {
    let r: i64;
    unsafe { asm!("svc 0", in("x8") n, inlateout("x0") a[0] => r, in("x1") a[1], in("x2") a[2], in("x3") a[3], in("x4") a[4], in("x5") a[5]) };
    r
}
fn main() {
    let mut p = [0i32; 2];
    unsafe { sc(59, [p.as_mut_ptr() as u64, 0, 0, 0, 0, 0]) };
    let r = p[0] as u64;
    let t = std::thread::spawn(move || {
        let mut b = [0u8; 8];
        let v = [Iov { base: b.as_mut_ptr(), len: 8 }];
        let n = unsafe { sc(286, [r, v.as_ptr() as u64, 1, !0, 0, 0]) };
        println!("reader woke: r={n} got={}", String::from_utf8_lossy(&b[..n.max(0) as usize]));
    });
    for _ in 0..100 { std::thread::yield_now(); }
    println!("writing");
    let v = [Iov { base: b"hello".as_ptr() as *mut u8, len: 5 }];
    unsafe { sc(287, [p[1] as u64, v.as_ptr() as u64, 1, !0, 0, 0]) };
    t.join().unwrap();
}
