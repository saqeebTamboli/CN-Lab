def simulate_leaky_bucket(capacity, processing_rate, incoming_packets):
    if capacity <= 0 or processing_rate <= 0:
        raise ValueError("Capacity and processing rate must be positive.")
    if any(packet < 0 for packet in incoming_packets):
        raise ValueError("Incoming packet counts cannot be negative.")

    queued = 0
    print(f"Bucket capacity: {capacity}")
    print(f"Processing rate: {processing_rate}")
    print(f"{'Time':<8}{'Arrived':<12}{'Sent':<10}{'Queued':<10}{'Dropped'}")

    for time, arrived in enumerate(incoming_packets, start=1):
        queued += arrived
        dropped = max(0, queued - capacity)
        queued = min(queued, capacity)
        sent = min(queued, processing_rate)
        queued -= sent
        print(f"{time:<8}{arrived:<12}{sent:<10}{queued:<10}{dropped}")

    time = len(incoming_packets) + 1
    while queued:
        sent = min(queued, processing_rate)
        queued -= sent
        print(f"{time:<8}{0:<12}{sent:<10}{queued:<10}{0}")
        time += 1


if __name__ == "__main__":
    simulate_leaky_bucket(capacity=10, processing_rate=3, incoming_packets=[5, 8, 4, 6, 2])
