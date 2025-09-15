from collections import defaultdict

# Grammar definition
grammar = {
    'S': ['if I O'],              # if I eelse T
    'I': ['( E ) T'],             # if (E) T
    'O': ['else T', 'e'],         # else T or epsilon
    'T': ['I', 'A', 'a'],         # I or A (where A is terminal, and 'a' is terminal)
    'E': ['b R', 'c R', '( E ) R'], # expressions with b, c, or subexpressions
    'R': ['+ F', '- F', 'e'],     # addition, subtraction, or epsilon
    'F': ['b L', 'c L', '( E ) L'], # factors
    'L': ['&& F', '|| F', 'e'],  # logical operations or epsilon
    'A': ['a']                    # terminal a
}

first = {non_terminal: set() for non_terminal in grammar}
follow = {non_terminal: set() for non_terminal in grammar}


def compute_first():
    change = True
    while change:
        change = False
        for non_terminal, productions in grammar.items():
            for prod in productions:
                for symbol in prod.split():
                    if symbol not in grammar:  # Terminal
                        if symbol not in first[non_terminal]:
                            first[non_terminal].add(symbol)
                            change = True
                        break
                    else:  # Non-terminal
                        for terminal in first[symbol]:
                            if terminal != 'e' and terminal not in first[non_terminal]:
                                first[non_terminal].add(terminal)
                                change = True
                        if 'e' in first[symbol]:
                            continue
                        break
                else:
                    if 'e' not in first[non_terminal]:
                        first[non_terminal].add('e')
                        change = True


def compute_follow():
    follow['S'].add('$')  # Start symbol follows $
    change = True
    while change:
        change = False
        for non_terminal, productions in grammar.items():
            for prod in productions:
                symbols = prod.split()
                for i, symbol in enumerate(symbols):
                    if symbol in grammar:  # Non-terminal
                        for j in range(i + 1, len(symbols)):
                            next_symbol = symbols[j]
                            if next_symbol in grammar:  # Non-terminal
                                for terminal in first[next_symbol]:
                                    if terminal != 'e' and terminal not in follow[symbol]:
                                        follow[symbol].add(terminal)
                                        change = True
                                if 'e' in first[next_symbol]:
                                    continue
                                break
                            else:  # Terminal
                                if next_symbol not in follow[symbol]:
                                    follow[symbol].add(next_symbol)
                                    change = True
                                break
                        else:
                            for terminal in follow[non_terminal]:
                                if terminal not in follow[symbol]:
                                    follow[symbol].add(terminal)
                                    change = True


# Compute FIRST and FOLLOW sets
compute_first()
compute_follow()

# Construct the LL(1) Parsing Table
parsing_table = {non_terminal: {} for non_terminal in grammar}

for non_terminal, productions in grammar.items():
    for prod in productions:
        prod_first = set()
        for symbol in prod.split():
            if symbol in grammar:  # Non-terminal
                prod_first.update(first[symbol])
                if 'e' not in first[symbol]:
                    break
            else:  # Terminal
                prod_first.add(symbol)
                break
        else:
            prod_first.add('e')

        for terminal in prod_first:
            if terminal != 'e':
                parsing_table[non_terminal][terminal] = prod
            else:
                for follow_terminal in follow[non_terminal]:
                    parsing_table[non_terminal][follow_terminal] = prod

# Display FIRST and FOLLOW Sets Table
print(f"{'Non-Terminal':<12}{'FIRST Set':<30}{'FOLLOW Set':<30}")
print('-' * 72)
for non_terminal in grammar:
    first_set = ', '.join(sorted(first[non_terminal]))
    follow_set = ', '.join(sorted(follow[non_terminal]))
    print(f"{non_terminal:<12}{first_set:<30}{follow_set:<30}")

print("\nLL(1) Parsing Table:")
# Display Parsing Table
terminals = set()
for non_terminal in grammar:
    for prod in grammar[non_terminal]:
        for symbol in prod.split():
            if symbol not in grammar and symbol != 'e':
                terminals.add(symbol)
terminals.add('$')

terminals = sorted(terminals)

# Print table header
print(f"{'Non-Terminal':<12}", end="")
for terminal in terminals:
    print(f"{terminal:<10}", end="")
print()
print('-' * (12 + 10 * len(terminals)))

