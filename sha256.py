class Hasher():
    def text_to_binary(self, text_input):
        binary_input = ""
        for char in text_input: 
            byte = f"{ord(char):08b}"
            binary_input += byte
        return binary_input
    
    def sha256(self, binary_input):
        input_len = len(binary_input)

        padded = binary_input + "1"
        padded += "0" * ((448 - len(padded) % 512) % 512)
        preprocessed_input = padded + f"{input_len:064b}"

        blocks = [
            [preprocessed_input[j:j+512][i:i+32] for i in range(0, 512, 32)]
            for j in range(0, len(preprocessed_input), 512)
        ]

        # INITIAL HASH VALUES & CONSTANTS
        prime_numbers = [
            2, 3, 5, 7, 11, 13, 17, 19, 
            23, 29, 31, 37, 41, 43, 47, 53, 
            59, 61, 67, 71, 73, 79, 83, 89, 
            97, 101, 103, 107, 109, 113, 127, 131, 
            137, 139, 149, 151, 157, 163, 167, 173,
            179, 181, 191, 193, 197, 199, 211, 223, 
            227, 229, 233, 239, 241, 251, 257, 263, 
            269, 271, 277, 281, 283, 293, 307, 311
        ]
        def binary_fractional_parts(prime_numers_list, root):
            parts = []
            for num in prime_numers_list:
                num **= root
                num %= 1
                bits = ""
                for _ in range(32):
                    num *= 2
                    bits += "1" if num > 1 else "0"
                    num -= 1 if num > 1 else 0
                parts.append(bits)
            return parts

        hs = binary_fractional_parts(prime_numbers[:8], 1/2)

        constants = binary_fractional_parts(prime_numbers, 1/3)
                
        # PROCESSING
        # Processing functions:
        def rotate(word, step): return  word[-step:] + word[:-step]

        def shift(word, step): return ("0" * step) + word[:-step]

        def xor(*words):
            result = ""
            for i in range(32):
                sum = 0
                for word in words:
                    sum += int(word[i])
                result += str(sum % 2)
            return result

        def add(*words):
            result = ""
            carry = 0
            for i in range(31, -1, -1):
                sum = 0
                for word in words:
                    sum += int(word[i])
                sum += carry
                result = str(sum % 2) + result
                carry = sum // 2
            return result

        def sigma0(word): return xor(rotate(word, 7), rotate(word, 18), shift(word, 3))

        def sigma1(word): return xor(rotate(word, 17), rotate(word, 19), shift(word, 10))

        def sum0(word): return xor(rotate(word, 2), rotate(word, 13), rotate(word, 22))

        def sum1(word): return xor(rotate(word, 6), rotate(word, 11), rotate(word, 25))

        def choose(e, f, g):
            # e: 0 -> g, 1 -> f
            result = ""
            for i, bit in enumerate(e):
                if bit == "0":
                    result += g[i]
                else:
                    result += f[i]
            return result

        def majority(a, b, c):
            res = ""
            for i, j, k in zip(a,b,c):
                sum = int(i) + int(j) + int(k)
                res += "0" if sum < 2 else "1"
            return res
                
        for block in blocks:
            schedule = []
            for word in block:
                schedule.append(word)
            for i in range(16, 64):
                word = add(
                    sigma1(schedule[i-2]),
                    schedule[i-7],
                    sigma0(schedule[i-15]),
                    schedule[i-16]
                )
                schedule.append(word)
                
            a, b, c, d, e, f, g, h = hs
            
            for i in range(64):
                T1 = add(h, sum1(e), choose(e, f, g), constants[i], schedule[i])
                T2 = add(sum0(a), majority(a, b, c))
                h = g
                g = f
                f = e
                e = add(d, T1)
                d = c
                c = b
                b = a
                a = add(T1, T2)
                
            hs[0] = add(a, hs[0])
            hs[1] = add(b, hs[1])
            hs[2] = add(c, hs[2])
            hs[3] = add(d, hs[3])
            hs[4] = add(e, hs[4])
            hs[5] = add(f, hs[5])
            hs[6] = add(g, hs[6])
            hs[7] = add(h, hs[7])    
            
        hash = ''.join(hs)
        return hash
    
    
hasher = Hasher()
hash = hasher.sha256(hasher.text_to_binary("Works great!"))
print(hex(int(hash, 2)))
