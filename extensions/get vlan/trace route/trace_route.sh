#!/bin/bash
# Perform trace route

# Function to center text
center_text() {
    local text="$1"
    local cols=$(tput cols)
    printf "%*s\n" $(((${#text} + cols) / 2)) "$text"
}

read -p "Enter the IP address or hostname to trace: " target
clear
center_text "Tracing route to $target..."
trace_route=$(traceroute $target)
clear
center_text "Trace Route Information:"
echo
echo "$trace_route"