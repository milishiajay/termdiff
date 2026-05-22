#!/usr/bin/env python3
"""
termdiff — pretty terminal diff viewer with side-by-side and unified modes.

Usage:
  termdiff <file_a> <file_b>                Unified diff view
  termdiff --side-by-side <file_a> <file_b> Side-by-side diff view
  termdiff --context 3 <file_a> <file_b>    Set context lines (default: 3)
  termdiff --merge <file_a> <file_b>        Interactive merge (Pro only)
  termdiff --patch <file_a> <file_b>        Generate patch file (Pro only)
  termdiff --pro                            Show pro upgrade wallet addresses
  termdiff --version                        Show version
  termdiff --help                           Show this help
"""

import argparse
import difflib
import os
import sys
from typing import List, Tuple

VERSION = "1.0.0"

PRO_WALLETS = {
    "ETH/Arbitrum": "0xCCB45f967133BfA2a15300dFB9f11b838c717Aa7",
    "SOL":          "5au1npXjnAJzAaUZPJjocmguvKfeQAqZDcj1L2uW8b1a",
}

PRO_PRICE = "$3-5 one-time"

RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
GREEN = "\033[92m"
DIM = "\033[2m"
BOLD = "\033[1m"
RESET = "\033[0m"

RED_BG = "\033[41m\033[37m"
GREEN_BG = "\033[42m\033[37m"
YELLOW_BG = "\033[43m\033[30m"


def show_pro():
    """Display pro upgrade information and wallet addresses."""
    print(f"{BOLD}{CYAN}╔══════════════════════════════════════════╗{RESET}")
    print(f"{BOLD}{CYAN}║       termdiff Pro Upgrade               ║{RESET}")
    print(f"{BOLD}{CYAN}╚══════════════════════════════════════════╝{RESET}")
    print()
    print(f"  {BOLD}Price:{RESET} {PRO_PRICE}")
    print()
    print(f"  {BOLD}Pro Features:{RESET}")
    print(f"  {GREEN}✦{RESET} Interactive merge — resolve conflicts with a 3-way merge view")
    print(f"  {GREEN}✦{RESET} Patch generation — create .patch files from diffs")
    print(f"  {GREEN}✦{RESET} Word-level diff — highlight changed words within lines")
    print(f"  {GREEN}✦{RESET} Syntax-aware diff — ignore whitespace, comments")
    print(f"  {GREEN}✦{RESET} Directory diff — recursively diff two directories")
    print(f"  {GREEN}✦{RESET} Git integration — diff staged/unstaged changes")
    print()
    print(f"  {BOLD}To upgrade, send {PRO_PRICE} to:{RESET}")
    print()
    for chain, addr in PRO_WALLETS.items():
        print(f"  {YELLOW}{chain:>14}{RESET}: {addr}")
    print()
    print(f"  {DIM}After payment, email tx hash to pro@termdiff.dev{RESET}")
    print(f"  {DIM}Include your ETH/SOL address for license key generation.{RESET}")
    print()


def read_file(filepath: str) -> List[str]:
    """Read file into list of lines, handling file not found."""
    if not os.path.exists(filepath):
        print(f"{RED}Error: File not found: {filepath}{RESET}")
        sys.exit(1)
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            return f.read().splitlines(keepends=False)
    except (OSError, PermissionError) as e:
        print(f"{RED}Error reading {filepath}: {e}{RESET}")
        sys.exit(1)


def format_line_number(num: int, max_num: int) -> str:
    """Format a line number with padding."""
    width = len(str(max_num))
    return f"{DIM}{num:>{width}}{RESET}"


def show_unified_diff(lines_a: List[str], lines_b: List[str],
                      file_a: str, file_b: str, context: int = 3):
    """Display a unified diff with syntax highlighting."""
    diff = list(difflib.unified_diff(
        lines_a, lines_b,
        fromfile=file_a, tofile=file_b,
        n=context
    ))

    if not diff:
        print(f"{GREEN}Files are identical.{RESET}")
        return

    print(f"\n{BOLD}{CYAN}═══ Unified Diff ═══{RESET}")
    print(f"  {BOLD}{RED}--- {file_a}{RESET}")
    print(f"  {BOLD}{GREEN}+++ {file_b}{RESET}")
    print()

    added = 0
    removed = 0
    for line in diff:
        if line.startswith("@@"):
            print(f"  {CYAN}{line}{RESET}")
        elif line.startswith("+"):
            print(f"  {GREEN}{line}{RESET}")
            added += 1
        elif line.startswith("-"):
            print(f"  {RED}{line}{RESET}")
            removed += 1
        elif line.startswith("---") or line.startswith("+++"):
            print(f"  {BOLD}{line}{RESET}")
        else:
            print(f"  {DIM}{line}{RESET}")

    print()
    print(f"  {GREEN}+{added} added{RESET}  {RED}-{removed} removed{RESET}")
    print()


