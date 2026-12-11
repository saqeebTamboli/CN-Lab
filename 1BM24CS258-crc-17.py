
MAX_BITS = 4096

GENERATOR = "10001000000100001"


def divide_bits(bits, generator):
    bits = list(bits)
    generator_count = len(generator)

    for i in range(len(bits) - generator_count + 1):
        if bits[i] == '1':
            for j in range(generator_count):
                if bits[i + j] == generator[j]:
                    bits[i + j] = '0'
                else:
                    bits[i + j] = '1'

    return ''.join(bits)


def is_binary(bits):
    return len(bits) > 0 and all(bit in '01' for bit in bits)


def main():

    generator_count = len(GENERATOR)
    checksum_bits = generator_count - 1

    print("CRC-CCITT (16-bit) generator:", GENERATOR)

    message = input("Enter the message bits: ")

    if not is_binary(message) or len(message) + checksum_bits >= MAX_BITS:
        print("Invalid or oversized binary message.")
        return

    message_count = len(message)

    # Append zeros to message
    working = message + '0' * checksum_bits

    # Perform CRC division
    working = divide_bits(working, GENERATOR)

    # Extract checksum
    checksum = working[message_count:]

    # Generate transmitted codeword
    codeword = message + checksum

    print("CRC checksum:", checksum)
    print("Transmitted codeword:", codeword)

    # Read received codeword
    received = input("Enter the received codeword bits: ")

    if not is_binary(received) or len(received) < generator_count:
        print("Invalid or oversized binary codeword.")
        return

    # Check received codeword
    working = divide_bits(received, GENERATOR)

    has_error = False

    for bit in working[-checksum_bits:]:
        if bit != '0':
            has_error = True
            break

    if has_error:
        print("Error detected: the received codeword is corrupted.")
    else:
        print("No error detected: the received codeword is valid.")


if __name__ == "__main__":
    main()
