from keystone import *
from capstone import *
TRAMP, DATA, HOOK = 0xBBF480, 0xBBF800, 0x9E49EC
N = 0x23  # ctl+0x29 .. ctl+0x4B
# 1 = private to a gesture (one copy per player), 0 = shared (camera timers, flags...)
mask = [0] * N
for off in [0x29, 0x2a, 0x2c] + list(range(0x30, 0x48)):
    mask[off - 0x29] = 1
asm = """
tramp:
  ldr r12, lit_data
  ldr r12, [r12]
  cmp r12, #0
  beq orig
  push {r4, r5, r6, r7, r8, lr}
  mov r8, r0
  add r4, r0, #0x29
  ldr r5, lit_data
  ldr r7, lit_mask
  ldr r6, [r5, #0x14]
  cmp r6, r8
  beq sync
  str r8, [r5, #0x14]
  add r0, r5, #0x18
  mov r1, r4
  bl copyall
  add r0, r5, #0x40
  mov r1, r4
  bl copyall
  add r0, r5, #0x68
  mov r1, r4
  bl copyall
sync:
  mov r2, #0
s_loop:
  ldrb r3, [r7, r2]
  cmp r3, #0
  beq s_next
  ldrb r3, [r4, r2]
  add r12, r5, #0x68
  ldrb r6, [r12, r2]
  cmp r3, r6
  beq s_next
  add r12, r5, #0x18
  strb r3, [r12, r2]
  add r12, r5, #0x40
  strb r3, [r12, r2]
s_next:
  add r2, r2, #1
  cmp r2, #%d
  blt s_loop
  mov r0, r4
  add r1, r5, #0x18
  bl mcopy
  mov r0, r8
  add r1, r5, #4
  bl orig
  add r0, r5, #0x18
  mov r1, r4
  bl mcopy
  mov r0, r4
  add r1, r5, #0x40
  bl mcopy
  mov r0, r8
  add r1, r5, #0xc
  bl orig
  add r0, r5, #0x40
  mov r1, r4
  bl mcopy
  ldrh r3, [r5, #0x10]
  cmp r3, #0
  bne useB
  ldrh r3, [r5, #0x8]
  cmp r3, #0
  beq useB
  add r6, r5, #0x18
  b final
useB:
  add r6, r5, #0x40
final:
  mov r0, r4
  mov r1, r6
  bl mcopy
  add r0, r5, #0x68
  mov r1, r6
  bl mcopy
  pop {r4, r5, r6, r7, r8, pc}
orig:
  push {r4, r5, r6, r7, r8, lr}
  b 0x%x
mcopy:
  ldr r12, lit_mask
  mov r2, #0
mc_l:
  ldrb r3, [r12, r2]
  cmp r3, #0
  ldrbne r3, [r1, r2]
  strbne r3, [r0, r2]
  add r2, r2, #1
  cmp r2, #%d
  blt mc_l
  bx lr
copyall:
  mov r2, #0
ca_l:
  ldrb r3, [r1, r2]
  strb r3, [r0, r2]
  add r2, r2, #1
  cmp r2, #%d
  blt ca_l
  bx lr
lit_data:
  .word 0x%x
lit_mask:
  .word 0
""" % (N, HOOK + 4, N, N, DATA)
ks = Ks(KS_ARCH_ARM, KS_MODE_ARM)
code, _ = ks.asm(asm, TRAMP)
code = bytearray(code)
mask_addr = TRAMP + len(code)
code[-4:] = mask_addr.to_bytes(4, 'little')   # lit_mask -> the table right after the code
code += bytes(mask)
while len(code) % 4: code.append(0)
assert TRAMP + len(code) <= DATA
md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
for i in md.disasm(bytes(code[:len(code) - len(mask) - 1]), TRAMP): print('%x %s %s' % (i.address, i.mnemonic, i.op_str))
print('LEN', len(code), 'mask@', hex(mask_addr))
print('CPP', ', '.join('0x%02X' % b for b in code))
