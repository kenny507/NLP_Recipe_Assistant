"""
Create necessary directories for the project.
"""

from pathlib import Path
import yaml

def main():
    """Create all necessary directories."""
    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Create directories
    directories = [
        Path(config['data']['raw_dir']),
        Path(config['data']['processed_dir']),
        Path(config['data']['index_dir']),
        Path('logs'),
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"Created/verified directory: {directory}")
    
    print("\nAll directories created successfully!")

if __name__ == "__main__":
    main()

