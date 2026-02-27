#!/usr/bin/env python3
import sys
from des_tables import IP, FP, E, P, PC1, PC2, SHIFTS, SBOX


# helpers 
def perm(bits, table):
    return ''.join(bits[i-1] for i in table)

def rotl(s, n):
    return s[n:] + s[:n]

def xorb(a, b):
    return ''.join('1' if i != j else '0' for i, j in zip(a, b))


# DES core 
def sbox_sub(x48):
    out = []
    for i in range(8):
        block = x48[6*i:6*i+6]
        row = int(block[0] + block[5], 2)
        col = int(block[1:5], 2)
        out.append(f"{SBOX[i][row][col]:04b}")
    return ''.join(out)

def f(R32, K48):
    expanded = perm(R32, E)
    x = xorb(expanded, K48)
    sb = sbox_sub(x)
    return perm(sb, P)

def generate_round_keys(key64):
    key56 = perm(key64, PC1)
    C, D = key56[:28], key56[28:]

    keys = []
    for shift in SHIFTS:
        C = rotl(C, shift)
        D = rotl(D, shift)
        keys.append(perm(C + D, PC2))

    return keys # K1..K16


# input 
def read_input(path):
    ct = key = None
    with open(path, "r") as f:
        for line in f:
            line = line.strip().replace(" ", "")
            if line.startswith("CT="):
                ct = line.split("=")[1]
            if line.startswith("KEY="):
                key = line.split("=")[1]

    if not ct or not key:
        print("Error: input file must contain CT=... and KEY=...")
        sys.exit(1)

    if len(ct) != 64 or len(key) != 64:
        print("Error: CT and KEY must both be 64 bits.")
        sys.exit(1)

    return ct, key


# main 
def main():
    if len(sys.argv) != 2:
        print("Usage: python3 q3.py input.txt")
        sys.exit(1)

    input_file = sys.argv[1]
    ct, key = read_input(input_file)

    round_keys = generate_round_keys(key)

    print("\nRound Keys (K1..K16):")
    for i, k in enumerate(round_keys, 1):
        print(f"K{i:02d}: {k}")

    print("\n--- Decryption Trace ---\n")

    ip = perm(ct, IP)
    L, R = ip[:32], ip[32:]

    print(f"L0: {L}")
    print(f"R0: {R}\n")

    # decrypt uses keys in reverse order
    for r in range(1, 17):
        k = round_keys[16 - r]
        fout = f(R, k)
        L, R = R, xorb(L, fout)

        print(f"Round {r:02d} (use K{16-r+1:02d})")
        print(f"f : {fout}")
        print(f"L{r}: {L}")
        print(f"R{r}: {R}\n")

    preoutput = R + L # final swap
    plaintext_bits = perm(preoutput, FP)
    plaintext_bytes = int(plaintext_bits, 2).to_bytes(8, "big")

    print("Plaintext bits :", plaintext_bits)
    print("Plaintext ASCII:", plaintext_bytes.decode("latin1"))


if __name__ == "__main__":
    main()