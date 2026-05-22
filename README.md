# termdiff

**Pretty terminal diff viewer with side-by-side and unified modes.** Single-file Python, zero dependencies. Color-coded output that's easier to read than plain `diff`.

## Install

```bash
curl -O https://raw.githubusercontent.com/milishiajay/termdiff/main/termdiff.py
chmod +x termdiff.py
sudo mv termdiff.py /usr/local/bin/termdiff
```

Or clone and run directly:

```bash
git clone https://github.com/milishiajay/termdiff.git
cd termdiff
python3 termdiff.py --help
```

## Quick Start

```bash
# Unified diff (default)
termdiff file_v1.py file_v2.py

# Side-by-side view
termdiff --side-by-side file_v1.py file_v2.py

# More context lines
termdiff --context 5 old_config.yaml new_config.yaml
```

## Pro Upgrade — $3-5 one-time

Unlock interactive merge (3-way merge view), patch generation (.patch files), word-level diff highlighting, syntax-aware diff (ignore whitespace/comments), recursive directory diff, and git integration (diff staged/unstaged).

Send $3-5 to one of these addresses, then email the transaction hash to `pro@termdiff.dev`:

- **ETH / Arbitrum:** `0xCCB45f967133BfA2a15300dFB9f11b838c717Aa7`
- **SOL:** `5au1npXjnAJzAaUZPJjocmguvKfeQAqZDcj1L2uW8b1a`

Include your wallet address for license key generation.

Run `termdiff --pro` anytime to see these addresses.

## Requirements

- Python 3.8+
- No pip dependencies (stdlib only)
