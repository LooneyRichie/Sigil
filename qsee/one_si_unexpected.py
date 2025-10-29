#!/usr/bin/env python3
"""
🎯 One.si Quick Experiments
Ready-to-run experiments for your 56-hour cyclic maturation file
"""

from qsee import QuantumEntropyEnv
import sys
import os

def check_one_si():
    """Check if one.si exists and provide guidance"""
    if not os.path.exists("one.si"):
        print("❌ one.si not found!")
        print("💡 To use this script:")
        print("   1. Copy your one.si file to this directory")
        print("   2. Or modify the script to point to your file location")
        print("   3. Or use 'entropy_core.si' for demo purposes")
        return False
    return True

def unexpected_experiment_1():
    """Temporal Compression: Experience 56 hours in 1 minute"""
    print("🚀 UNEXPECTED EXPERIMENT 1: TEMPORAL COMPRESSION")
    print("="*50)
    print("We'll compress your 56-hour cycle into 1 minute!")
    
    env = QuantumEntropyEnv("one.si")
    env.save_state("compression_start")
    
    # 56 hours in 60 seconds = ~3360x speed
    print("⚡ Setting time to 3360x acceleration...")
    env.set_time_speed(3360)
    
    print("🎬 Starting compression... watch entropy evolve rapidly!")
    start_entropy = env.state["entropy_level"]
    
    # Run for exactly 1 minute of real time
    import time
    start_time = time.time()
    while time.time() - start_time < 60:  # 1 minute
        env.advance_time(0.1)
        current_entropy = env.state["entropy_level"]
        elapsed = time.time() - start_time
        virtual_hours = elapsed * 3360 / 3600  # Convert to virtual hours
        
        if int(elapsed) % 10 == 0 and elapsed > 0:  # Every 10 seconds
            print(f"  📊 {elapsed:.0f}s: Virtual hour {virtual_hours:.1f}, entropy: {current_entropy:.3f}")
        
        time.sleep(0.1)  # Small delay
    
    final_entropy = env.state["entropy_level"]
    env.save_state("compression_complete")
    
    print(f"\n✅ Compression complete!")
    print(f"   Start entropy: {start_entropy:.3f}")
    print(f"   Final entropy: {final_entropy:.3f}")
    print(f"   Virtual time experienced: {env.state['current_time']:.1f} hours")

def unexpected_experiment_2():
    """Entropy Archaeology: Dig through time layers"""
    print("🏺 UNEXPECTED EXPERIMENT 2: ENTROPY ARCHAEOLOGY")
    print("="*50)
    print("We'll excavate different time layers of your cycle!")
    
    env = QuantumEntropyEnv("one.si")
    
    # "Dig" at different depths (time points)
    dig_sites = [0, 7, 14, 21, 28, 35, 42, 49, 56]
    artifacts = []
    
    for site in dig_sites:
        print(f"🔍 Excavating at hour {site}...")
        env.temporal_jump(site)
        env.compute_entropy()
        
        # "Artifact" is the entropy pattern at this point
        artifact = {
            'site': site,
            'entropy_signature': env.state['entropy_level'],
            'temporal_layer': f"Layer_{site}h"
        }
        artifacts.append(artifact)
        env.save_state(f"artifact_site_{site}")
        
        print(f"  🏺 Found artifact: entropy signature {artifact['entropy_signature']:.4f}")
    
    print(f"\n🗿 ARCHAEOLOGICAL FINDINGS:")
    for artifact in artifacts:
        print(f"   Site {artifact['site']:2d}h: Signature {artifact['entropy_signature']:.4f}")
    
    env.save_state("archaeology_complete")

def unexpected_experiment_3():
    """Temporal Echo Chamber: Create resonance patterns"""
    print("🔊 UNEXPECTED EXPERIMENT 3: TEMPORAL ECHO CHAMBER")
    print("="*50)
    print("Creating temporal echoes by bouncing between time points!")
    
    env = QuantumEntropyEnv("one.si")
    env.save_state("echo_start")
    
    # Create "echoes" by rapidly jumping between points
    echo_points = [14, 42, 28, 56, 7, 35, 21, 49]
    echo_data = []
    
    print("🎵 Creating temporal echoes...")
    for i, point in enumerate(echo_points):
        env.temporal_jump(point)
        env.compute_entropy()
        
        echo = {
            'echo_number': i + 1,
            'time_point': point,
            'entropy_resonance': env.state['entropy_level']
        }
        echo_data.append(echo)
        env.save_state(f"echo_{i+1}_at_{point}h")
        
        print(f"  🎵 Echo {i+1} at {point}h: resonance {echo['entropy_resonance']:.4f}")
        
        # Brief "reverb" - quick time movement
        env.set_time_speed(100)
        env.advance_time(0.5)
        env.set_time_speed(-100)
        env.advance_time(0.25)
    
    print(f"\n🎼 ECHO CHAMBER ANALYSIS:")
    resonances = [echo['entropy_resonance'] for echo in echo_data]
    avg_resonance = sum(resonances) / len(resonances)
    print(f"   Average resonance: {avg_resonance:.4f}")
    print(f"   Resonance range: {min(resonances):.4f} - {max(resonances):.4f}")
    
    env.save_state("echo_chamber_complete")

