#!/bin/sh
# Steam Deck (Desktop mode): right-click -> Run in Konsole, or: sh install_deck.sh
cd "$(dirname "$0")" && python3 install.py "$@"
