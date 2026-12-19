import subprocess

def display_file_info(filename):
    try:
        # Run the 'file' command to get information about the file
        result = subprocess.run(['file', filename], capture_output=True, text=True, check=True)
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")

# Example usage
display_file_info('example.txt')
