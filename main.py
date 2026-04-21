import webview
import subprocess
import os
import threading
import json
import glob
import logging
from datetime import datetime
import tempfile
import platform

# Import the API extensions
from api import APIExtensions

class API(APIExtensions):
    def __init__(self, window=None):
        self.window = window
        self.extensions_dir = os.path.join(os.path.dirname(__file__), 'extensions')
        self.modules = []
        self.extension_data = {}  # Shared data store for extensions
        self.setup_logging()
        self.load_modules()

    def setup_logging(self):
        """Setup logging to file"""
        log_dir = os.path.join(os.path.dirname(__file__), 'logs')
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        log_file = os.path.join(log_dir, 'module_interface.log')
        
        # Create logger
        self.logger = logging.getLogger('ModuleInterface')
        self.logger.setLevel(logging.INFO)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Create file handler
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        self.logger.info("=" * 60)
        self.logger.info("Module Interface Started")
        self.logger.info("=" * 60)

    def load_modules(self):
        """Scan extensions directory and load module configurations"""
        self.modules = []
        
        self.logger.info(f"Looking for extensions in: {self.extensions_dir}")
        
        if not os.path.exists(self.extensions_dir):
            self.logger.error(f"Extensions directory not found: {self.extensions_dir}")
            self.logger.info(f"Current working directory: {os.getcwd()}")
            self.logger.info(f"Script directory: {os.path.dirname(__file__)}")
            
            # Try to create the extensions directory
            try:
                os.makedirs(self.extensions_dir)
                self.logger.info(f"Created extensions directory: {self.extensions_dir}")
            except Exception as e:
                self.logger.error(f"Failed to create extensions directory: {e}")
            return
            
        # List all items in extensions directory
        items = os.listdir(self.extensions_dir)
        self.logger.info(f"Found {len(items)} items in extensions directory: {items}")
            
        # Find all subdirectories in extensions folder
        extension_dirs = glob.glob(os.path.join(self.extensions_dir, '*'))
        valid_extensions = [d for d in extension_dirs if os.path.isdir(d)]
        
        self.logger.info(f"Found {len(valid_extensions)} potential extension directories")
        
        for extension_dir in valid_extensions:
            extension_name = os.path.basename(extension_dir)
            self.logger.info(f"Processing extension: {extension_name}")
            
            module_json_path = os.path.join(extension_dir, 'module.json')
            
            # Also check for 'modual.json' (common typo)
            if not os.path.exists(module_json_path):
                module_json_path = os.path.join(extension_dir, 'modual.json')
                if os.path.exists(module_json_path):
                    self.logger.warning(f"Found 'modual.json' in {extension_name} - consider renaming to 'module.json'")
                
            if os.path.exists(module_json_path):
                try:
                    with open(module_json_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        module_config = json.loads(content)
                        
                    # Handle the typo in JSON (modual -> module)
                    modules_list = module_config.get('modual', module_config.get('module', []))
                    
                    if not modules_list:
                        self.logger.warning(f"No modules found in {module_json_path}")
                        continue
                    
                    self.logger.info(f"Found {len(modules_list)} module(s) in {extension_name}")
                    
                    for i, module in enumerate(modules_list):
                        module_name = module.get('name', f'Unknown Module {i}')
                        self.logger.info(f"  Processing module: {module_name}")
                        
                        # Validate required fields
                        if 'loadFile' not in module:
                            self.logger.error(f"    Missing 'loadFile' field in module {module_name}")
                            continue
                        
                        # Resolve file paths relative to extension directory
                        icon_path = os.path.join(extension_dir, module.get('icon', '').lstrip('./'))
                        load_file_path = os.path.join(extension_dir, module.get('loadFile', ''))
                        interface_path = None
                        
                        # Check for HTML interface
                        if 'interface' in module:
                            interface_path = os.path.join(extension_dir, module.get('interface', '').lstrip('./'))
                            if not os.path.exists(interface_path):
                                self.logger.error(f"    Interface file not found: {interface_path}")
                                continue
                            self.logger.info(f"    Found HTML interface: {interface_path}")
                        
                        # Check if files exist
                        if not os.path.exists(load_file_path):
                            self.logger.error(f"    Script file not found: {load_file_path}")
                            continue
                        
                        if module.get('icon') and not os.path.exists(icon_path):
                            self.logger.warning(f"    Icon file not found: {icon_path}")
                        
                        # Convert to web-accessible paths
                        web_icon_path = os.path.relpath(icon_path, os.path.dirname(__file__)).replace('\\', '/')
                        web_interface_path = None
                        if interface_path:
                            web_interface_path = os.path.relpath(interface_path, os.path.dirname(__file__)).replace('\\', '/')
                        
                        module_info = {
                            'name': module_name,
                            'icon': web_icon_path,
                            'loadFile': load_file_path,
                            'interface': web_interface_path,
                            'hasInterface': interface_path is not None,
                            'extension_dir': extension_dir,
                            'extension_name': extension_name
                        }
                        
                        self.modules.append(module_info)
                        interface_type = "HTML Interface" if module_info['hasInterface'] else "Terminal Output"
                        self.logger.info(f"    ✓ Successfully loaded module: {module_name} ({interface_type})")
                        self.logger.info(f"      Icon: {web_icon_path}")
                        self.logger.info(f"      Script: {load_file_path}")
                        if module_info['hasInterface']:
                            self.logger.info(f"      Interface: {web_interface_path}")
                        
                except json.JSONDecodeError as e:
                    self.logger.error(f"Invalid JSON in {module_json_path}: {e}")
                except Exception as e:
                    self.logger.error(f"Error loading extension {extension_name}: {e}")
            else:
                self.logger.warning(f"No module.json found in {extension_name}")
        
        self.logger.info(f"Module loading complete. Total modules loaded: {len(self.modules)}")
        if self.modules:
            self.logger.info("Loaded modules:")
            for i, module in enumerate(self.modules):
                self.logger.info(f"  {i+1}. {module['name']} (from {module['extension_name']})")
        else:
            self.logger.warning("No modules were loaded. Check your extensions directory structure.")

    def get_modules(self):
        """Return list of available modules"""
        self.logger.info(f"Frontend requested module list - returning {len(self.modules)} modules")
        return self.modules

    # Extension Data Store Functions
    def get_extension_data(self, extension_name, data_key):
        """Get data from extension data store"""
        key = f"{extension_name}_{data_key}"
        value = self.extension_data.get(key, "")
        self.logger.info(f"Extension data GET: {key} = {value}")
        return value

    def set_extension_data(self, extension_name, data_key, value):
        """Set data in extension data store"""
        key = f"{extension_name}_{data_key}"
        self.extension_data[key] = value
        self.logger.info(f"Extension data SET: {key} = {value}")
        
        # Notify HTML interfaces of data change
        if self.window:
            self.window.evaluate_js(f"window.extensionDataUpdated && window.extensionDataUpdated('{extension_name}', '{data_key}', {json.dumps(value)})")
        
        return True

    def get_all_extension_data(self, extension_name):
        """Get all data for a specific extension"""
        prefix = f"{extension_name}_"
        result = {}
        for key, value in self.extension_data.items():
            if key.startswith(prefix):
                data_key = key[len(prefix):]
                result[data_key] = value
        self.logger.info(f"Extension data GET_ALL: {extension_name} = {result}")
        return result

    def clear_extension_data(self, extension_name):
        """Clear all data for a specific extension"""
        prefix = f"{extension_name}_"
        keys_to_remove = [key for key in self.extension_data.keys() if key.startswith(prefix)]
        for key in keys_to_remove:
            del self.extension_data[key]
        self.logger.info(f"Extension data CLEAR: {extension_name} - removed {len(keys_to_remove)} items")
        return True

    def run_script(self, module_index):
        """Run script for specified module"""
        if not (0 <= module_index < len(self.modules)):
            error_msg = f"Invalid module index {module_index} (available: 0-{len(self.modules)-1})"
            self.logger.error(error_msg)
            if self.window:
                self.window.evaluate_js(f"appendOutput('Error: {error_msg}')")
            return
            
        module = self.modules[module_index]
        script_path = module['loadFile']
        extension_name = module['extension_name']
        
        # Clear previous data for this extension
        self.clear_extension_data(extension_name)
        
        self.logger.info("=" * 60)
        self.logger.info(f"APP: {module['name']}")
        self.logger.info("=" * 60)
        self.logger.info(f"Extension: {extension_name}")
        self.logger.info(f"Script: {script_path}")
        self.logger.info(f"Working Directory: {module['extension_dir']}")
        
        if not os.path.exists(script_path):
            error_msg = f"Script not found: {script_path}"
            self.logger.error(error_msg)
            if self.window:
                self.window.evaluate_js(f"appendOutput('Error: {error_msg}')")
            return
                
        def run_and_stream():
            try:
                # Set initial status
                self.set_extension_data(extension_name, "status", "starting")
                self.set_extension_data(extension_name, "progress", 0)
                
                # Determine command based on file extension
                if script_path.endswith('.py'):
                    cmd = ['python3', script_path]
                    self.logger.info("Running as Python script")
                elif script_path.endswith('.sh'):
                    # Make script executable
                    os.chmod(script_path, 0o755)
                    cmd = ['bash', script_path]
                    self.logger.info("Running as Bash script")
                else:
                    # Try to run as executable
                    os.chmod(script_path, 0o755)
                    cmd = [script_path]
                    self.logger.info("Running as executable")
                
                self.logger.info(f"Command: {' '.join(cmd)}")
                
                # Change to extension directory before running
                original_cwd = os.getcwd()
                os.chdir(module['extension_dir'])
                self.logger.info(f"Changed working directory to: {module['extension_dir']}")
                
                # Set environment variable so scripts know the extension name
                env = os.environ.copy()
                env['EXTENSION_NAME'] = extension_name
                env['MAIN_DIR'] = os.path.dirname(__file__)
                
                # Start the process
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                    universal_newlines=True,
                    env=env
                )
                
                self.logger.info("Process started successfully")
                self.set_extension_data(extension_name, "status", "running")
                
                # Stream output line by line
                line_count = 0
                for line in iter(process.stdout.readline, ''):
                    if line:
                        line = line.rstrip('\n\r')
                        line_count += 1
                        self.logger.info(f"OUTPUT: {line}")
                        if self.window:
                            self.window.evaluate_js(f"appendOutput({repr(line)})")
                
                process.wait()
                
                # Restore original working directory
                os.chdir(original_cwd)
                
                self.logger.info(f"Process completed with return code: {process.returncode}")
                self.logger.info(f"Total output lines: {line_count}")
                
                if process.returncode != 0:
                    error_msg = f"Script exited with code: {process.returncode}"
                    self.logger.error(error_msg)
                    self.set_extension_data(extension_name, "status", "error")
                    self.set_extension_data(extension_name, "error", error_msg)
                    if self.window:
                        self.window.evaluate_js(f"appendOutput('{error_msg}')")
                else:
                    success_msg = "Script completed successfully"
                    self.logger.info(success_msg)
                    self.set_extension_data(extension_name, "status", "completed")
                    self.set_extension_data(extension_name, "progress", 100)
                    if self.window:
                        self.window.evaluate_js(f"appendOutput('{success_msg}')")
                
                self.logger.info("=" * 60)
                        
            except Exception as e:
                error_msg = f"Error running script: {str(e)}"
                self.logger.error(error_msg)
                self.set_extension_data(extension_name, "status", "error")
                self.set_extension_data(extension_name, "error", str(e))
                if self.window:
                    self.window.evaluate_js(f"appendOutput('{error_msg}')")
                
                # Restore original working directory on error
                try:
                    os.chdir(original_cwd)
                except:
                    pass

        threading.Thread(target=run_and_stream, daemon=True).start()

    def reload_modules(self):
        """Reload modules from extensions directory"""
        self.logger.info("Reloading modules...")
        self.load_modules()
        return self.modules

if __name__ == '__main__':
    api = API()
    
    # Create the window with the HTML file
    html_path = os.path.join(os.path.dirname(__file__), 'index.html')
    api.logger.info(f"Looking for HTML file at: {html_path}")
    
    if not os.path.exists(html_path):
        api.logger.error("HTML file not found! Please make sure index.html is in the same directory as this Python file.")
        input("Press Enter to exit...")
        exit(1)
    
    api.logger.info("HTML file found, creating webview window")
    
    window = webview.create_window(
        'Module Interface',
        html_path,
        js_api=api,
        width=320,
        height=480,
        resizable=False
    )
    api.window = window  # give API access to window
    
    api.logger.info("Starting webview...")
    webview.start(debug=False)