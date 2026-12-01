from keystone import *
from capstone import *
TRAMP, DATA, HOOK = 0xBBF480, 0xBBF800, 0x9E49EC
asm = """
tramp:
  ldr r12, lit
  ldr r12, [r12]
  cmp r12, #0
  beq orig
  push {r4, r5, r6, r7, r8, lr}
  mov r4, r0
  ldr r5, lit
  ldr r6, [r5, #0x14]
  cmp r6, r4
  beq passA
  str r4, [r5, #0x14]
  add r0, r5, #0x18
  add r1, r4, #0x29
  bl copy
  add r0, r5, #0x40
  add r1, r4, #0x29
  bl copy
passA:
  add r0, r4, #0x29
  add r1, r5, #0x18
  bl copy
  mov r0, r4
  add r1, r5, #4
  bl orig
  add r0, r5, #0x18
  add r1, r4, #0x29
  bl copy
  add r0, r4, #0x29
  add r1, r5, #0x40
  bl copy
  mov r0, r4
  add r1, r5, #0xc
  bl orig
  add r0, r5, #0x40
  add r1, r4, #0x29
  bl copy
  pop {r4, r5, r6, r7, r8, pc}
orig:
  push {r4, r5, r6, r7, r8, lr}
  b 0x%x
copy:
  mov r2, #0x23
cl:
  ldrb r3, [r1], #1
  strb r3, [r0], #1
  subs r2, r2, #1
  bne cl
  bx lr
lit:
  .word 0x%x
""" % (HOOK + 4, DATA)
ks = Ks(KS_ARCH_ARM, KS_MODE_ARM)
code, _ = ks.asm(asm, TRAMP)
code = bytes(code)
hook, _ = ks.asm('b 0x%x' % TRAMP, HOOK)
md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
for i in md.disasm(code, TRAMP): print('%x %s %s' % (i.address, i.mnemonic, i.op_str))
print('HOOK', bytes(hook).hex())
print('LEN', len(code))
print('CPP', ', '.join('0x%02X' % b for b in code))
