"""
Windows Console Setup Utility
Configures Windows console for UTF-8 support
"""

import sys
import os
import locale

def setup_windows_console():
    """
    Configure Windows console for better Unicode support
    """
    if sys.platform == "win32":
        try:
            # Try to set console to UTF-8
            os.system('chcp 65001 >nul 2>&1')
            
            # Set environment variables for better encoding
            os.environ['PYTHONIOENCODING'] = 'utf-8'
            
            # Try to reconfigure stdout/stderr for UTF-8
            if hasattr(sys.stdout, 'reconfigure'):
                sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            if hasattr(sys.stderr, 'reconfigure'):
                sys.stderr.reconfigure(encoding='utf-8', errors='replace')
                
            return True
            
        except Exception as e:
            print(f"Warning: Could not configure console for UTF-8: {e}")
            return False
    
    return True

def get_safe_encoding():
    """Get the safest encoding for the current platform"""
    if sys.platform == "win32":
        try:
            # Try UTF-8 first
            "🚀".encode('utf-8')
            return 'utf-8'
        except UnicodeEncodeError:
            # Fall back to ASCII with replacement
            return 'ascii'
    return 'utf-8'

if __name__ == "__main__":
    setup_windows_console()
    print("Console setup completed")