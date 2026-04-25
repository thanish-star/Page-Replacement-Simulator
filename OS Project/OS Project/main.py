import sys
import os

# ── STEP 1: Find where THIS file lives and add it to Python's search path ──
THIS_FILE = os.path.abspath(__file__)
THIS_DIR  = os.path.dirname(THIS_FILE)

# Force Python to look in THIS folder for core, gui, analytics
sys.path.insert(0, THIS_DIR)
os.chdir(THIS_DIR)

# ── STEP 2: Auto-create missing __init__.py files ─────────────────────────
for folder in ['core', 'gui', 'analytics']:
    folder_path = os.path.join(THIS_DIR, folder)
    if os.path.exists(folder_path):
        init_file = os.path.join(folder_path, '__init__.py')
        if not os.path.exists(init_file):
            open(init_file, 'w').close()
            print(f"[INFO] Created missing {folder}/__init__.py")
    else:
        print(f"\n[ERROR] Folder not found: {folder_path}")
        print("Make sure your folder structure is:")
        print("  OS Project/")
        print("  ├── main.py")
        print("  ├── core/   (with __init__.py, fifo.py, lru.py, lfu.py, optimal.py, simulator.py)")
        print("  ├── gui/    (with __init__.py, main_window.py)")
        print("  └── analytics/ (with __init__.py, charts.py, dashboard.py)")
        input("\nPress Enter to exit...")
        sys.exit(1)

# ── STEP 3: Print debug info ───────────────────────────────────────────────
print("\n" + "="*55)
print("  Page Replacement Algorithm Simulator")
print("="*55)
print(f"  Folder : {THIS_DIR}")
print(f"  Python : {sys.executable}")
for folder in ['core', 'gui', 'analytics']:
    files = os.listdir(os.path.join(THIS_DIR, folder))
    py_files = [f for f in files if f.endswith('.py')]
    print(f"  {folder}/ : {py_files}")
print("="*55 + "\n")

# ── STEP 4: Launch ────────────────────────────────────────────────────────
def launch_gui():
    try:
        from gui.main_window import launch
        print("[OK] All modules loaded. Opening GUI window...\n")
        launch()
    except ImportError as e:
        print(f"[ERROR] Import failed: {e}")
        import traceback; traceback.print_exc()
        input("\nPress Enter to exit...")
    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback; traceback.print_exc()
        input("\nPress Enter to exit...")

def run_cli():
    from core.simulator import run_all, print_summary
    pages    = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]
    n_frames = 3
    print(f"  Reference string : {pages}")
    print(f"  Frame count      : {n_frames}\n")
    results = run_all(pages, n_frames)
    print_summary(results)
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    if "--cli" in sys.argv:
        run_cli()
    else:
        launch_gui()