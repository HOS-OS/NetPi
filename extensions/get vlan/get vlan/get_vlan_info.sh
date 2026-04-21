#!/bin/bash
# Get VLAN information

# Function to center text
center_text() {
    local text="$1"
    local cols=$(tput cols)
    printf "%*s\n" $(((${#text} + cols) / 2)) "$text"
}

clear
center_text "Getting VLAN information..."

if ! command -v lldpcli &> /dev/null; then
    clear
    center_text "lldpcli not installed. Please install it to continue."
    exit 1
fi

vlan_info=$(sudo lldpcli show neighbor detail | grep -E 'VLAN|pvid')
clear
center_text "VLAN Information:"
echo
if [[ -z "$vlan_info" ]]; then
    center_text "No VLAN information found."
else
    echo "$vlan_info" | while IFS= read -r line; do
        center_text "$line"
    done
fi