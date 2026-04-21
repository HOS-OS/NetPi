"""
api_extensions.py
Enhanced API methods for HTML-Python communication
Add these methods to your existing API class by importing this module
"""

import subprocess
import os
import threading
import tempfile
import platform
import json
import logging
from datetime import datetime


class APIExtensions:
    """
    Mixin class containing enhanced API methods for HTML-Python communication.
    Import and inherit from this class in your main API class.
    """
    
    # SIMPLE SCRIPT EXECUTION API
    def execute_command(self, command, working_directory=None, extension_name=None):
        """
        Simple API to execute any command from HTML interfaces
        Returns: {"success": bool, "output": str, "error": str}
        """
        try:
            # Set working directory
            if working_directory:
                original_cwd = os.getcwd()
                if os.path.exists(working_directory):
                    os.chdir(working_directory)
                else:
                    return {
                        "success": False,
                        "output": "",
                        "error": f"Working directory not found: {working_directory}"
                    }
            
            # Set up environment
            env = os.environ.copy()
            if extension_name:
                env['EXTENSION_NAME'] = extension_name
                env['MAIN_DIR'] = os.path.dirname(__file__)
            
            # Execute command
            self.logger.info(f"Executing command: {command}")
            if extension_name:
                self.set_extension_data(extension_name, "status", "running")
                self.set_extension_data(extension_name, "last_command", command)
            
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                env=env,
                timeout=300  # 5 minute timeout
            )
            
            # Restore working directory
            if working_directory:
                os.chdir(original_cwd)
            
            success = result.returncode == 0
            output = result.stdout.strip() if result.stdout else ""
            error = result.stderr.strip() if result.stderr else ""
            
            if extension_name:
                self.set_extension_data(extension_name, "status", "completed" if success else "error")
                self.set_extension_data(extension_name, "last_output", output)
                self.set_extension_data(extension_name, "last_error", error)
            
            self.logger.info(f"Command result: success={success}, output_len={len(output)}, error_len={len(error)}")
            
            return {
                "success": success,
                "output": output,
                "error": error
            }
            
        except subprocess.TimeoutExpired:
            error_msg = "Command timed out after 5 minutes"
            self.logger.error(error_msg)
            if extension_name:
                self.set_extension_data(extension_name, "status", "timeout")
                self.set_extension_data(extension_name, "last_error", error_msg)
            return {"success": False, "output": "", "error": error_msg}
            
        except Exception as e:
            error_msg = f"Error executing command: {str(e)}"
            self.logger.error(error_msg)
            if extension_name:
                self.set_extension_data(extension_name, "status", "error")
                self.set_extension_data(extension_name, "last_error", error_msg)
            return {"success": False, "output": "", "error": error_msg}
    
    def execute_python_script(self, script_content, extension_name=None, working_directory=None):
        """
        Execute Python code directly from HTML
        Returns: {"success": bool, "output": str, "error": str}
        """
        try:
            # Create temporary Python file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(script_content)
                temp_script_path = f.name
            
            try:
                # Use the existing execute_command method
                work_dir = working_directory or (
                    self.modules[0]['extension_dir'] if self.modules and extension_name 
                    else os.path.dirname(__file__)
                )
                
                result = self.execute_command(
                    f"python3 {temp_script_path}",
                    working_directory=work_dir,
                    extension_name=extension_name
                )
                
                return result
                
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_script_path)
                except:
                    pass
                    
        except Exception as e:
            error_msg = f"Error executing Python script: {str(e)}"
            self.logger.error(error_msg)
            return {"success": False, "output": "", "error": error_msg}
    
    def execute_bash_script(self, script_content, extension_name=None, working_directory=None):
        """
        Execute Bash script directly from HTML
        Returns: {"success": bool, "output": str, "error": str}
        """
        try:
            # Create temporary bash file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.sh', delete=False, encoding='utf-8') as f:
                f.write(script_content)
                temp_script_path = f.name
            
            try:
                # Make executable
                os.chmod(temp_script_path, 0o755)
                
                # Use the existing execute_command method
                work_dir = working_directory or (
                    self.modules[0]['extension_dir'] if self.modules and extension_name 
                    else os.path.dirname(__file__)
                )
                
                result = self.execute_command(
                    f"bash {temp_script_path}",
                    working_directory=work_dir,
                    extension_name=extension_name
                )
                
                return result
                
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_script_path)
                except:
                    pass
                    
        except Exception as e:
            error_msg = f"Error executing Bash script: {str(e)}"
            self.logger.error(error_msg)
            return {"success": False, "output": "", "error": error_msg}
    
    # FILE SYSTEM OPERATIONS
    def read_file(self, file_path, encoding='utf-8'):
        """Read file content"""
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                content = f.read()
            self.logger.info(f"Read file: {file_path} ({len(content)} chars)")
            return {"success": True, "content": content, "error": ""}
        except Exception as e:
            error_msg = f"Error reading file {file_path}: {str(e)}"
            self.logger.error(error_msg)
            return {"success": False, "content": "", "error": error_msg}
    
    def write_file(self, file_path, content, encoding='utf-8'):
        """Write content to file"""
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w', encoding=encoding) as f:
                f.write(content)
            self.logger.info(f"Wrote file: {file_path} ({len(content)} chars)")
            return {"success": True, "error": ""}
        except Exception as e:
            error_msg = f"Error writing file {file_path}: {str(e)}"
            self.logger.error(error_msg)
            return {"success": False, "error": error_msg}
    
    def list_directory(self, directory_path):
        """List directory contents"""
        try:
            items = []
            for item in os.listdir(directory_path):
                item_path = os.path.join(directory_path, item)
                items.append({
                    "name": item,
                    "path": item_path,
                    "is_directory": os.path.isdir(item_path),
                    "is_file": os.path.isfile(item_path),
                    "size": os.path.getsize(item_path) if os.path.isfile(item_path) else 0
                })
            
            self.logger.info(f"Listed directory: {directory_path} ({len(items)} items)")
            return {"success": True, "items": items, "error": ""}
        except Exception as e:
            error_msg = f"Error listing directory {directory_path}: {str(e)}"
            self.logger.error(error_msg)
            return {"success": False, "items": [], "error": error_msg}
    
    def get_current_directory(self):
        """Get current working directory"""
        return {"success": True, "path": os.getcwd(), "error": ""}
    
    def file_exists(self, file_path):
        """Check if file exists"""
        exists = os.path.exists(file_path)
        return {"success": True, "exists": exists, "is_file": os.path.isfile(file_path) if exists else False}
    
    # SYSTEM INFORMATION
    def get_system_info(self):
        """Get basic system information"""
        try:
            # Try to import psutil for advanced info, fall back to basic if not available
            try:
                import psutil
                info = {
                    "platform": platform.system(),
                    "platform_version": platform.version(),
                    "architecture": platform.architecture()[0],
                    "processor": platform.processor(),
                    "python_version": platform.python_version(),
                    "memory_total": psutil.virtual_memory().total,
                    "memory_available": psutil.virtual_memory().available,
                    "disk_usage": psutil.disk_usage('/').percent if platform.system() != 'Windows' else psutil.disk_usage('C:').percent
                }
            except ImportError:
                # Basic fallback without psutil
                info = {
                    "platform": platform.system(),
                    "platform_version": platform.version(),
                    "architecture": platform.architecture()[0],
                    "processor": platform.processor() or "Unknown",
                    "python_version": platform.python_version(),
                    "memory_total": "Unknown (install psutil for details)",
                    "memory_available": "Unknown (install psutil for details)",
                    "disk_usage": "Unknown (install psutil for details)"
                }
            
            return {"success": True, "info": info, "error": ""}
        except Exception as e:
            error_msg = f"Error getting system info: {str(e)}"
            self.logger.error(error_msg)
            return {"success": False, "info": {}, "error": error_msg}
    
    # ASYNC EXECUTION WITH STREAMING
    def execute_command_async(self, command, extension_name, working_directory=None):
        """
        Execute command asynchronously and stream results to extension data
        This allows real-time updates in HTML interfaces
        """
        def run_async():
            try:
                # Set up environment
                env = os.environ.copy()
                env['EXTENSION_NAME'] = extension_name
                env['MAIN_DIR'] = os.path.dirname(__file__)
                
                # Set working directory
                original_cwd = os.getcwd()
                if working_directory and os.path.exists(working_directory):
                    os.chdir(working_directory)
                
                self.set_extension_data(extension_name, "status", "running")
                self.set_extension_data(extension_name, "output", "")
                self.set_extension_data(extension_name, "error", "")
                self.set_extension_data(extension_name, "progress", 0)
                
                # Start process
                process = subprocess.Popen(
                    command,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    env=env,
                    bufsize=1,
                    universal_newlines=True
                )
                
                output_lines = []
                error_lines = []
                
                # Read output in real-time
                while process.poll() is None:
                    # Read stdout
                    if process.stdout:
                        line = process.stdout.readline()
                        if line:
                            output_lines.append(line.rstrip())
                            # Update extension data with latest output
                            self.set_extension_data(extension_name, "output", '\n'.join(output_lines))
                    
                    # Read stderr
                    if process.stderr:
                        line = process.stderr.readline()
                        if line:
                            error_lines.append(line.rstrip())
                            self.set_extension_data(extension_name, "error", '\n'.join(error_lines))
                
                # Get remaining output
                remaining_stdout, remaining_stderr = process.communicate()
                if remaining_stdout:
                    output_lines.extend(remaining_stdout.strip().split('\n'))
                if remaining_stderr:
                    error_lines.extend(remaining_stderr.strip().split('\n'))
                
                # Final update
                success = process.returncode == 0
                final_output = '\n'.join([line for line in output_lines if line])
                final_error = '\n'.join([line for line in error_lines if line])
                
                self.set_extension_data(extension_name, "status", "completed" if success else "error")
                self.set_extension_data(extension_name, "output", final_output)
                self.set_extension_data(extension_name, "error", final_error)
                self.set_extension_data(extension_name, "progress", 100)
                self.set_extension_data(extension_name, "return_code", process.returncode)
                
                # Restore working directory
                os.chdir(original_cwd)
                
                self.logger.info(f"Async command completed: {command} (exit code: {process.returncode})")
                
            except Exception as e:
                self.set_extension_data(extension_name, "status", "error")
                self.set_extension_data(extension_name, "error", str(e))
                self.logger.error(f"Error in async command execution: {e}")
        
        # Start in separate thread
        threading.Thread(target=run_async, daemon=True).start()
        return {"success": True, "message": "Command started asynchronously"}
    
    # UTILITY METHODS
    def ping_test(self):
        """Test API connectivity"""
        return {"success": True, "message": "API is working!", "timestamp": datetime.now().isoformat()}