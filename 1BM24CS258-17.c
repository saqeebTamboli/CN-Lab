#include <stdio.h>
#include <string.h>

#define MAX_BITS 4096
#define GENERATOR "10001000000100001"

static void divide_bits(char *bits, size_t bit_count, size_t generator_count)
{
    size_t i;
    size_t j;

    for (i = 0; i + generator_count <= bit_count; ++i) {
        if (bits[i] == '1') {
            for (j = 0; j < generator_count; ++j) {
                bits[i + j] = bits[i + j] == GENERATOR[j] ? '0' : '1';
            }
        }
    }
}

static int is_binary(const char *bits)
{
    size_t i;

    if (bits[0] == '\0') {
        return 0;
    }
    for (i = 0; bits[i] != '\0'; ++i) {
        if (bits[i] != '0' && bits[i] != '1') {
            return 0;
        }
    }
    return 1;
}

static int read_bits(const char *prompt, char *buffer, size_t size)
{
    size_t length;

    printf("%s", prompt);
    if (fgets(buffer, (int)size, stdin) == NULL) {
        return 0;
    }
    buffer[strcspn(buffer, "\r\n")] = '\0';
    length = strlen(buffer);
    return length < size - 1 && is_binary(buffer);
}

int main(void)
{
    char message[MAX_BITS];
    char working[MAX_BITS];
    char codeword[MAX_BITS];
    char received[MAX_BITS];
    const size_t generator_count = strlen(GENERATOR);
    const size_t checksum_bits = generator_count - 1;
    size_t message_count;
    size_t received_count;
    size_t i;
    int has_error = 0;

    printf("CRC-CCITT (16-bit) generator: %s\n", GENERATOR);
    if (!read_bits("Enter the message bits: ", message, sizeof(message))) {
        fprintf(stderr, "Invalid or oversized binary message.\n");
        return 1;
    }

    message_count = strlen(message);
    if (message_count + checksum_bits >= sizeof(working)) {
        fprintf(stderr, "Message is too long.\n");
        return 1;
    }

    memcpy(working, message, message_count);
    memset(working + message_count, '0', checksum_bits);
    working[message_count + checksum_bits] = '\0';
    divide_bits(working, message_count + checksum_bits, generator_count);

    memcpy(codeword, message, message_count);
    memcpy(codeword + message_count, working + message_count, checksum_bits);
    codeword[message_count + checksum_bits] = '\0';

    printf("CRC checksum: ");
    printf("%s\n", codeword + message_count);
    printf("Transmitted codeword: %s\n", codeword);

    if (!read_bits("Enter the received codeword bits: ", received, sizeof(received))) {
        fprintf(stderr, "Invalid or oversized binary codeword.\n");
        return 1;
    }

    received_count = strlen(received);
    if (received_count < generator_count) {
        fprintf(stderr, "Received codeword is shorter than the generator.\n");
        return 1;
    }

    memcpy(working, received, received_count + 1);
    divide_bits(working, received_count, generator_count);
    for (i = received_count - checksum_bits; i < received_count; ++i) {
        if (working[i] != '0') {
            has_error = 1;
            break;
        }
    }

    if (has_error) {
        printf("Error detected: the received codeword is corrupted.\n");
    } else {
        printf("No error detected: the received codeword is valid.\n");
    }
    return 0;
}