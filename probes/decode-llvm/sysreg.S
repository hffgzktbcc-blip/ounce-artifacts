// 99 system-register words, one stub each. Usage: ./sysreg <index>. Exit 0 = the word ran, 132 = SIGILL.
.text
.globl _start
_start:
    ldr x1, [sp, #16]
    mov x2, #0
    mov x3, #10
1:  ldrb w4, [x1], #1
    cbz w4, 2f
    sub w4, w4, #48
    madd x2, x2, x3, x4
    b 1b
2:  adr x16, table
    add x16, x16, x2, lsl #4
    mov x0, #0
    mov x1, #0
    mov x2, #0
    mov x3, #0
    mov x4, #0
    mov x5, #0
    mov x6, #0
    mov x7, #0
    mov x8, #0
    mov x9, #0
    mov x10, #0
    mov x11, #0
    mov x12, #0
    mov x13, #0
    mov x14, #0
    mov x15, #0
    mov x17, #0
    mov x18, #0
    mov x19, #0
    mov x20, #0
    mov x21, #0
    mov x22, #0
    mov x23, #0
    mov x24, #0
    mov x25, #0
    mov x26, #0
    mov x27, #0
    mov x28, #0
    mov x29, #0
    mov x30, #0
    br x16
.balign 16
table:
    .inst 0xd51c4fa5
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd535cd36
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5163895
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51b43c5
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51e0d75
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd516fda0
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53cafa9
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd538bec1
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd534fdbc
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53d5cdf
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53bcebd
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53f2b71
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53c199a
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51c2f7b
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51fa6d3
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53d1d45
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd538511a
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd532410c
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd531e182
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53b1fe7
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5189cff
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5321045
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53f5a90
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53239c0
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd519b37d
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53db0a3
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51ebbec
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd514b363
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51025cb
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5170acb
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53d8f50
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5368a3d
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5116db9
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53ba50e
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51fa2b2
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51bb481
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd537c519
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53051a2
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53ff666
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51a49f7
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53c3861
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd533e075
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53f9685
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5111483
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53626e4
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5310bfc
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5330da3
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5399868
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5315a0f
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51562e2
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5328177
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd536c001
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51007ae
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd515b907
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53f9a9f
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51eca3a
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd519c15f
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53197ee
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd513c57d
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd530bf9e
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51c0827
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd535673b
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53f0b8c
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53f39bb
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53472db
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53eda2b
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd513a78f
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd515a2e1
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53c54cf
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5189fcf
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5393228
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53a400f
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53a3a76
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd533fccb
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd537be4a
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53fc9d2
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53365b2
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51d2f3e
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53b7ccf
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5313f8d
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53a7458
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5379402
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53325d6
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5353591
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5383bec
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd533079d
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53f6d60
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51232af
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53f1266
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51aa485
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53ccc0b
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd5338d2d
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd513acd4
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51b61ff
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53a88db
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd513b3ff
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51dde1a
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53df9ac
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd51f989c
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd503201f
    mov x0, #0
    mov x8, #93
    svc #0
    .inst 0xd53bd040
    mov x0, #0
    mov x8, #93
    svc #0
