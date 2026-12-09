// Hostile timerfd break-test. Raw syscalls; timing-dependent results are printed as booleans with wide margins.
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/uio.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

struct its { struct timespec interval, value; };
#define BAD ((void *)1)
#define MS 1000000L

static long R(long x) { return x < 0 ? -errno : x; }
static long tcreate(long clk, long fl) { return R(syscall(SYS_timerfd_create, clk, fl)); }
static long tset(long fd, long fl, const struct its *n, struct its *o) { return R(syscall(SYS_timerfd_settime, fd, fl, n, o)); }
static long tget(long fd, struct its *c) { return R(syscall(SYS_timerfd_gettime, fd, c)); }
static void sleep_ms(long ms) { struct timespec t = {ms / 1000, (ms % 1000) * MS}; nanosleep(&t, 0); }
static struct its mk(long is, long in, long vs, long vn) { struct its s = {{is, in}, {vs, vn}}; return s; }
static long pollin(int fd) {
  struct { int fd; short ev, rev; } p = {fd, 1, 0};
  long r = R(syscall(SYS_ppoll, &p, 1, &(struct timespec){0, 0}, 0, 8));
  return r < 0 ? r : (r == 0 ? 0 : p.rev);
}
static long rd8(int fd, uint64_t *v) { *v = 0; return R(read(fd, v, 8)); }
static int inr(long v, long lo, long hi) { return v >= lo && v <= hi; }
static long ns(const struct timespec *t) { return t->tv_sec * 1000000000L + t->tv_nsec; }

