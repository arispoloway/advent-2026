def apply(button: str, curval: str) -> str:
    if button in "0123456789":
        if curval == "0":
            return button
        return curval + button
    elif button[0] == "*":
        return str(int(curval) * int(button[1]))
    elif button[0] == "/":
        return str(int(curval) // int(button[1]))
    elif button[1] == "-":
        return curval.replace(button[0], button[3])
    elif button == "oct":
        return oct(int(curval))[2:]
    elif button == "bksp":
        if len(curval) == 1:
            return "0"
        return curval[:-1]
    else:
        raise RuntimeError("invalid button")


def search(buttons: list[str], depth: int, max_digits: int = 99999) -> set[str]:
    seen = {"0"}
    queue = {"0"}

    for _ in range(depth):
        new_queue = set()

        if len(queue) == 0:
            break

        for elem in queue:
            for button in buttons:
                result = apply(button, elem)
                if (
                    result not in queue
                    and result not in seen
                    and len(result) <= max_digits
                ):
                    new_queue.add(result)

        seen.update(new_queue)
        queue = new_queue
    return seen


def main(f: list[str]):
    buttons = f[0].replace("[", "").replace("]", "").split()
    yield sum(map(int, search(buttons, 3)))
    yield sum(map(int, search(buttons, 999999999, 4)))
