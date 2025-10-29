#!/usr/bin/env python3

"""
🌟 QSEE Quick Start - For Complete Beginners
Super simple introduction to controlling time in your .si files!
"""

import os
import sys

def show_welcome():
    print("🌟" + "="*60)
    print("WELCOME TO QSEE - TIME CONTROL FOR BEGINNERS!")
    print("="*62)
    print()
    print("🎯 What is QSEE?")
    print("   QSEE lets you control TIME in your digital files!")
    print("   You can speed up, slow down, reverse, or freeze time.")
    print()
    print("🎮 What can you do?")
    print("   ⚡ Speed up time (make things happen faster)")
    print("   🐌 Slow down time (see things in slow motion)")
    print("   ⏪ Reverse time (go backward)")
    print("   ❄️  Freeze time (stop everything)")
    print("   💾 Save moments (like bookmarks in time)")
    print("   🚀 Jump through time (teleport to any moment)")
    print()
    print("🚀 Ready to start? Choose your path:")
    print()

def show_options():
    print("1️⃣  GUIDED TUTORIAL (Recommended for beginners)")
    print("   → Teaches you step-by-step with examples")
    print()
    print("2️⃣  INTERACTIVE PLAYGROUND")
    print("   → Jump right in and experiment freely")
    print()
    print("3️⃣  QUICK DEMO")
    print("   → Watch QSEE in action automatically")
    print()
    print("4️⃣  READ THE BEGINNER'S GUIDE")
    print("   → Open the simple text guide")
    print()
    print("5️⃣  EXIT")
    print("   → Maybe another time!")
    print()

def get_choice():
    while True:
        try:
            choice = input("👉 Enter your choice (1-5): ").strip()
            if choice in ['1', '2', '3', '4', '5']:
                return int(choice)
            else:
                print("❌ Please enter a number between 1 and 5")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            return 5

def run_tutorial():
    print("\n🎓 Starting the guided tutorial...")
    print("This will teach you everything step by step!")
    input("Press ENTER to begin...")
    os.system("python3 qsee.py --tutorial")

def run_interactive():
    print("\n🎮 Starting the interactive playground...")
    print("Type 'help' once inside for all commands!")
    print("Type 'tutorial' inside if you want the guided tour!")
    input("Press ENTER to start...")
    os.system("python3 qsee.py --interactive")

def run_demo():
    print("\n🎪 Starting the quick demo...")
    print("This will show you QSEE in action automatically!")
    input("Press ENTER to start the show...")
    os.system("python3 temporal_demo.py")

def open_guide():
    print("\n📚 Opening the Beginner's Guide...")
    if os.path.exists("BEGINNERS_GUIDE.md"):
        if sys.platform.startswith('linux'):
            os.system("less BEGINNERS_GUIDE.md")
        else:
            print("📖 Here's the guide content:")
            with open("BEGINNERS_GUIDE.md", "r") as f:
                print(f.read())
    else:
        print("❌ Guide file not found. Try the tutorial instead!")
        print("Type: python3 quick_start.py and choose option 1")

def main():
    # Check if we're in the right directory
    if not os.path.exists("qsee.py"):
        print("❌ Error: Can't find qsee.py")
        print("💡 Make sure you're in the QSEE directory")
        print("   Try: cd /path/to/qsee/folder")
        return
    
    show_welcome()
    
    while True:
        show_options()
        choice = get_choice()
        
        if choice == 1:
            run_tutorial()
            break
        elif choice == 2:
            run_interactive()
            break
        elif choice == 3:
            run_demo()
            break
        elif choice == 4:
            open_guide()
            print("\nBack to main menu...")
        elif choice == 5:
            print("\n👋 Come back anytime to explore time control!")
            print("💡 Tip: Try 'python3 qsee.py --tutorial' when you're ready!")
            break

if __name__ == "__main__":
    main()
