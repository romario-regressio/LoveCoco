def print_users(*names):
    for number, name in enumerate(names, start=1):
        print(f"{number}. {name}")

print_users("Alice", "Bob", "Carol")