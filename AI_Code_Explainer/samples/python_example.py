def calculate_average(numbers):
    total = 0
    for number in numbers:
        total += number
    return total / len(numbers)


if __name__ == "__main__":
    print(calculate_average([10, 20, 30, 40]))

