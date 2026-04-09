import os
import glob

project_dir = r"C:\Users\HP\OneDrive\Desktop\intelligent talent acquestic\talent-acquisition-ai"
py_files = glob.glob(os.path.join(project_dir, "**", "*.py"), recursive=True)

for filepath in py_files:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        if '\"' in content:
            content = content.replace('\"', '"')
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Fixed quotes in {filepath}")
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
