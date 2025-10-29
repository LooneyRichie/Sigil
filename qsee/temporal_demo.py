#!/usr/bin/env python3

"""
🌌 Temporal Demo for Quantum State Entropy Environment (QSEE)
Demonstrates all temporal control features for .si file manipulation

This is a beginner-friendly demonstration that shows you all the cool
things you can do with time in your .si files!
"""

from qsee import QuantumEntropyEnv
import time

def demo_temporal_controls():
    """Comprehensive demonstration of temporal control features"""
    print("🌟 " + "="*60)
    print("WELCOME TO THE QSEE TEMPORAL DEMO!")
    print("="*62)
    print("This demo will show you all the amazing time control features.")
    print("Sit back and watch as we manipulate time itself! ⚡")
    
    # Initialize environment
    print("\n🚀 Setting up your temporal environment...")
    env = QuantumEntropyEnv("entropy_core.si")
    
    input("\nPress ENTER to start the temporal demonstration...")
    
    print("\n🎬 " + "="*50)
    print("DEMO 1: TIME ACCELERATION")
    print("="*52)
    print("Let's speed up time to 3x normal speed...")
    env.set_time_speed(3.0)  # 3x speed
    env.advance_time(2.0)
    print(f"✨ Result: We jumped from 0 to {env.state['current_time']} in seconds!")
    
    input("\nPress ENTER for the next demo...")
    
    print("\n💾 " + "="*50)
    print("DEMO 2: SAVING YOUR PROGRESS")
    print("="*52)
    print("Let's save this moment so we can return to it later...")
    env.save_state("demo_checkpoint")
    print("✅ State saved! We can come back here anytime.")
    
    input("\nPress ENTER for the next demo...")
    
    print("\n⏪ " + "="*50)
    print("DEMO 3: TIME REVERSAL")
    print("="*52)
    print("Now watch as time flows backward at 2x speed...")
    env.set_time_speed(-2.0)  # Reverse time at 2x speed
    env.advance_time(1.0)  # This will actually subtract time
    print(f"🔄 Amazing! Time went backward to: {env.state['current_time']}")
    
    input("\nPress ENTER for the next demo...")
    
    print("\n🚀 " + "="*50)
    print("DEMO 4: TEMPORAL JUMPING")
    print("="*52)
    print("Let's instantly jump to time 15.5...")
    env.temporal_jump(15.5)
    print(f"⚡ Whoosh! Instantly teleported to time: {env.state['current_time']}")
    
    input("\nPress ENTER for the next demo...")
    
    print("\n❄️  " + "="*50)
    print("DEMO 5: FREEZING TIME")
    print("="*52)
    print("Now we'll completely stop time for frame-by-frame control...")
    env.freeze_time()
    print("🧊 Time is frozen! Let's move forward 3 precise frames:")
    for i in range(3):
        env.step_frame()
        print(f"   📽️  Frame {i+1}: time = {env.state['current_time']:.2f}")
    
    input("\nPress ENTER for the next demo...")
    
    print("\n🔄 " + "="*50)
    print("DEMO 6: REWINDING TO THE BEGINNING")
    print("="*52)
    print("Let's go all the way back to where we started...")
    env.rewind_to_beginning()
    print(f"⏪ Rewound to the beginning: time = {env.state['current_time']}")
    
    input("\nPress ENTER for the next demo...")
    
    print("\n📼 " + "="*50)
    print("DEMO 7: LOADING SAVED STATES")
    print("="*52)
    print("Remember that checkpoint we saved earlier? Let's go back to it...")
    env.load_state("demo_checkpoint")
    print(f"💾 Loaded checkpoint! Back to time: {env.state['current_time']}")
    
    input("\nPress ENTER for the final demo...")
    
    print("\n🧪 " + "="*50)
    print("DEMO 8: AUTOMATED SIMULATION")
    print("="*52)
    print("Finally, let's run an automated simulation at 2x speed...")
    env.set_time_speed(2.0)  # Reset to 2x forward speed
    print("🔬 Running 5-second simulation with automatic evolution...")
    env.run_simulation(5.0, auto_evolve=True)
    
    print("\n📊 " + "="*50)
    print("DEMO RESULTS")
    print("="*52)
    print("Let's see what happened during our temporal adventures:")
    env.show_temporal_history(8)
    
    print("\n💾 Your saved experiments:")
    env.list_saved_states()
    
    print("\n🎉 " + "="*50)
    print("TEMPORAL DEMO COMPLETE!")
    print("="*52)
    print("You just witnessed:")
    print("✨ Time acceleration and deceleration")
    print("🔄 Time reversal")
    print("🚀 Instant temporal jumping")
    print("❄️  Time freezing and frame stepping")
    print("💾 State saving and loading")
    print("⏪ Temporal rewinding")
    print("🧪 Automated evolution simulation")
    
    print(f"\n📈 Final Results:")
    print(f"   Entropy Level: {env.state['entropy_level']:.3f}")
    print(f"   Temporal State: {env.state['temporal_flow']}")
    print(f"   Total Events: {len(env.temporal_history)}")
    
    return env

def interactive_session():
    """Start an interactive temporal control session with friendly guidance"""
    print("\n🎮 " + "="*50)
    print("INTERACTIVE TEMPORAL CONTROL SESSION")
    print("="*52)
    print("Now it's YOUR turn to control time!")
    print("You'll have full access to the temporal console.")
    print("\n💡 Beginner tips:")
    print("   • Type 'tutorial' for a guided tour")
    print("   • Type 'help' to see all commands")
    print("   • Type 'status' to see where you are")
    print("   • Have fun experimenting!")
    
    input("\nPress ENTER to start your temporal control session...")
    
    env = QuantumEntropyEnv("entropy_core.si")
    env.interactive_mode()

if __name__ == "__main__":
    import sys
    
    print("🌌 QSEE Temporal Demonstration System")
    print("="*40)
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_session()
    elif len(sys.argv) > 1 and sys.argv[1] == "--help":
        print("\n📖 DEMO OPTIONS:")
        print("  python3 temporal_demo.py                - Watch full demo")
        print("  python3 temporal_demo.py --interactive  - Try it yourself")
        print("  python3 temporal_demo.py --help         - Show this help")
        print("\n💡 New to QSEE? Start with the full demo first!")
    else:
        demo_env = demo_temporal_controls()
        print(f"\n🎯 Want to try it yourself?")
        print(f"   Run: python3 temporal_demo.py --interactive")
        print(f"   Or:  python3 qsee.py --tutorial")
