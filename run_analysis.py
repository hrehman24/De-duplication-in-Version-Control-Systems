
import os
import sys

os.environ['PYTHONIOENCODING'] = 'utf-8'

if __name__ == '__main__':
    # Import after setting environment
    from examples.example1_basic_analysis import main
    main()