# Print rows
for non_terminal in grammar:
    print(f"{non_terminal:<12}", end="")
    for terminal in terminals:
        entry = parsing_table[non_terminal].get(terminal, "")
        print(f"{entry:<10}", end="")
    print()


def compute_first(grammar):
    first = {non_terminal: set() for non_terminal in grammar}

    def first_of(symbol):
        if symbol in first:
            return first[symbol]
        elif symbol == 'e':
            return {'e'}
        else:
            return {symbol}

    changed = True
    while changed:
        changed = False
        for non_terminal, productions in grammar.items():
            for production in productions:
                symbols = production.split()
                for symbol in symbols:
                    before = first[non_terminal].copy()
                    first[non_terminal].update(first_of(symbol) - {'e'})
                    if 'e' not in first_of(symbol):
                        break
                    elif symbol == symbols[-1]:
                        first[non_terminal].add('e')
                    if before != first[non_terminal]:
                        changed = True
    return first

def compute_follow(grammar, first):
    follow = {non_terminal: set() for non_terminal in grammar}
    follow['S'].add('$')

    def first_of_string(symbols):
        result = set()
        for symbol in symbols:
            if symbol in grammar:
                result.update(first[symbol] - {'e'})
            else:
                result.add(symbol)
                break
            if 'e' not in first[symbol]:
                break
        else:
            result.add('e')
        return result

    changed = True
    while changed:
        changed = False
        for non_terminal, productions in grammar.items():
            for production in productions:
                symbols = production.split()
                for i, symbol in enumerate(symbols):
                    if symbol in grammar:
                        before = follow[symbol].copy()
                        if i + 1 < len(symbols):
                            follow[symbol].update(first_of_string(symbols[i + 1:]) - {'e'})
                        if i + 1 == len(symbols) or 'e' in first_of_string(symbols[i + 1:]):
                            follow[symbol].update(follow[non_terminal])
                        if before != follow[symbol]:
                            changed = True
    return follow

def construct_parse_table(grammar, first, follow):
    parse_table = defaultdict(dict)

    for non_terminal, productions in grammar.items():
        for production in productions:
            symbols = production.split()

            production_first = set()
            for symbol in symbols:
                if symbol in grammar:
                    production_first.update(first[symbol] - {'e'})
                    if 'e' not in first[symbol]:
                        break
                else:
                    production_first.add(symbol)
                    break
            else:
                production_first.add('e')

            for terminal in production_first - {'e'}:
                parse_table[non_terminal][terminal] = production

            if 'e' in production_first:
                for terminal in follow[non_terminal]:
                    parse_table[non_terminal][terminal] = production

    return {nt: dict(row) for nt, row in parse_table.items()}

def generate_parsing_stack_table(parse_table, start_symbol, input_string):
    stack = ["$", start_symbol]
    input_string += " $"
    input_tokens = input_string.split()

    table = []
    pointer = 0

    while stack:
        top = stack.pop()
        current_token = input_tokens[pointer]

        if top == current_token:
            table.append((input_tokens[pointer:], stack.copy(), "Match"))
            pointer += 1
        elif top in parse_table and current_token in parse_table[top]:
            production = parse_table[top][current_token]
            table.append((input_tokens[pointer:], stack.copy(), f"{top} -> {production}"))
            if production != "e":
                stack.extend(reversed(production.split()))
        else:
            table.append((input_tokens[pointer:], stack.copy(), "Error"))
            break

    return table

if __name__ == "__main__":
    # Compute First and Follow sets
    first_sets = compute_first(grammar)
    follow_sets = compute_follow(grammar, first_sets)

    # Construct the parse table
    parse_table = construct_parse_table(grammar, first_sets, follow_sets)

    # Get input string from the user
    input_string = input("Enter the input string: ")

    # Generate the parsing stack table
    parsing_table = generate_parsing_stack_table(parse_table, 'S', input_string)

    # Print the parsing table
    print("+-------------------------------------------------------+----------------------------------------------------------+---------------------------------+")
    print("|                 Input                                 |                       Stack                              |             Action              |")
    print("+-------------------------------------------------------+----------------------------------------------------------+---------------------------------+")
    for input_remaining, stack, action in parsing_table:
        print(f"| {str(input_remaining):<40} \t\t| {str(stack):<65} \t| {action:<20} |")
        print("+---------------------------------------------------+----------------------------------------------------------+---------------------------------+")