def show_side_by_side(lines_a: List[str], lines_b: List[str],
                      file_a: str, file_b: str, context: int = 3):
    """Display a side-by-side diff."""
    try:
        term_width = os.get_terminal_size().columns
    except OSError:
        term_width = 120

    half_width = (term_width - 4) // 2  # 4 chars for gutter
    max_line = max(len(lines_a), len(lines_b))
    gutter = "│"

    print(f"\n{BOLD}{CYAN}═══ Side-by-Side Diff ═══{RESET}")
    print(f"  {BOLD}{RED}{file_a:<{half_width}}{RESET}  {gutter}  {BOLD}{GREEN}{file_b:<{half_width}}{RESET}")
    print(f"  {DIM}{'─' * half_width}{'─┼─'}{'─' * half_width}{RESET}")

    # Build diff opcodes
    matcher = difflib.SequenceMatcher(None, lines_a, lines_b)
    added = 0
    removed = 0
    diff_blocks = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            # Only show equal lines within context
            start = i1
            end = i2
            if context > 0:
                # Show all equal blocks, but limit size
                for idx_a in range(start, end):
                    diff_blocks.append(("equal", idx_a, idx_a, idx_a - i1 + j1, idx_a - i1 + j1))
        else:
            if tag in ("replace", "delete"):
                for idx_a in range(i1, i2):
                    diff_blocks.append(("delete", idx_a, idx_a, None, None))
                    removed += 1
            if tag in ("replace", "insert"):
                for idx_b in range(j1, j2):
                    diff_blocks.append(("insert", None, None, idx_b, idx_b))
                    added += 1

    # Display hunk-by-hunk using unified approach for clarity
    # For side-by-side, let's use a cleaner approach with opcodes
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            # Show context lines
            for k in range(i1, i2):
                line_a = lines_a[k][:half_width - 8] if k < len(lines_a) else ""
                line_b = lines_b[j1 + (k - i1)][:half_width - 8] if (j1 + (k - i1)) < len(lines_b) else ""
                print(f"  {DIM}{line_a:<{half_width - 1}}{RESET} {gutter} {DIM}{line_b:<{half_width - 1}}{RESET}")
        elif tag == "replace":
            for k in range(max(i2 - i1, j2 - j1)):
                line_a = lines_a[i1 + k][:half_width - 8] if (i1 + k) < i2 else ""
                line_b = lines_b[j1 + k][:half_width - 8] if (j1 + k) < j2 else ""
                print(f"  {RED_BG}{line_a:<{half_width - 1}}{RESET} {gutter} {GREEN_BG}{line_b:<{half_width - 1}}{RESET}")
        elif tag == "delete":
            for k in range(i1, i2):
                line_a = lines_a[k][:half_width - 8]
                print(f"  {RED_BG}{line_a:<{half_width - 1}}{RESET} {gutter} {DIM}{'':<{half_width - 1}}{RESET}")
        elif tag == "insert":
            for k in range(j1, j2):
                line_b = lines_b[k][:half_width - 8]
                print(f"  {DIM}{'':<{half_width - 1}}{RESET} {gutter} {GREEN_BG}{line_b:<{half_width - 1}}{RESET}")

    print()
    print(f"  {GREEN}+{added} added{RESET}  {RED}-{removed} removed{RESET}")
    print()


def pro_merge(file_a: str, file_b: str):
    """Pro feature: interactive merge. Not available in free version."""
    print(f"{RED}{BOLD}Pro feature not available in free version.{RESET}")
    print(f"{DIM}The '--merge' mode requires termdiff Pro.{RESET}")
    print()
    show_pro()
    sys.exit(1)


def pro_patch(file_a: str, file_b: str):
    """Pro feature: patch generation. Not available in free version."""
    print(f"{RED}{BOLD}Pro feature not available in free version.{RESET}")
    print(f"{DIM}The '--patch' mode requires termdiff Pro.{RESET}")
    print()
    show_pro()
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="termdiff — pretty terminal diff viewer with side-by-side and unified modes",
        add_help=False,
    )
    parser.add_argument("file_a", nargs="?", default=None,
                        help="First file to compare")
    parser.add_argument("file_b", nargs="?", default=None,
                        help="Second file to compare")
    parser.add_argument("--side-by-side", action="store_true",
                        help="Show side-by-side diff instead of unified")
    parser.add_argument("--context", type=int, default=3,
                        help="Number of context lines (default: 3)")
    parser.add_argument("--merge", action="store_true",
                        help="Interactive merge (Pro only)")
    parser.add_argument("--patch", action="store_true",
                        help="Generate patch file (Pro only)")
    parser.add_argument("--pro", action="store_true",
                        help="Show pro upgrade information")
    parser.add_argument("--version", action="store_true",
                        help="Show version")
    parser.add_argument("--help", action="store_true",
                        help="Show help")

    args = parser.parse_args()

    if args.help:
        print(__doc__)
        sys.exit(0)

    if args.version:
        print(f"termdiff v{VERSION}")
        sys.exit(0)

    if args.pro:
        show_pro()
        sys.exit(0)

    if args.merge:
        if not args.file_a or not args.file_b:
            print(f"{RED}Error: Two files required for merge{RESET}")
            sys.exit(1)
        pro_merge(args.file_a, args.file_b)
        return

    if args.patch:
        if not args.file_a or not args.file_b:
            print(f"{RED}Error: Two files required for patch{RESET}")
            sys.exit(1)
        pro_patch(args.file_a, args.file_b)
        return

    if not args.file_a or not args.file_b:
        print(__doc__)
        sys.exit(0)

    lines_a = read_file(args.file_a)
    lines_b = read_file(args.file_b)

    if args.side_by_side:
        show_side_by_side(lines_a, lines_b, args.file_a, args.file_b, args.context)
    else:
        show_unified_diff(lines_a, lines_b, args.file_a, args.file_b, args.context)


if __name__ == "__main__":
    main()
