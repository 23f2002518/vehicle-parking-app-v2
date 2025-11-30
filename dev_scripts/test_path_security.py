import os

# Simulate the logic in backend/routes/user_routes.py

def test_path_security(filename):
    print(f"Testing filename: {filename}")
    
    # Simulate CWD being the project root
    cwd = os.getcwd()
    print(f"CWD: {cwd}")
    
    exports_dir = os.path.abspath("exports")
    print(f"Exports Dir (abspath): {exports_dir}")
    
    # Simulate what the frontend might send (e.g., "exports/parking_history_....csv")
    # or just the filename if the frontend sends that.
    # Looking at the code: filename = request.args.get('filename')
    # If the task returns "exports\filename.csv", then:
    
    filepath = os.path.abspath(filename)
    print(f"Filepath (abspath): {filepath}")
    
    if not filepath.startswith(exports_dir):
        print("❌ Security Check FAILED: filepath does not start with exports_dir")
    else:
        print("✅ Security Check PASSED")

# Create a dummy exports directory and file
os.makedirs("exports", exist_ok=True)
dummy_file = os.path.join("exports", "test.csv")
with open(dummy_file, "w") as f:
    f.write("test")

print("\n--- Test Case 1: Relative path 'exports/test.csv' ---")
test_path_security(os.path.join("exports", "test.csv"))

print("\n--- Test Case 2: Absolute path ---")
test_path_security(os.path.abspath(os.path.join("exports", "test.csv")))

# Clean up
try:
    os.remove(dummy_file)
    os.rmdir("exports")
except:
    pass
