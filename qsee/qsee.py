import os
import time
import json
import copy
from datetime import datetime
from chrono_lexer import chrono_lexer  # Your symbolic entropy interpreter

# === Quantum State Entropy Environment ===

class QuantumEntropyEnv:
    def __init__(self, core_file="entropy_core.si"):
        self.core_file = core_file
        self.state = {
            "entropy_level": 0.0,
            "temporal_flow": "paused",
            "interlock_active": False,
            "sigil_env_state": {},
            "current_time": 0.0,
            "time_speed": 1.0,
            "time_direction": 1,  # 1 = forward, -1 = backward
            "frame_mode": False,
            "evolution_history": []
        }
        self.saved_states = {}  # For state snapshots
        self.temporal_history = []  # Complete temporal evolution log
        self.load_entropy_core()

    def load_entropy_core(self):
        """Load and parse the entropy core .si file"""
        self.directives = {}
        section = None
        with open(self.core_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line.startswith("::"):
                    section = line[2:]
                    self.directives[section] = []
                elif line and section:
                    self.directives[section].append(line)
        print(f"[QSEE] Core loaded: {list(self.directives.keys())}")
        self.create_temporal_snapshot("initial_load")

    def compute_entropy(self):
        """Compute entropy based on seed and current temporal state"""
        seed = ''.join(self.directives.get("seed", [""])).strip()
        base_entropy = sum(ord(c) for c in seed) % 100 / 100
        
        # Apply temporal modulation to entropy
        time_factor = 1 + (self.state["current_time"] * 0.01)
        speed_factor = 1 + (abs(self.state["time_speed"]) * 0.1)
        
        self.state["entropy_level"] = (base_entropy * time_factor * speed_factor) % 1.0
        print(f"[QSEE] Entropy computed: {self.state['entropy_level']:.3f} (time: {self.state['current_time']:.2f})")
        
        # Track entropy evolution
        self.state["evolution_history"].append({
            "time": self.state["current_time"],
            "entropy": self.state["entropy_level"],
            "speed": self.state["time_speed"]
        })

    def evolve_if_triggered(self):
        """Apply evolution mutations based on temporal and entropy conditions"""
        if self.state["entropy_level"] >= 0.66 and "evolve" in self.directives:
            print("[QSEE] Evolve condition met — applying temporal mutations...")
            
            # Create pre-evolution snapshot
            self.create_temporal_snapshot("pre_evolution")
            
            # Apply mutations based on temporal state
            if self.state["time_direction"] == -1:  # Backward time
                self.directives["flow"].append("- invert : temporal reversal mutation")
            elif self.state["time_speed"] > 5:  # High speed
                self.directives["flow"].append("- expand : high-velocity entropy burst")
            else:  # Normal evolution
                self.directives["flow"].append("- amplify : symbolic entropy pulse")
            
            # Log evolution with temporal context
            evolution_log = f"[{self.state['current_time']:.2f}] EVOLVE → mutation applied (speed: {self.state['time_speed']}x)"
            self.directives["echo"].append(evolution_log)
            
            # Create post-evolution snapshot
            self.create_temporal_snapshot("post_evolution")

    def run_interlock(self):
        """Execute interlock with temporal awareness"""
        if "interlock" not in self.directives:
            return
        target_path = ""
        for line in self.directives["interlock"]:
            if line.startswith("target="):
                target_path = line.split("=")[-1]
        if os.path.exists(target_path):
            print(f"[QSEE] Interlocking with {target_path} (temporal state: {self.state['temporal_flow']})...")
            
            # Apply chrono_lexer with current temporal direction
            direction = "forward+∞" if self.state["time_direction"] == 1 else "rewind"
            chrono_lexer(target_path, flow="expand", direction=direction)
            
            self.state["interlock_active"] = True
            self.create_temporal_snapshot("interlock_activated")

    def dump_state(self):
        """Save complete environment state including temporal data"""
        complete_state = {
            "qsee_state": self.state,
            "directives": self.directives,
            "saved_states": list(self.saved_states.keys()),
            "temporal_history_length": len(self.temporal_history),
            "last_snapshot": self.temporal_history[-1]["label"] if self.temporal_history else None
        }
        
        with open("qsee_state.json", "w") as f:
            json.dump(complete_state, f, indent=2)
        
        # Also save temporal history separately
        with open("temporal_history.json", "w") as f:
            json.dump(self.temporal_history, f, indent=2)
        
        print("[QSEE] Complete environment state saved.")

    def run_simulation(self, duration=10.0, auto_evolve=True):
        """Run temporal simulation for specified duration"""
        print(f"[QSEE] Starting temporal simulation for {duration} time units...")
        start_time = self.state["current_time"]
        
        while (self.state["current_time"] - start_time) < duration:
            if self.state["temporal_flow"] == "frozen":
                print("[QSEE] Simulation paused - time frozen")
                break
                
            self.advance_time(0.1)
            
            if auto_evolve:
                self.evolve_if_triggered()
            
            # Periodically save simulation state
            if int(self.state["current_time"]) % 5 == 0:
                self.save_state(f"sim_checkpoint_{int(self.state['current_time'])}")
            
            time.sleep(0.01)  # Small delay for real-time feel
        
        print(f"[QSEE] Simulation completed. Final time: {self.state['current_time']:.2f}")

    def run(self):
        print("\n" + "🌌 " + "="*50)
        print("QUANTUM STATE ENTROPY ENVIRONMENT")
        print("="*52)
        print("✨ Welcome to QSEE - Your Temporal .si File Controller!")
        print(f"🕒 Temporal Control System: ONLINE")
        print(f"⚡ Starting at time: {self.state['current_time']}")
        print("🧬 Analyzing entropy patterns...")
        
        self.compute_entropy()
        self.evolve_if_triggered()
        self.run_interlock()
        self.dump_state()
        
        print("\n" + "🎮 " + "="*40)
        print("GETTING STARTED")
        print("="*42)
        print("🆘 NEW USER? Type: python3 qsee.py --interactive")
        print("   Then use 'tutorial' for a guided tour!")
        print("\n📚 QUICK COMMANDS (in interactive mode):")
        print("   help     - Show all commands")
        print("   status   - See current state")
        print("   speed 3  - 3x time acceleration")
        print("   freeze   - Stop time completely")
        print("   save checkpoint - Save current state")
        print("   rewind   - Go back to beginning")
        print("\n💡 TIP: Start with 'python3 qsee.py --interactive'")

    def show_help(self):
        """Display comprehensive help information"""
        print("\n" + "="*60)
        print("🕒 QSEE TEMPORAL CONTROL HELP")
        print("="*60)
        print("\n📋 BASIC COMMANDS:")
        print("  help         - Show this help menu")
        print("  status       - Show current temporal state")
        print("  tutorial     - Start guided tutorial")
        print("  quit         - Exit QSEE")
        
        print("\n⏱️  TIME CONTROL:")
        print("  speed <number>   - Set time speed (examples below)")
        print("    speed 1        → Normal speed (1x)")
        print("    speed 5        → Fast forward (5x speed)")
        print("    speed 0.5      → Slow motion (half speed)")
        print("    speed -2       → Reverse time (2x backward)")
        print("    speed 0        → Freeze time completely")
        print("  freeze           - Stop time (same as speed 0)")
        print("  step             - Move forward 1 frame when frozen")
        print("  jump <time>      - Jump to specific time")
        print("    jump 0         → Go to beginning")
        print("    jump 10.5      → Jump to time 10.5")
        
        print("\n💾 SAVE & LOAD:")
        print("  save <name>      - Save current state with a name")
        print("    save checkpoint → Save as 'checkpoint'")
        print("  load <name>      - Load a previously saved state")
        print("    load checkpoint → Load 'checkpoint' state")
        print("  states           - List all saved states")
        
        print("\n⏪ TIME TRAVEL:")
        print("  rewind           - Go back to the very beginning")
        print("  rewind <steps>   - Go back specific number of steps")
        print("    rewind 5       → Go back 5 temporal events")
        print("  history          - Show recent temporal events")
        
        print("\n🧪 SIMULATION:")
        print("  sim <duration>   - Run automatic simulation")
        print("    sim 10         → Run for 10 time units")
        print("  evolve           - Trigger evolution manually")
        
        print("\n💡 EXAMPLES:")
        print("  speed 3          → Speed up time 3x")
        print("  save experiment  → Save current state")
        print("  sim 5            → Run simulation for 5 units")
        print("  freeze           → Stop time")
        print("  step             → Move 1 frame")
        print("  rewind           → Back to start")
        print("  load experiment  → Restore saved state")

    def show_status(self):
        """Display current temporal state in user-friendly format"""
        print("\n" + "="*50)
        print("🌌 CURRENT TEMPORAL STATE")
        print("="*50)
        print(f"⏰ Current Time: {self.state['current_time']:.2f}")
        print(f"🏃 Time Speed: {self.state['time_speed']}x")
        print(f"🔄 Direction: {'⬅️ Backward' if self.state['time_direction'] == -1 else '➡️ Forward'}")
        print(f"⚡ Flow State: {self.state['temporal_flow']}")
        print(f"🧬 Entropy Level: {self.state['entropy_level']:.3f}")
        print(f"📸 Frame Mode: {'🟢 ON' if self.state['frame_mode'] else '🔴 OFF'}")
        print(f"🔗 Interlock: {'🟢 ACTIVE' if self.state['interlock_active'] else '🔴 INACTIVE'}")
        print(f"📚 Temporal Events: {len(self.temporal_history)}")
        print(f"💾 Saved States: {len(self.saved_states)}")
        
        if self.state['entropy_level'] >= 0.66:
            print("⚠️  HIGH ENTROPY - Evolution conditions met!")
        
        print("\nType 'help' for commands or 'tutorial' for guided tour")

    def run_tutorial(self):
        """Interactive tutorial for new users"""
        print("\n" + "🎓 " + "="*50)
        print("WELCOME TO QSEE TEMPORAL CONTROL TUTORIAL!")
        print("="*52)
        print("\nThis tutorial will teach you how to control time in your .si files.")
        print("Just follow along and try the commands as we go!")
        
        input("\nPress ENTER to start the tutorial...")
        
        # Tutorial Step 1: Status
        print("\n📋 STEP 1: Check Your Current Status")
        print("-" * 40)
        print("Let's see where we are in time right now.")
        print("Type: status")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "status":
                self.show_status()
                break
            else:
                print("💡 Try typing: status")
        
        input("\nGreat! Now press ENTER to continue...")
        
        # Tutorial Step 2: Speed Control
        print("\n⚡ STEP 2: Control Time Speed")
        print("-" * 30)
        print("Let's speed up time to 3x normal speed.")
        print("Type: speed 3")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "speed 3":
                self.set_time_speed(3.0)
                print("✅ Perfect! Time is now moving 3x faster!")
                break
            else:
                print("💡 Try typing: speed 3")
        
        input("\nPress ENTER to continue...")
        
        # Tutorial Step 3: Save State
        print("\n💾 STEP 3: Save Your Progress")
        print("-" * 30)
        print("Let's save this moment so we can come back to it later.")
        print("Type: save my_first_save")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "save my_first_save":
                self.save_state("my_first_save")
                print("✅ Excellent! Your state is now saved!")
                break
            else:
                print("💡 Try typing: save my_first_save")
        
        input("\nPress ENTER to continue...")
        
        # Tutorial Step 4: Time Jump
        print("\n🚀 STEP 4: Jump Through Time")
        print("-" * 30)
        print("Now let's jump forward to time 15.0")
        print("Type: jump 15")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "jump 15":
                self.temporal_jump(15.0)
                print("✅ Amazing! You just traveled through time!")
                break
            else:
                print("💡 Try typing: jump 15")
        
        input("\nPress ENTER to continue...")
        
        # Tutorial Step 5: Freeze and Step
        print("\n❄️  STEP 5: Freeze Time")
        print("-" * 20)
        print("Let's completely stop time for precise control.")
        print("Type: freeze")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "freeze":
                self.freeze_time()
                print("✅ Time is now frozen! Perfect for precise analysis.")
                break
            else:
                print("💡 Try typing: freeze")
        
        print("\nNow let's move forward exactly one frame.")
        print("Type: step")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "step":
                self.step_frame()
                print("✅ You just moved forward one precise frame!")
                break
            else:
                print("💡 Try typing: step")
        
        input("\nPress ENTER to continue...")
        
        # Tutorial Step 6: Rewind
        print("\n⏪ STEP 6: Time Travel Backwards")
        print("-" * 30)
        print("Let's go back to our saved state.")
        print("Type: load my_first_save")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "load my_first_save":
                self.load_state("my_first_save")
                print("✅ Welcome back! You're now at your saved moment!")
                break
            else:
                print("💡 Try typing: load my_first_save")
        
        input("\nPress ENTER to continue...")
        
        # Tutorial Complete
        print("\n🎉 CONGRATULATIONS!")
        print("=" * 50)
        print("You've completed the QSEE tutorial!")
        print("You now know how to:")
        print("  ✅ Check your status")
        print("  ✅ Control time speed")  
        print("  ✅ Save and load states")
        print("  ✅ Jump through time")
        print("  ✅ Freeze time and step frames")
        print("  ✅ Travel back in time")
        
        print("\n🎮 You're now ready to explore on your own!")
        print("Try typing 'help' to see all commands, or just experiment!")
        print("Remember: You can always 'rewind' if something goes wrong!")
        
        input("\nPress ENTER to start experimenting...")
        
        input("\nPress ENTER to continue...")
        
        # Tutorial Step 4: Time Jump
        print("\n🚀 STEP 4: Jump Through Time")
        print("-" * 30)
        print("Now let's jump forward to time 15.0")
        print("Type: jump 15")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "jump 15":
                self.temporal_jump(15.0)
                print("✅ Amazing! You just traveled through time!")
                break
            else:
                print("💡 Try typing: jump 15")
        
        input("\nPress ENTER to continue...")
        
        # Tutorial Step 5: Freeze and Step
        print("\n❄️  STEP 5: Freeze Time")
        print("-" * 20)
        print("Let's completely stop time for precise control.")
        print("Type: freeze")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "freeze":
                self.freeze_time()
                print("✅ Time is frozen! Now you have frame-by-frame control!")
                break
            else:
                print("💡 Try typing: freeze")
        
        print("\nNow let's move forward exactly one frame.")
        print("Type: step")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "step":
                self.step_frame()
                print("✅ Perfect! You moved forward exactly one frame!")
                break
            else:
                print("💡 Try typing: step")
        
        input("\nPress ENTER to continue...")
        
        # Tutorial Step 6: Rewind
        print("\n⏪ STEP 6: Time Travel Backwards")
        print("-" * 30)
        print("Let's go back to your saved state.")
        print("Type: load my_first_save")
        
        while True:
            cmd = input("Tutorial> ").strip()
            if cmd == "load my_first_save":
                self.load_state("my_first_save")
                print("✅ Welcome back! You've traveled back in time!")
                break
            else:
                print("💡 Try typing: load my_first_save")
        
        input("\nPress ENTER to finish the tutorial...")
        
        print("\n🎉 TUTORIAL COMPLETE!")
        print("="*40)
        print("Congratulations! You now know how to:")
        print("✅ Check your status")
        print("✅ Control time speed")
        print("✅ Save and load states")
        print("✅ Jump through time")
        print("✅ Freeze time and step frames")
        print("✅ Travel backwards in time")
        print("\nType 'help' anytime to see all available commands!")
        print("Have fun exploring your temporal .si files! 🚀")

    def interactive_mode(self):
        """Interactive temporal control console with enhanced user experience"""
        print("\n" + "🌌 " + "="*50)
        print("QSEE TEMPORAL CONTROL CONSOLE")
        print("="*52)
        print("Welcome to your quantum temporal environment!")
        print("Type 'help' for commands, 'tutorial' for guided tour, or 'status' to see where you are.")
        print("Type 'quit' when you're done exploring time! 🕒")
        
        # Show initial status
        self.show_status()
        
        while True:
            try:
                # Friendly prompt with current time and entropy
                entropy_emoji = "🔥" if self.state["entropy_level"] >= 0.66 else "⚡"
                time_emoji = "❄️" if self.state["temporal_flow"] == "frozen" else "🏃"
                prompt = f"QSEE {time_emoji}[{self.state['current_time']:.1f}] {entropy_emoji}> "
                
                user_input = input(prompt).strip()
                if not user_input:
                    print("💡 Tip: Type 'help' to see available commands!")
                    continue
                
                cmd = user_input.split()
                command = cmd[0].lower()
                
                if command in ["quit", "exit", "q"]:
                    print("👋 Thanks for using QSEE! Your temporal adventures are saved.")
                    break
                elif command in ["help", "h", "?"]:
                    self.show_help()
                elif command == "status":
                    self.show_status()
                elif command == "tutorial":
                    self.run_tutorial()
                elif command == "freeze":
                    self.freeze_time()
                elif command in ["step", "frame"]:
                    self.step_frame()
                elif command == "speed":
                    if len(cmd) > 1:
                        try:
                            speed = float(cmd[1])
                            self.set_time_speed(speed)
                            if speed == 0:
                                print("💡 Tip: Use 'step' to move frame by frame!")
                            elif speed < 0:
                                print("💡 Tip: Negative time! Use 'rewind' to go back further!")
                            elif speed > 10:
                                print("⚠️  Very fast! Use 'freeze' to stop if needed!")
                        except ValueError:
                            print("❌ Please use a number for speed (e.g., 'speed 2.5')")
                    else:
                        print("💡 Usage: speed <number>")
                        print("   Examples: speed 3 (3x faster), speed -2 (2x backward), speed 0 (freeze)")
                elif command in ["jump", "goto"]:
                    if len(cmd) > 1:
                        try:
                            target = float(cmd[1])
                            self.temporal_jump(target)
                            print("💡 Tip: Check your new location with 'status'!")
                        except ValueError:
                            print("❌ Please use a number for time (e.g., 'jump 10.5')")
                    else:
                        print("💡 Usage: jump <time>")
                        print("   Examples: jump 0 (go to start), jump 25.5 (jump to time 25.5)")
                elif command == "save":
                    if len(cmd) > 1:
                        state_name = " ".join(cmd[1:])
                        self.save_state(state_name)
                        print("💡 Tip: Use 'states' to see all your saved states!")
                    else:
                        print("💡 Usage: save <name>")
                        print("   Example: save checkpoint1")
                elif command == "load":
                    if len(cmd) > 1:
                        state_name = " ".join(cmd[1:])
                        self.load_state(state_name)
                    else:
                        print("💡 Usage: load <name>")
                        print("   Use 'states' to see available saved states")
                elif command == "rewind":
                    if len(cmd) > 1:
                        try:
                            steps = int(cmd[1])
                            self.rewind_steps(steps)
                        except ValueError:
                            print("❌ Please use a whole number for steps (e.g., 'rewind 5')")
                    else:
                        print("⏪ Rewinding to the very beginning...")
                        self.rewind_to_beginning()
                        print("💡 Tip: Use 'rewind <number>' to go back specific steps!")
                elif command in ["history", "log"]:
                    self.show_temporal_history()
                    print("💡 Tip: Use 'rewind <number>' to go back to any of these events!")
                elif command == "states":
                    self.list_saved_states()
                    print("💡 Tip: Use 'load <name>' to restore any saved state!")
                elif command in ["sim", "simulate", "run"]:
                    if len(cmd) > 1:
                        try:
                            duration = float(cmd[1])
                            print(f"🧪 Starting {duration}-unit simulation...")
                            self.run_simulation(duration)
                            print("💡 Tip: Check 'history' to see what happened!")
                        except ValueError:
                            print("❌ Please use a number for duration (e.g., 'sim 10')")
                    else:
                        print("💡 Usage: sim <duration>")
                        print("   Example: sim 10 (run simulation for 10 time units)")
                elif command == "evolve":
                    print("🧬 Triggering evolution manually...")
                    self.evolve_if_triggered()
                elif command in ["clear", "cls"]:
                    os.system('clear' if os.name == 'posix' else 'cls')
                    print("🌌 QSEE Temporal Control Console")
                    self.show_status()
                else:
                    print(f"❓ Unknown command: '{command}'")
                    print("💡 Type 'help' to see all available commands!")
                    print("💡 Type 'tutorial' if you're new to QSEE!")
                    
            except KeyboardInterrupt:
                print("\n👋 Exiting QSEE. Your temporal data has been saved!")
                break
            except Exception as e:
                print(f"❌ Something went wrong: {e}")
                print("💡 Type 'help' for valid commands or 'status' to check your state")

    def create_temporal_snapshot(self, label):
        """Create a complete snapshot of current state for time travel"""
        snapshot = {
            "timestamp": time.time(),
            "label": label,
            "state": copy.deepcopy(self.state),
            "directives": copy.deepcopy(self.directives),
            "entropy_level": self.state["entropy_level"],
            "temporal_flow": self.state["temporal_flow"]
        }
        self.temporal_history.append(snapshot)
        print(f"[QSEE] Temporal snapshot created: {label}")

    def save_state(self, state_name):
        """Save current state with a custom name"""
        self.saved_states[state_name] = {
            "timestamp": datetime.now().isoformat(),
            "state": copy.deepcopy(self.state),
            "directives": copy.deepcopy(self.directives)
        }
        print(f"[QSEE] State saved as: {state_name}")

    def load_state(self, state_name):
        """Load a previously saved state"""
        if state_name in self.saved_states:
            saved = self.saved_states[state_name]
            self.state = copy.deepcopy(saved["state"])
            self.directives = copy.deepcopy(saved["directives"])
            print(f"[QSEE] State loaded: {state_name}")
            self.create_temporal_snapshot(f"loaded_{state_name}")
        else:
            print(f"[QSEE] Error: State '{state_name}' not found")

    def rewind_to_beginning(self):
        """Reset to the very first temporal state"""
        if self.temporal_history:
            first_state = self.temporal_history[0]
            self.state = copy.deepcopy(first_state["state"])
            self.directives = copy.deepcopy(first_state["directives"])
            self.state["current_time"] = 0.0
            print("[QSEE] Rewound to beginning state")
            self.create_temporal_snapshot("rewound_to_beginning")
        else:
            print("[QSEE] No temporal history available")

    def rewind_steps(self, steps):
        """Rewind a specific number of temporal steps"""
        if len(self.temporal_history) > steps:
            target_state = self.temporal_history[-(steps + 1)]
            self.state = copy.deepcopy(target_state["state"])
            self.directives = copy.deepcopy(target_state["directives"])
            print(f"[QSEE] Rewound {steps} temporal steps")
            self.create_temporal_snapshot(f"rewound_{steps}_steps")
        else:
            print(f"[QSEE] Cannot rewind {steps} steps - only {len(self.temporal_history)} states available")

    def set_time_speed(self, speed):
        """Set temporal acceleration multiplier"""
        self.state["time_speed"] = speed
        if speed == 0:
            self.state["temporal_flow"] = "frozen"
            print("[QSEE] Time frozen")
        elif speed > 1:
            self.state["temporal_flow"] = f"accelerated_{speed}x"
            print(f"[QSEE] Time accelerated to {speed}x speed")
        elif speed < 0:
            self.state["temporal_flow"] = f"reverse_{abs(speed)}x"
            self.state["time_direction"] = -1
            print(f"[QSEE] Time flowing backward at {abs(speed)}x speed")
        else:
            self.state["temporal_flow"] = "normal"
            self.state["time_direction"] = 1
            print("[QSEE] Time flow normalized")

    def freeze_time(self):
        """Completely freeze temporal progression"""
        self.state["frame_mode"] = True
        self.state["time_speed"] = 0
        self.state["temporal_flow"] = "frozen"
        print("[QSEE] Time frozen - frame-by-frame mode enabled")

    def step_frame(self):
        """Advance exactly one temporal frame when frozen"""
        if self.state["frame_mode"]:
            self.state["current_time"] += 0.01  # Single frame increment
            self.compute_entropy()
            self.create_temporal_snapshot("frame_step")
            print(f"[QSEE] Advanced one frame - time: {self.state['current_time']:.2f}")
        else:
            print("[QSEE] Not in frame mode - use freeze_time() first")

    def temporal_jump(self, target_time):
        """Jump directly to a specific time coordinate"""
        if target_time < 0:
            target_time = 0
        self.state["current_time"] = target_time
        # Find closest historical state to target time
        closest_state = None
        min_diff = float('inf')
        for snapshot in self.temporal_history:
            diff = abs(snapshot.get("state", {}).get("current_time", 0) - target_time)
            if diff < min_diff:
                min_diff = diff
                closest_state = snapshot
        
        if closest_state:
            self.state = copy.deepcopy(closest_state["state"])
            self.directives = copy.deepcopy(closest_state["directives"])
        
        self.state["current_time"] = target_time
        print(f"[QSEE] Temporal jump to time: {target_time}")
        self.create_temporal_snapshot(f"jump_to_{target_time}")

    def list_saved_states(self):
        """Display all saved states"""
        if not self.saved_states:
            print("[QSEE] No saved states available")
        else:
            print("[QSEE] Saved States:")
            for name, data in self.saved_states.items():
                print(f"  - {name}: {data['timestamp']}")

    def show_temporal_history(self, limit=10):
        """Display recent temporal history"""
        print(f"[QSEE] Recent Temporal History (last {limit}):")
        for snapshot in self.temporal_history[-limit:]:
            print(f"  {snapshot['timestamp']:.2f}: {snapshot['label']} (entropy: {snapshot.get('entropy_level', 'N/A')})")

    def advance_time(self, delta_time=None):
        """Advance time by delta, respecting current speed and direction"""
        if delta_time is None:
            delta_time = 0.1 * self.state["time_speed"] * self.state["time_direction"]
        
        self.state["current_time"] += delta_time
        
        # Prevent negative time
        if self.state["current_time"] < 0:
            self.state["current_time"] = 0
        
        # Apply temporal effects based on current time
        self.compute_entropy()
        if not self.state["frame_mode"]:
            self.create_temporal_snapshot(f"time_advance_{self.state['current_time']:.2f}")


# === Runtime ===

if __name__ == "__main__":
    import sys
    
    print("🚀 Starting QSEE...")
    env = QuantumEntropyEnv("entropy_core.si")
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        env.run()
        env.interactive_mode()
    elif len(sys.argv) > 1 and sys.argv[1] == "--tutorial":
        env.run()
        env.run_tutorial()
        env.interactive_mode()
    elif len(sys.argv) > 1 and sys.argv[1] == "--help":
        print("\n🌌 QSEE - Quantum State Entropy Environment")
        print("="*50)
        print("Control time in your .si files!")
        print("\n📖 USAGE:")
        print("  python3 qsee.py                - Basic mode")
        print("  python3 qsee.py --interactive  - Interactive console")
        print("  python3 qsee.py --tutorial     - Guided tutorial + console")
        print("  python3 qsee.py --help         - Show this help")
        print("\n💡 First time? Try: python3 qsee.py --tutorial")
    else:
        env.run()
        print(f"\n🎮 Ready for temporal control!")
        print(f"   Use: python3 qsee.py --interactive")
        print(f"   New? Use: python3 qsee.py --tutorial")
