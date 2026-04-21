import subprocess
import os
import sys

class TerminalInterface:
    def __init__(self):
        self.env = os.environ.copy()
        self.env["SHELL"] = "/bin/bash"
        self.current_dir = os.getcwd()  # Initialize with the current working directory
        
    def execute_command(self, command):
        """
        Execute a Unix terminal command and return the output and any errors
        
        Args:
            command (str): The command to execute
            
        Returns:
            tuple: (success, output, error)
        """
        try:
            # Don't process empty commands
            if not command.strip():
                return True, "", ""
                
            # If the command is `cd`, change the directory in the current process
            if command.startswith("cd "):
                new_dir = command[3:].strip()
                if os.path.isdir(new_dir):
                    self.current_dir = os.path.abspath(new_dir)
                    os.chdir(self.current_dir)  # Change the directory in the current process
                    return True, "", ""  # No output or error for cd
                else:
                    return False, "", f"cd: {new_dir}: No such file or directory"
            
            # Run the command using subprocess
            process = subprocess.Popen(
                command,  # Pass the command directly as a string
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=self.env,
                text=True,
                shell=True  # Use the shell to interpret the command correctly
            )
            
            # Get output and error
            output, error = process.communicate()
            
            # Check if command was successful
            success = process.returncode == 0
            
            return success, output.strip(), error.strip()
            
        except Exception as e:
            return False, "", str(e)

    def run_interactive(self):
        """
        Run an interactive terminal interface that accepts commands until 'exit' is entered
        """
        print("Terminal Interface Started (Type 'exit' to quit)")
        
        while True:
            try:
                # Print prompt (without newline) and include the current directory
                sys.stdout.write(f"$ ")
                sys.stdout.flush()
                
                # Get command from user, input takes care of the line input
                command = input().strip()
                
                # Strip the leading # if it's included by mistake
                if command.startswith("$ " ):
                    command = command[1:].strip()  # Remove leading # from the command

                # Check for exit command
                if command.lower() == 'exit':
                    print("Terminating terminal interface...")
                    break
                
                if not command:  # Skip empty commands
                    continue
                
                # Execute the command
                success, output, error = self.execute_command(command)
                
                # Display results
                if success:
                    if output:
                        print(output)
                else:
                    print("Error:", file=sys.stderr)
                    print(error if error else "Command failed with no error message", file=sys.stderr)
                    
            except KeyboardInterrupt:
                print("\nUse 'exit' to quit")
            except Exception as e:
                print(f"Interface error: {str(e)}", file=sys.stderr)

if __name__ == "__main__":
    # Create and run terminal interface
    terminal = TerminalInterface()
    terminal.run_interactive()