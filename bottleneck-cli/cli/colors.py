RESET = "\033[0m"
GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
DIM = "\033[2m"


def success(message: str) -> str:
    return f"{GREEN}{message}{RESET}"


def error(message: str) -> str:
    return f"{RED}{message}{RESET}"


def warn(message: str) -> str:
    return f"{YELLOW}{message}{RESET}"


def dim(message: str) -> str:
    return f"{DIM}{message}{RESET}"
