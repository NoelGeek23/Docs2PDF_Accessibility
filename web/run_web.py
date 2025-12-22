#!/usr/bin/env python3
"""
Convenience script to run the Docs2PDF web interface.
"""

import os
import sys
from pathlib import Path

# Add project root to path (go up one level from web/)
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from web.app import app

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    print("=" * 60)
    print("Docs2PDF Web Interface")
    print("=" * 60)
    print(f"\nStarting server on http://localhost:{port}")
    print(f"Upload folder: {app.config['UPLOAD_FOLDER']}")
    print(f"Output folder: {app.config['OUTPUT_FOLDER']}")
    print("\nPress Ctrl+C to stop the server\n")
    
    try:
        app.run(host='0.0.0.0', port=port, debug=debug)
    except KeyboardInterrupt:
        print("\n\nServer stopped.")

