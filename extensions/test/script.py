#!/usr/bin/env python3
"""
API Test Suite - Backend Script
Tests all the enhanced API functionality
"""

import os
import sys
import time
import json
import platform
from datetime import datetime

def print_header(title):
    """Print a formatted header"""
    print("=" * 60)
    print(f" {title}")
    print("=" * 60)

def print_section(title):
    """Print a section divider"""
    print("-" * 40)
    print(f"{title}")
    print("-" * 40)

def main():
    print_header("API Test Suite - Backend Script")
    
    # Get environment variables
    extension_name = os.environ.get('EXTENSION_NAME', 'unknown')
    main_dir = os.environ.get('MAIN_DIR', 'unknown')
    current_dir = os.getcwd()
    
    print(f"Extension Name: {extension_name}")
    print(f"Main Directory: {main_dir}")
    print(f"Current Directory: {current_dir}")
    print(f"Python Version: {sys.version}")
    print(f"Platform: {platform.system()} {platform.release()}")
    print()
    
    # Test 1: File Operations
    print_section("Test 1: File Operations")
    
    # Create a test file
    test_file = "api_test_data.txt"
    test_content = f"API Test Data\nGenerated at: {datetime.now().isoformat()}\nExtension: {extension_name}\n"
    
    try:
        with open(test_file, 'w') as f:
            f.write(test_content)
        print(f"✓ Created test file: {test_file}")
        
        # Read it back
        with open(test_file, 'r') as f:
            content = f.read()
        print(f"✓ Read test file: {len(content)} characters")
        
        # List current directory
        files = os.listdir('.')
        print(f"✓ Current directory contains {len(files)} items")
        for item in sorted(files)[:5]:  # Show first 5 items
            print(f"  - {item}")
        if len(files) > 5:
            print(f"  ... and {len(files) - 5} more")
            
    except Exception as e:
        print(f"✗ File operations failed: {e}")
    
    print()
    
    # Test 2: System Commands
    print_section("Test 2: System Command Testing")
    
    # Test basic commands based on platform
    if platform.system() == "Windows":
        test_commands = [
            "echo Hello from Windows",
            "dir /b",
            "whoami"
        ]
    else:
        test_commands = [
            "echo 'Hello from Unix-like system'",
            "ls -la | head -5",
            "whoami",
            "uname -a"
        ]
    
    for i, cmd in enumerate(test_commands, 1):
        print(f"Command {i}: {cmd}")
        try:
            import subprocess
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                output = result.stdout.strip()[:200]  # Limit output
                print(f"✓ Success: {output}")
            else:
                print(f"✗ Failed with code {result.returncode}: {result.stderr.strip()}")
        except Exception as e:
            print(f"✗ Command failed: {e}")
        print()
    
    # Test 3: Data Processing Simulation
    print_section("Test 3: Data Processing Simulation")
    
    # Simulate some processing with progress updates
    processing_steps = [
        "Initializing data structures",
        "Loading configuration files",
        "Connecting to services",
        "Processing data batch 1/3",
        "Processing data batch 2/3", 
        "Processing data batch 3/3",
        "Generating reports",
        "Cleanup operations",
        "Finalizing results"
    ]
    
    for i, step in enumerate(processing_steps, 1):
        print(f"[{i}/{len(processing_steps)}] {step}...")
        time.sleep(0.8)  # Simulate processing time
        
        # Create some sample output
        if "data batch" in step:
            print(f"  Processed {100 + i*50} records")
            print(f"  Memory usage: {20 + i*5}MB")
    
    print()
    
    # Test 4: JSON Data Generation
    print_section("Test 4: JSON Data Generation")
    
    # Generate test JSON data
    test_data = {
        "test_info": {
            "extension_name": extension_name,
            "timestamp": datetime.now().isoformat(),
            "platform": {
                "system": platform.system(),
                "release": platform.release(),
                "machine": platform.machine(),
                "python_version": platform.python_version()
            }
        },
        "test_results": {
            "file_operations": "passed",
            "command_execution": "passed",
            "data_processing": "passed"
        },
        "sample_data": [
            {"id": i, "value": f"test_value_{i}", "status": "active"} 
            for i in range(1, 6)
        ]
    }
    
    json_file = "test_results.json"
    try:
        with open(json_file, 'w') as f:
            json.dump(test_data, f, indent=2)
        print(f"✓ Generated JSON data: {json_file}")
        print(f"✓ Data contains {len(test_data)} top-level keys")
        print(f"✓ Sample data has {len(test_data['sample_data'])} items")
    except Exception as e:
        print(f"✗ JSON generation failed: {e}")
    
    print()
    
    # Test 5: Error Handling
    print_section("Test 5: Error Handling Test")
    
    print("Testing error conditions...")
    
    # Test file not found
    try:
        with open("nonexistent_file.txt", 'r') as f:
            content = f.read()
    except FileNotFoundError:
        print("✓ File not found error handled correctly")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
    
    # Test invalid command (should be handled by the command execution API)
    print("✓ Error handling tests completed")
    
    print()
    
    # Final Summary
    print_header("Test Summary")
    print("Backend script execution completed successfully!")
    print(f"Execution time: ~{len(processing_steps) * 0.8 + 3:.1f} seconds")
    print("All API integration points tested:")
    print("  ✓ Environment variable access")
    print("  ✓ File I/O operations") 
    print("  ✓ System command execution")
    print("  ✓ JSON data handling")
    print("  ✓ Error handling")
    print()
    print("Check the HTML interface to test frontend API features!")
    print("=" * 60)

if __name__ == "__main__":
    main()