import subprocess
import os

ACAD_PATH = r"C:\Program Files\Autodesk\AutoCAD 2022\acad.exe"

def open_autocad():
    if os.path.exists(ACAD_PATH):
        subprocess.Popen([ACAD_PATH])
        return "AutoCAD launched successfully!"
    else:
        return "AutoCAD executable not found!"
    
if __name__ == "__main__":
    result = open_autocad()
    print(result)