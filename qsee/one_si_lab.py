#!/usr/bin/env python3
"""
🧪 One.si Temporal Laboratory
Specialized QSEE environment for experimenting with one.si's 56-hour cycle
"""

from qsee import QuantumEntropyEnv
import time
import json

class OneSiLab:
    def __init__(self, one_si_path="one.si"):
        self.one_si_path = one_si_path
        self.env = None
        self.cycle_hours = 56
        self.experiments_run = 0
        
    def initialize_lab(self):
        """Set up the experimental environment"""
        print("🧪" + "="*50)
        print("ONE.SI TEMPORAL LABORATORY")
        print("="*52)
        print(f"📁 Target file: {self.one_si_path}")
        print(f"⏰ Cycle duration: {self.cycle_hours} hours")
        print("🛡️  Safe experimental environment enabled")
        
        try:
            self.env = QuantumEntropyEnv(self.one_si_path)
            self.env.save_state("original_one_si_state")
            print("✅ Laboratory initialized successfully!")
            return True
        except Exception as e:
            print(f"❌ Error loading {self.one_si_path}: {e}")
            print("💡 Make sure your one.si file is in the same directory")
            return False
    
    def rapid_cycle_analysis(self):
        """Complete the 56-hour cycle at high speed"""
        print("\n🚀 RAPID CYCLE ANALYSIS")
        print("-" * 30)
        print("Completing 56-hour cycle in seconds...")
        
        self.env.rewind_to_beginning()
        self.env.set_time_speed(2000)  # 2000x speed
        
        # Sample entropy at key points during rapid evolution
        sample_points = [0, 14, 28, 42, 56]
        entropy_data = []
        
        for point in sample_points:
            self.env.temporal_jump(point)
            self.env.compute_entropy()
            entropy_data.append({
                'hour': point,
                'entropy': self.env.state['entropy_level'],
                'temporal_flow': self.env.state['temporal_flow']
            })
            self.env.save_state(f"cycle_hour_{point}")
            print(f"  📊 Hour {point:2d}: entropy = {self.env.state['entropy_level']:.3f}")
        
        self.experiments_run += 1
        return entropy_data
    
    def reverse_archaeology(self):
        """Explore the cycle in reverse to find hidden patterns"""
        print("\n⏪ REVERSE ARCHAEOLOGY")
        print("-" * 30)
        print("Exploring evolution in reverse...")
        
        # Start from the end and work backward
        self.env.temporal_jump(self.cycle_hours)
        self.env.set_time_speed(-300)  # 300x reverse
        
        archaeological_finds = []
        
        # Sample every 7 hours going backward
        for hour in range(self.cycle_hours, -1, -7):
            self.env.temporal_jump(hour)
            self.env.compute_entropy()
            find = {
                'reverse_hour': self.cycle_hours - hour,
                'actual_hour': hour,
                'entropy': self.env.state['entropy_level']
            }
            archaeological_finds.append(find)
            self.env.save_state(f"archaeology_hour_{hour}")
            print(f"  🏺 Reverse hour {self.cycle_hours - hour:2d} (actual {hour:2d}): entropy = {find['entropy']:.3f}")
        
        self.experiments_run += 1
        return archaeological_finds
    
    def temporal_shock_test(self):
        """Apply temporal shocks at different cycle points"""
        print("\n⚡ TEMPORAL SHOCK TEST")
        print("-" * 30)
        print("Applying temporal shocks to test stability...")
        
        shock_results = []
        shock_points = [14, 28, 42]  # Quarter, half, three-quarter points
        
        for point in shock_points:
            print(f"  🎯 Applying shock at hour {point}...")
            
            # Jump to shock point
            self.env.temporal_jump(point)
            self.env.save_state(f"pre_shock_{point}")
            
            # Apply temporal shock (rapid forward-reverse-forward)
            self.env.set_time_speed(1000)   # Fast forward
            self.env.advance_time(2)
            self.env.set_time_speed(-1000)  # Fast reverse
            self.env.advance_time(1)
            self.env.set_time_speed(1000)   # Fast forward again
            self.env.advance_time(1)
            
            # Record results
            self.env.compute_entropy()
            result = {
                'shock_point': point,
                'post_shock_entropy': self.env.state['entropy_level'],
                'current_time': self.env.state['current_time']
            }
            shock_results.append(result)
            self.env.save_state(f"post_shock_{point}")
            
            print(f"    ⚡ Result: entropy = {result['post_shock_entropy']:.3f}")
        
        self.experiments_run += 1
        return shock_results
    
    def microscopic_analysis(self, target_hour=28):
        """Frame-by-frame analysis at a specific point"""
        print(f"\n🔬 MICROSCOPIC ANALYSIS at Hour {target_hour}")
        print("-" * 30)
        print("Frame-by-frame temporal microscopy...")
        
        self.env.temporal_jump(target_hour)
        self.env.freeze_time()
        
        microscopic_data = []
        
        # Examine 20 frames in detail
        for frame in range(20):
            self.env.step_frame()
            self.env.compute_entropy()
            
            frame_data = {
                'frame': frame,
                'precise_time': self.env.state['current_time'],
                'entropy': self.env.state['entropy_level']
            }
            microscopic_data.append(frame_data)
            
            if frame % 5 == 0:  # Save every 5th frame
                self.env.save_state(f"microscope_frame_{frame}")
            
            print(f"  🔍 Frame {frame:2d}: time = {frame_data['precise_time']:.3f}, entropy = {frame_data['entropy']:.4f}")
        
        self.experiments_run += 1
        return microscopic_data
    
    def parallel_evolution_test(self):
        """Create and compare parallel evolution paths"""
        print("\n🌿 PARALLEL EVOLUTION TEST")
        print("-" * 30)
        print("Creating alternate evolution timelines...")
        
        evolution_paths = []
        speeds = [0.5, 1, 5, 50, 500]  # Different evolution speeds
        
        for i, speed in enumerate(speeds):
            print(f"  🌱 Evolution path {i+1}: {speed}x speed")
            
            # Reset to beginning for each path
            self.env.load_state("original_one_si_state")
            self.env.set_time_speed(speed)
            
            # Evolve for a portion of the cycle
            evolution_time = min(10, self.cycle_hours)  # 10 hours or full cycle
            self.env.run_simulation(evolution_time)
            
            path_result = {
                'path_id': i + 1,
                'speed': speed,
                'final_time': self.env.state['current_time'],
                'final_entropy': self.env.state['entropy_level']
            }
            evolution_paths.append(path_result)
            self.env.save_state(f"evolution_path_{i+1}_speed_{speed}")
            
            print(f"    🌿 Final entropy: {path_result['final_entropy']:.3f}")
        
        self.experiments_run += 1
        return evolution_paths
    
    def run_full_experiment_suite(self):
        """Run all experiments in sequence"""
        if not self.initialize_lab():
            return False
        
        print("\n🧬 RUNNING FULL EXPERIMENTAL SUITE")
        print("="*50)
        
        results = {}
        
        # Run all experiments
        results['rapid_cycle'] = self.rapid_cycle_analysis()
        results['reverse_archaeology'] = self.reverse_archaeology()
        results['temporal_shocks'] = self.temporal_shock_test()
        results['microscopic'] = self.microscopic_analysis()
        results['parallel_evolution'] = self.parallel_evolution_test()
        
        # Save comprehensive results
        self.save_experiment_report(results)
        
        print(f"\n🎉 EXPERIMENTAL SUITE COMPLETE!")
        print(f"📊 {self.experiments_run} experiments conducted")
        print(f"💾 Results saved to one_si_experiment_report.json")
        
        return results
    
    def save_experiment_report(self, results):
        """Save detailed experimental report"""
        report = {
            'experiment_timestamp': time.time(),
            'target_file': self.one_si_path,
            'cycle_duration_hours': self.cycle_hours,
            'experiments_conducted': self.experiments_run,
            'results': results,
            'saved_states': list(self.env.saved_states.keys()) if self.env else []
        }
        
        with open('one_si_experiment_report.json', 'w') as f:
            json.dump(report, f, indent=2)
    
    def interactive_experiment_mode(self):
        """Start interactive experimentation"""
        if not self.initialize_lab():
            return
        
        print("\n🎮 INTERACTIVE EXPERIMENT MODE")
        print("="*40)
        print("Available experiments:")
        print("  1 - Rapid Cycle Analysis")
        print("  2 - Reverse Archaeology") 
        print("  3 - Temporal Shock Test")
        print("  4 - Microscopic Analysis")
        print("  5 - Parallel Evolution Test")
        print("  6 - Run Full Suite")
        print("  7 - Custom QSEE Console")
        print("  0 - Exit")
        
        while True:
            try:
                choice = input(f"\n🧪 Choose experiment (0-7): ").strip()
                
                if choice == '0':
                    print("👋 Experiment session ended. Data saved!")
                    break
                elif choice == '1':
                    self.rapid_cycle_analysis()
                elif choice == '2':
                    self.reverse_archaeology()
                elif choice == '3':
                    self.temporal_shock_test()
                elif choice == '4':
                    hour = input("🔬 Enter hour for microscopic analysis (default 28): ").strip()
                    target_hour = int(hour) if hour.isdigit() else 28
                    self.microscopic_analysis(target_hour)
                elif choice == '5':
                    self.parallel_evolution_test()
                elif choice == '6':
                    self.run_full_experiment_suite()
                elif choice == '7':
                    print("🎮 Switching to QSEE interactive console...")
                    print("💡 Your experiments are saved! Use 'states' to see them.")
                    self.env.interactive_mode()
                else:
                    print("❓ Invalid choice. Please enter 0-7.")
                    
            except KeyboardInterrupt:
                print("\n👋 Experiment session interrupted. Data saved!")
                break
            except Exception as e:
                print(f"❌ Error during experiment: {e}")

def main():
    print("🔬 Welcome to the One.si Temporal Laboratory!")
    
    # Check if one.si exists
    import os
    if not os.path.exists("one.si"):
        print("❌ one.si not found in current directory")
        print("💡 Please copy your one.si file here or specify the path")
        one_si_path = input("📁 Enter path to your one.si file (or press Enter to use 'entropy_core.si' for demo): ").strip()
        if not one_si_path:
            one_si_path = "entropy_core.si"
    else:
        one_si_path = "one.si"
    
    lab = OneSiLab(one_si_path)
    lab.interactive_experiment_mode()

if __name__ == "__main__":
    main()
