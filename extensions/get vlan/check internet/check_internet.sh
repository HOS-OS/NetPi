#!/bin/bash
# Check internet connectivity and optionally perform a speed test

# Function to center text
center_text() {
    local text="$1"
    local cols=$(tput cols)
    printf "%*s\n" $(((${#text} + cols) / 2)) "$text"
}

clear
center_text "Checking internet connectivity..."
if ping -c 1 -W 2 8.8.8.8 &> /dev/null; then
    center_text "Internet is accessible."
    echo
    read -p "Would you like to perform a speed test? (y/n): " choice
    case "$choice" in
        [Yy]* )
            echo
            speedtest --simple | grep -E 'Ping|Download|Upload'
            ;;
        [Nn]* )
            center_text "Speed test skipped."
            ;;
        * )
            center_text "Invalid option. Speed test skipped."
            ;;
    esac
else
    center_text "No internet access."
fi