int main(void) {
  struct its z = mk(0, 0, 0, 0), g, o;
  uint64_t v;
  // create: clock ids
  for (long c = -1; c <= 12; c++) printf("create_clk%ld=%ld\n", c, ({ long r = tcreate(c, 0); if (r >= 0) close(r); r < 0 ? r : 0; }));
  printf("create_clk99=%ld\n", ({ long r = tcreate(99, 0); if (r >= 0) close(r); r < 0 ? r : 0; }));
  printf("create_clk_big=%ld\n", ({ long r = tcreate(0x100000001L, 0); if (r >= 0) close(r); r < 0 ? r : 0; }));
  // create: flags
  long fls[] = {0x1000, 1, 2, 0x800000, 04000 | 02000000, 04000 | 0x1000, 02000000, 04000};
  for (unsigned i = 0; i < sizeof fls / sizeof *fls; i++)
    printf("create_flags_%lx=%ld\n", fls[i], ({ long r = tcreate(1, fls[i]); if (r >= 0) close(r); r < 0 ? r : 0; }));
  // cloexec / nonblock visible through fcntl, and the first descriptor number
  long a = tcreate(1, 0), b = tcreate(1, 04000 | 02000000);
  printf("fd_first_ge3=%d\n", a >= 3);
  printf("fcntl_getfd_plain=%d getfd_cloexec=%d\n", fcntl(a, F_GETFD), fcntl(b, F_GETFD));
  printf("fcntl_getfl_plain=%#x getfl_nonblock=%#x\n", fcntl(a, F_GETFL), fcntl(b, F_GETFL));
  // read: size checks and EAGAIN
  printf("read_len0_nb=%ld read_len7_nb=%ld read_len9_nb=%ld\n", R(read(b, &v, 0)), R(read(b, &v, 7)), rd8(b, &v));
  printf("read_len7_plain_unarmed=%ld\n", R(read(a, &v, 7)));
  printf("read_badptr_unarmed_nb=%ld\n", R(read(b, BAD, 8)));
  printf("read_len7_badptr=%ld\n", R(read(b, BAD, 7)));
  printf("write_tfd=%ld\n", R(write(b, &v, 8)));
  printf("lseek_tfd=%ld\n", R(lseek(b, 0, SEEK_SET)));
  { struct stat st; int r = fstat(b, &st); printf("fstat=%d mode=%o\n", r, r == 0 ? st.st_mode : 0); }
  // gettime: disarmed
  g = mk(7, 7, 7, 7);
  printf("gettime_unarmed=%ld %ld.%ld/%ld.%ld\n", tget(b, &g), (long)g.interval.tv_sec, g.interval.tv_nsec, (long)g.value.tv_sec, g.value.tv_nsec);
  // settime argument checking and ordering
  struct its ok = mk(0, 0, 10, 0);
  printf("set_flags100=%ld set_flags4=%ld set_flags8=%ld\n", tset(b, 0x100, &ok, 0), tset(b, 4, &ok, 0), tset(b, 8, &ok, 0));
  printf("set_cancel_only_mono=%ld set_cancel_abs_mono=%ld\n", tset(b, 2, &ok, 0), tset(b, 3, &ok, 0));
  struct its far = mk(0, 0, 1L << 40, 0);
  { long r = tcreate(0, 0);
    struct its fr = mk(0, 0, 1L << 40, 0);
    printf("set_cancel_only_real=%ld set_cancel_abs_real=%ld\n", tset(r, 2, &fr, 0), tset(r, 3, &fr, 0)); close(r); }
  struct its bad1 = mk(0, 0, 1, 1000000000L), bad2 = mk(0, 0, -1, 0), bad3 = mk(0, -1, 1, 0), bad4 = mk(-1, 0, 1, 0), bad5 = mk(0, 1000000000L, 1, 0);
  printf("set_nsec_1e9=%ld set_sec_neg=%ld set_int_nsec_neg=%ld set_int_sec_neg=%ld set_int_nsec_1e9=%ld\n",
         tset(b, 0, &bad1, 0), tset(b, 0, &bad2, 0), tset(b, 0, &bad3, 0), tset(b, 0, &bad4, 0), tset(b, 0, &bad5, 0));
  printf("set_null_new=%ld set_badptr_new=%ld set_badfd_nullnew=%ld set_badfd_goodnew=%ld set_badfd_badflags=%ld set_badfd_badtime=%ld\n",
         tset(b, 0, 0, 0), tset(b, 0, BAD, 0), tset(999, 0, 0, 0), tset(999, 0, &ok, 0), tset(999, 0x100, &ok, 0), tset(999, 0, &bad1, 0));
  printf("set_negfd=%ld set_hugefd=%ld\n", tset(-1, 0, &ok, 0), R(syscall(SYS_timerfd_settime, 0x100000000L + b, 0, &ok, 0)));
  int efd = (int)syscall(SYS_eventfd2, 0, 0);
  int nonfd = 1;
  printf("set_on_eventfd=%ld set_on_stdout=%ld get_on_eventfd=%ld get_on_stdout=%ld get_badfd=%ld get_negfd=%ld\n",
         tset(efd, 0, &ok, 0), tset(nonfd, 0, &ok, 0), tget(efd, &g), tget(nonfd, &g), tget(999, &g), tget(-1, &g));
  printf("set_on_eventfd_badflags=%ld set_on_eventfd_nullnew=%ld get_on_eventfd_null=%ld get_badfd_null=%ld get_on_stdout_null=%ld\n",
         tset(efd, 0x100, &ok, 0), tset(efd, 0, 0, 0), tget(efd, 0), tget(999, 0), tget(nonfd, 0));
  printf("read_on_eventfd_len4=%ld\n", R(read(efd, &v, 4)));
  // the failed settimes above must not have armed anything
  g = mk(7, 7, 7, 7);
  printf("gettime_armed_by_earlier_ok_sets=%ld %d\n", tget(b, &g), g.value.tv_sec >= 9 && g.value.tv_sec <= 10);
  // gettime EFAULT
  printf("get_null=%ld get_badptr=%ld\n", tget(b, 0), tget(b, BAD));
  // settime EFAULT on old_value: Linux applies the new value first
  printf("set_badptr_old=%ld\n", tset(b, 0, &ok, BAD));
  g = mk(7, 7, 7, 7);
  printf("armed_after_old_efault=%ld %d\n", tget(b, &g), g.value.tv_sec >= 9 && g.value.tv_sec <= 10);
  // disarm and old_value
  o = mk(7, 7, 7, 7);
  printf("disarm=%ld old_armed=%d old_int=%ld/%ld\n", tset(b, 0, &z, &o), o.value.tv_sec >= 9 && o.value.tv_sec <= 10, (long)o.interval.tv_sec, o.interval.tv_nsec);
  o = mk(7, 7, 7, 7);
  printf("disarm_again=%ld old=%ld.%ld/%ld.%ld\n", tset(b, 0, &z, &o), (long)o.interval.tv_sec, o.interval.tv_nsec, (long)o.value.tv_sec, o.value.tv_nsec);
  // interval kept when disarmed with a nonzero interval
  struct its di = mk(5, 0, 0, 0);
  printf("disarm_with_interval=%ld ", tset(b, 0, &di, 0));
  g = mk(7, 7, 7, 7);
  printf("get=%ld %ld.%ld/%ld.%ld\n", tget(b, &g), (long)g.interval.tv_sec, g.interval.tv_nsec, (long)g.value.tv_sec, g.value.tv_nsec);
  // armed gettime and interval
  struct its pa = mk(3, 500, 10, 0);
  printf("arm_periodic=%ld ", tset(b, 0, &pa, 0));
  g = mk(7, 7, 7, 7);
  printf("get=%ld value_ok=%d interval=%ld.%ld\n", tget(b, &g), g.value.tv_sec >= 9 && g.value.tv_sec <= 10, (long)g.interval.tv_sec, g.interval.tv_nsec);
  o = mk(7, 7, 7, 7);
  struct its pb = mk(0, 0, 20, 0);
  printf("rearm=%ld old_val_ok=%d old_int=%ld.%ld\n", tset(b, 0, &pb, &o), o.value.tv_sec >= 9 && o.value.tv_sec <= 10, (long)o.interval.tv_sec, o.interval.tv_nsec);
  printf("unexpired_read_nb=%ld ppoll=%ld\n", rd8(b, &v), pollin(b));
  tset(b, 0, &z, 0);
  // relative one-shot, ppoll before/after, count, reset
  struct its sh = mk(0, 0, 0, 20 * MS);
  printf("arm_20ms=%ld ppoll_before=%ld read_before=%ld\n", tset(b, 0, &sh, 0), pollin(b), rd8(b, &v));
  sleep_ms(80);
  printf("ppoll_after=%ld ", pollin(b));
  g = mk(7, 7, 7, 7);
  printf("get_expired=%ld %ld.%ld/%ld.%ld ", tget(b, &g), (long)g.interval.tv_sec, g.interval.tv_nsec, (long)g.value.tv_sec, g.value.tv_nsec);
  printf("read=%ld val=%llu ", rd8(b, &v), (unsigned long long)v);
  printf("read_again=%ld ppoll_again=%ld\n", rd8(b, &v), pollin(b));
  // ppoll events mask semantics
  tset(b, 0, &sh, 0); sleep_ms(80);
  { struct { int fd; short ev, rev; } p[6] = {{b, 4, 0}, {b, 0x41, 0}, {b, 0, 0}, {b, 0x40, 0}, {b, 5, 0}, {b, 2, 0}};
    long r = R(syscall(SYS_ppoll, p, 6, &(struct timespec){0, 0}, 0, 8));
    printf("ppoll_masks=%ld pollout=%d in_rdnorm=%d none=%d rdnorm=%d in_out=%d pri=%d\n", r, p[0].rev, p[1].rev, p[2].rev, p[3].rev, p[4].rev, p[5].rev); }
  printf("pread=%ld pwrite=%ld ", R(pread(b, &v, 8, 0)), R(pwrite(b, &v, 8, 0)));
  { uint32_t h[2] = {0x55, 0x55}; struct iovec { void *base; size_t len; } i1[1] = {{&v, 16}}, i2[2] = {{&h[0], 4}, {&h[1], 4}}, i3[1] = {{&v, 4}};
    long r1 = R(readv(b, (void *)i1, 1)); tset(b, 0, &sh, 0); sleep_ms(80);
    long r2 = R(readv(b, (void *)i2, 2)); tset(b, 0, &sh, 0); sleep_ms(80);
    long r3 = R(readv(b, (void *)i3, 1)); long r4 = rd8(b, &v);
    printf("readv_16=%ld readv_4_4=%ld/%x/%x readv_4=%ld then=%ld\n", r1, r2, h[0], h[1], r3, r4); }
  printf("drain=%ld\n", rd8(b, &v));
  // absolute times
  struct timespec now; clock_gettime(CLOCK_MONOTONIC, &now);
  struct its ab = mk(0, 0, now.tv_sec + 100, now.tv_nsec);
  printf("abs_future=%ld ", tset(b, 1, &ab, 0));
  g = mk(7, 7, 7, 7);
  printf("get=%ld ok=%d ppoll=%ld\n", tget(b, &g), g.value.tv_sec >= 98 && g.value.tv_sec <= 100, pollin(b));
  struct its ap = mk(0, 0, now.tv_sec, 1);  // never zero (which disarms), and past once 5 ms have gone by; --deterministic starts the clock at 0
  { long r = tset(b, 1, &ap, 0); sleep_ms(5); printf("abs_past=%ld ppoll=%ld ", r, pollin(b)); }  // Linux fires an expired absolute timer from the hrtimer interrupt, not inside settime
  printf("read=%ld val=%llu\n", rd8(b, &v), (unsigned long long)v);
  struct its a0 = mk(0, 0, 0, 0);
  printf("abs_zero_disarms=%ld ", tset(b, 1, &a0, 0));
  printf("ppoll=%ld read=%ld\n", pollin(b), rd8(b, &v));
  // realtime clock timers
  long rt = tcreate(0, 04000);
  struct timespec rn; clock_gettime(CLOCK_REALTIME, &rn);
  struct its ra = mk(0, 0, rn.tv_sec + 100, 0);
  printf("real_abs_future=%ld ", tset(rt, 1, &ra, 0));
  g = mk(7, 7, 7, 7);
  printf("get_ok=%d\n", (tget(rt, &g), g.value.tv_sec >= 98 && g.value.tv_sec <= 100));
  struct its rp = mk(0, 0, rn.tv_sec - 5, 0);
  { long r = tset(rt, 1, &rp, 0); sleep_ms(5); printf("real_abs_past=%ld ppoll=%ld\n", r, pollin(rt)); }
  close(rt);
  long bt = tcreate(7, 04000);
  struct its bs = mk(0, 0, 0, 10 * MS);
  printf("boottime=%ld ", tset(bt, 0, &bs, 0)); sleep_ms(60); printf("ppoll=%ld read=%ld\n", pollin(bt), rd8(bt, &v));
  close(bt);
  // periodic: count, disarm discards, gettime after expiry
  struct its pp = mk(0, 10 * MS, 0, 10 * MS);
  printf("periodic_arm=%ld ", tset(b, 0, &pp, 0)); sleep_ms(75);
  g = mk(7, 7, 7, 7); tget(b, &g);
  printf("get_after=%d ", g.value.tv_sec == 0 && g.value.tv_nsec > 0 && g.value.tv_nsec <= 10 * MS);
  printf("read=%ld n_ok=%d ", rd8(b, &v), v >= 3 && v <= 12);
  printf("get_interval=%ld ", g.interval.tv_nsec);
  sleep_ms(35);
  printf("ppoll=%ld ", pollin(b));
  printf("disarm=%ld read_after_disarm=%ld\n", tset(b, 0, &z, 0), rd8(b, &v));
  // disarm discards expirations that were never read (one-shot too)
  tset(b, 0, &sh, 0); sleep_ms(80);
  printf("expired_then_disarm=%ld ppoll=%ld read=%ld\n", tset(b, 0, &z, 0), pollin(b), rd8(b, &v));
  // re-arm discards unread expirations
  tset(b, 0, &sh, 0); sleep_ms(80);
  struct its f10 = mk(0, 0, 100, 0);
  printf("expired_then_rearm=%ld ppoll=%ld read=%ld\n", tset(b, 0, &f10, 0), pollin(b), rd8(b, &v));
  tset(b, 0, &z, 0);
  // blocking read returns exactly 1 for a one-shot; reads of 16/4096 bytes only fill 8
  struct its ms30 = mk(0, 0, 0, 30 * MS);
  printf("blocking_arm=%ld ", tset(a, 0, &ms30, 0));
  { char big[16]; memset(big, 0x55, sizeof big);
    long r = R(read(a, big, sizeof big)); uint64_t c; memcpy(&c, big, 8);
    printf("blocking_read=%ld val=%llu tail=%02x\n", r, (unsigned long long)c, (unsigned char)big[8]); }
  // blocking read of a periodic timer
  struct its pq = mk(0, 20 * MS, 0, 20 * MS);
  tset(a, 0, &pq, 0);
  { struct timespec t0, t1; clock_gettime(CLOCK_MONOTONIC, &t0);
    long r1 = rd8(a, &v); uint64_t c1 = v; long r2 = rd8(a, &v); clock_gettime(CLOCK_MONOTONIC, &t1);
    printf("blocking_periodic=%ld/%llu %ld/%llu elapsed_ok=%d\n", r1, (unsigned long long)c1, r2, (unsigned long long)v, ns(&t1) - ns(&t0) >= 30 * MS); }
  tset(a, 0, &z, 0);
  // blocking-flag toggled by fcntl
  fcntl(a, F_SETFL, O_NONBLOCK);
  printf("setfl_nonblock_read=%ld\n", rd8(a, &v));
  // read EFAULT with an expired timer
  tset(b, 0, &sh, 0); sleep_ms(80);
  printf("read_badptr_expired=%ld ", R(read(b, BAD, 8)));
  printf("then_read=%ld ppoll=%ld\n", rd8(b, &v), pollin(b));
  // dup shares the timer; close semantics
  int d = dup(b);
  tset(b, 0, &sh, 0); sleep_ms(80);
  printf("dup_ppoll=%ld dup_read=%ld orig_read=%ld ", pollin(d), rd8(d, &v), rd8(b, &v));
  printf("close_orig=%d dup_still=%ld ", close(b), tget(d, &g));
  printf("close_dup=%d get_closed=%ld set_closed=%ld read_closed=%ld\n", close(d), tget(d, &g), tset(d, 0, &ok, 0), rd8(d, &v));
  // a duplicate fd shares nonblocking state; a fresh timerfd after closes still works
  long c2 = tcreate(1, 04000);
  printf("recreate_ok=%d\n", c2 >= 0);
  // many timerfds
  int n = 0; long last = 0;
  for (; n < 2000; n++) { last = tcreate(1, 0); if (last < 0) break; }
  printf("many_created_ge_50=%d\n", n >= 50);
  return 0;
}