def unexpected_experiment_4():
    """Quantum Superposition: Multiple states simultaneously"""
    print("🌌 UNEXPECTED EXPERIMENT 4: QUANTUM SUPERPOSITION")
    print("="*50)
    print("Creating multiple simultaneous temporal states!")
    
    env = QuantumEntropyEnv("one.si")
    
    # Create multiple "quantum states" at different time points
    quantum_states = []
    superposition_points = [0, 14, 28, 42, 56]
    
    print("⚛️  Creating quantum superposition...")
    for i, point in enumerate(superposition_points):
        env.temporal_jump(point)
        env.compute_entropy()
        
        # Each state is a "quantum measurement"
        state = {
            'quantum_id': i + 1,
            'time_coordinate': point,
            'entropy_eigenvalue': env.state['entropy_level'],
            'wave_function': f"ψ{i+1}(t={point})"
        }
        quantum_states.append(state)
        env.save_state(f"quantum_state_{i+1}")
        
        print(f"  ⚛️  State |ψ{i+1}⟩ at t={point}: eigenvalue {state['entropy_eigenvalue']:.4f}")
    
    # "Collapse" the superposition by finding the dominant state
    dominant_state = max(quantum_states, key=lambda s: s['entropy_eigenvalue'])
    
    print(f"\n🎯 SUPERPOSITION COLLAPSE:")
    print(f"   Dominant state: {dominant_state['wave_function']}")
    print(f"   Collapsed to time: {dominant_state['time_coordinate']}h")
    print(f"   Final eigenvalue: {dominant_state['entropy_eigenvalue']:.4f}")
    
    env.temporal_jump(dominant_state['time_coordinate'])
    env.save_state("superposition_collapsed")

def unexpected_experiment_5():
    """Time Virus: Inject chaos into the timeline"""
    print("🦠 UNEXPECTED EXPERIMENT 5: TIME VIRUS")
    print("="*50)
    print("Injecting temporal chaos to see system response!")
    
    env = QuantumEntropyEnv("one.si")
    env.save_state("pre_infection")
    
    # "Virus" injection points
    infection_points = [10, 20, 30, 40, 50]
    virus_effects = []
    
    print("🦠 Releasing temporal virus...")
    
    for point in infection_points:
        print(f"💉 Infecting timeline at hour {point}...")
        
        # Jump to infection point
        env.temporal_jump(point)
        pre_infection_entropy = env.state['entropy_level']
        
        # "Virus" = rapid chaotic time movements
        chaos_sequence = [1000, -500, 2000, -1000, 100]
        for chaos_speed in chaos_sequence:
            env.set_time_speed(chaos_speed)
            env.advance_time(0.1)
        
        # Measure damage
        env.compute_entropy()
        post_infection_entropy = env.state['entropy_level']
        
        effect = {
            'infection_site': point,
            'pre_entropy': pre_infection_entropy,
            'post_entropy': post_infection_entropy,
            'damage_level': abs(post_infection_entropy - pre_infection_entropy)
        }
        virus_effects.append(effect)
        env.save_state(f"virus_site_{point}")
        
        print(f"  🦠 Damage at {point}h: {effect['damage_level']:.4f}")
    
    print(f"\n🧬 VIRUS ANALYSIS:")
    total_damage = sum(effect['damage_level'] for effect in virus_effects)
    print(f"   Total temporal damage: {total_damage:.4f}")
    print(f"   System resilience: {'HIGH' if total_damage < 0.1 else 'MEDIUM' if total_damage < 0.5 else 'LOW'}")
    
    env.save_state("virus_complete")

def run_all_unexpected_experiments():
    """Run all unexpected experiments in sequence"""
    print("🎪 RUNNING ALL UNEXPECTED EXPERIMENTS")
    print("="*60)
    
    experiments = [
        unexpected_experiment_1,
        unexpected_experiment_2, 
        unexpected_experiment_3,
        unexpected_experiment_4,
        unexpected_experiment_5
    ]
    
    for i, experiment in enumerate(experiments, 1):
        print(f"\n🎯 Starting experiment {i}/5...")
        try:
            experiment()
            print(f"✅ Experiment {i} complete!")
        except Exception as e:
            print(f"❌ Experiment {i} failed: {e}")
        
        if i < len(experiments):
            input("\nPress ENTER for next experiment...")
    
    print(f"\n🎉 ALL UNEXPECTED EXPERIMENTS COMPLETE!")
    print("Check your saved states to explore the results!")

def main():
    if not check_one_si():
        return
    
    print("🎪 UNEXPECTED THINGS TO DO WITH ONE.SI")
    print("="*50)
    print("Choose your experiment:")
    print("  1 - Temporal Compression (56 hours in 1 minute)")
    print("  2 - Entropy Archaeology (dig through time layers)")
    print("  3 - Temporal Echo Chamber (create resonance patterns)")
    print("  4 - Quantum Superposition (multiple simultaneous states)")
    print("  5 - Time Virus (inject temporal chaos)")
    print("  6 - Run ALL experiments")
    print("  0 - Exit")
    
    while True:
        try:
            choice = input("\n🎯 Choose experiment (0-6): ").strip()
            
            if choice == '0':
                print("👋 Experiment session ended!")
                break
            elif choice == '1':
                unexpected_experiment_1()
            elif choice == '2':
                unexpected_experiment_2()
            elif choice == '3':
                unexpected_experiment_3()
            elif choice == '4':
                unexpected_experiment_4()
            elif choice == '5':
                unexpected_experiment_5()
            elif choice == '6':
                run_all_unexpected_experiments()
            else:
                print("❓ Invalid choice. Please enter 0-6.")
                
        except KeyboardInterrupt:
            print("\n👋 Experiment interrupted!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
