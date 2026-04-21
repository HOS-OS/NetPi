#!/bin/bash
# Get network information

# Function to center text
center_text() {
    local text="$1"
    local cols=$(tput cols)
    printf "%*s\n" $(((${#text} + cols) / 2)) "$text"
}

clear
center_text "Getting network information..."
sleep 1

if ! command -v nmcli &> /dev/null; then
    clear
    center_text "nmcli not installed. Please install it to continue."
    exit 1
fi

network_info=$(nmcli device show eth0 | grep -E 'IP4.ADDRESS\[1\]:|IP4.GATEWAY:|IP4.ROUTE|IP4.DNS|IP4.DOMAIN|IP6.ADDRESS\[1\]:|IP6.GATEWAY:|IP6.ROUTE' | awk -F': +' '{print $1": "$2}')
clear
center_text "Network Information:"
echo
echo "$network_info" | while IFS= read -r line; do
    center_text "$line"
done