#!/bin/bash
# Get switch information

# Function to center text
center_text() {
    local text="$1"
    local cols=$(tput cols)
    printf "%*s\n" $(((${#text} + cols) / 2)) "$text"
}

clear
center_text "Getting switch information..."
sleep 1

if ! command -v lldpcli &> /dev/null; then
    clear
    center_text "lldpcli not installed. Please install it to continue."
    exit 1
fi

switch_info=$(sudo lldpcli show neighbor)
clear
center_text "Switch Information:"
echo
echo "$switch_info" | while IFS= read -r line; do
    center_text "$line"
done