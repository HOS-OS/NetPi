#!/bin/bash
# Start iperf3 server

# Function to center text
center_text() {
    local text="$1"
    local cols=$(tput cols)
    printf "%*s\n" $(((${#text} + cols) / 2)) "$text"
}

clear
center_text "Starting iperf3 server..."
iperf3 -s > /dev/null 2>&1 &
SERVER_PID=$!

clear
center_text "Instructions for speed testing:"
echo
echo "1. On the client switch, open a terminal."
echo "2. Run the following command to test the speed to the iperf3 server:"
echo "   iperf3 -c <SERVER_IP_ADDRESS> -p 5201"
echo "   Replace <SERVER_IP_ADDRESS> with the IP address of this server."
echo "3. Monitor the output for speed test results."
echo
echo "Type 'end' and press Enter to stop the iperf3 server."

while true; do
    read -p "Command: " input
    if [[ "$input" == "end" ]]; then
        break
    else
        echo "Invalid command. Type 'end' to stop the server."
    fi
done

kill "$SERVER_PID"
echo "iperf3 server stopped."