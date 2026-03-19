#!/usr/bin/env bash
#
# Pixel Agents — One-shot setup
#
# Installs the extension, generates the default layout, and sets up
# the user config directory. Run this once after cloning the repo.
#
# Usage:
#   ./setup.sh                    # Full setup (build + install + config)
#   ./setup.sh --install-only     # Just install the pre-built .vsix
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PIXEL_DIR="$HOME/.pixel-agent"
VSIX_FILE="$SCRIPT_DIR/pixel-agent-1.3.0.vsix"

echo ""
echo "  ╔═══════════════════════════════════════╗"
echo "  ║     Pixel Agents — Setup             ║"
echo "  ╚═══════════════════════════════════════╝"
echo ""

# ── Step 1: Build ──────────────────────────────────────────────
if [[ "${1:-}" != "--install-only" ]]; then
    echo "[1/5] Building extension..."
    cd "$SCRIPT_DIR"

    if [ ! -d "node_modules" ]; then
        echo "  Installing dependencies..."
        npm install --silent
        (cd webview-ui && npm install --silent)
    fi

    npm run build --silent
    echo "  Build complete."

    # ── Step 2: Package ──────────────────────────────────────────
    echo ""
    echo "[2/5] Packaging .vsix..."
    npx @vscode/vsce package --no-dependencies --out "$VSIX_FILE" 2>/dev/null || \
    npx vsce package --no-dependencies --out "$VSIX_FILE" 2>/dev/null
    echo "  Created $VSIX_FILE"
else
    echo "[1/5] Skipping build (--install-only)"
    echo "[2/5] Skipping package (--install-only)"
fi

# ── Step 3: Install ──────────────────────────────────────────
echo ""
echo "[3/5] Installing extension..."
if [ -f "$VSIX_FILE" ]; then
    code --install-extension "$VSIX_FILE" --force 2>/dev/null && \
        echo "  Extension installed." || \
        echo "  Warning: 'code' command not found. Install the .vsix manually in VS Code."
else
    echo "  Warning: No .vsix found at $VSIX_FILE"
    echo "  Run without --install-only to build first."
fi

# ── Step 4: Config directory ──────────────────────────────────
echo ""
echo "[4/5] Setting up config directory..."
mkdir -p "$PIXEL_DIR"

# Generate layout if seat-owners.json exists, otherwise use default
if [ -f "$SCRIPT_DIR/seat-owners.json" ]; then
    echo "  Found seat-owners.json — generating layout with seat assignments..."
    python "$SCRIPT_DIR/generate-layout.py" 2>/dev/null || \
    python3 "$SCRIPT_DIR/generate-layout.py" 2>/dev/null || \
    echo "  Warning: Python not found. Copy default-layout.json to $PIXEL_DIR/layout.json manually."
elif [ ! -f "$PIXEL_DIR/layout.json" ]; then
    echo "  No seat-owners.json found — using default layout."
    cp "$SCRIPT_DIR/webview-ui/public/assets/default-layout.json" "$PIXEL_DIR/layout.json"
else
    echo "  Existing layout.json found — keeping it."
fi

# ── Step 5: Summary ──────────────────────────────────────────
echo ""
echo "[5/5] Done!"
echo ""
echo "  Extension installed. Reload VS Code to activate."
echo ""
echo "  Optional next steps:"
echo "    1. Create .claude/pixel-agent.json in your workspace:"
echo '       { "mainAgentName": "Claude", "ownerName": "YourName" }'
echo ""
echo "    2. Add displayName to your .claude/agents/*.md files:"
echo "       ---"
echo "       displayName: MyAgent"
echo "       ---"
echo ""
echo "    3. Create seat-owners.json to assign agents to seats:"
echo "       See SEAT_OWNERS in generate-layout.py for available keys."
echo "       Then re-run: python generate-layout.py"
echo ""
echo "    4. Buy the Donarg tileset (\$2) for full furniture:"
echo "       https://donarg.itch.io/officetileset"
echo "       Then run: npm run import-tileset"
echo ""
