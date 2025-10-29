import collections
import random
import os
import sys
import readline
import glob
import base64
import tempfile
import subprocess
import ast
import hashlib
import secrets
import time
import platform  # ← Add this
import shutil    # ← Add this
import capstone
import keystone
import unicorn
from art import ASCII_ART, OCCULT_SIGILS, layer_sigil_art



# Detect Termux environment
def is_termux():
    """Check if running in Termux environment."""
    # Termux typically has 'com.termux' in the executable path or TERMUX_VERSION
    return 'com.termux' in sys.executable or 'TERMUX_VERSION' in os.environ

if is_termux():
    # Termux-specific optimizations
    os.environ['TMPDIR'] = '/data/data/com.termux/files/usr/tmp'


class Sigil:
    """
    The Sigil class handles encoding, embedding, and decoding of sigil art with steganographic binary data.
    It also supports secure .si file operations.
    """

    def __init__(self, text, style="ascii"):
        """
        Initialize a Sigil object with the given text and style.
        """
        self.text = text
        self.style = style
        self.encoded = self.generate_sigil_art(text, style)

    def generate_sigil_art(self, text, style):
        """
        Generate the sigil art based on the input text and style.
        Uses recursive layers for complexity.
        Returns a string of the sigil art (each character as a 9x9 block).
        Ensures at least two unique characters per block for binary embedding.
        """
        # Use 2 or more layers for guaranteed unique characters and complexity
        if style == "ascii":
            return layer_sigil_art(text, style, num_layers=2)
        elif style == "occult":
            return layer_sigil_art(text, style, num_layers=1)
        elif style == "random":
            # Randomly choose between ASCII and OCCULT styles
            if random.choice([True, False]):
                return layer_sigil_art(text, "ascii", num_layers=2)
            else:
                return layer_sigil_art(text, "occult", num_layers=1)
        elif style == "custom":
            # Custom style can be implemented as needed
            return layer_sigil_art(text, "ascii", num_layers=2)
        else:
            raise ValueError(f"Unknown style: {style}. Supported styles are 'ascii', 'occult', 'random', and 'custom'.")

    def generate_binary_key(self):
        """
        Generate a binary key mapping for each character in the text.
        Returns a dict: {char: 8-bit binary string}
        """
        unique_chars = sorted(set(self.text))
        binary_key = {}
        for c in unique_chars:
            binary_key[c] = format(ord(c), "08b")
        return binary_key

    def embed_binary_steganographic(self, scrambled_binary):
        """
        Embed scrambled binary into the sigil art using two unique, secret characters.
        Returns (stego_art, char1, char0).
        """
        if self.style == "occult":
            from art import OCCULT_SIGILS
            # Collect all unique occult symbols used in the entire text
            occult_symbols = set()
            for c in self.text.upper():
                if c in OCCULT_SIGILS:
                    occult_symbols.add(OCCULT_SIGILS[c][0])  # First symbol
                    occult_symbols.add(OCCULT_SIGILS[c][1])  # Second symbol
            
            # Use the first two unique symbols found
            if len(occult_symbols) >= 2:
                cover1, cover0 = list(occult_symbols)[:2]
            else:
                # Fallback if somehow not enough symbols
                c = self.text[0].upper()
                cover1, cover0 = OCCULT_SIGILS[c][0], OCCULT_SIGILS[c][1]
        else:
            sigil_chars = self.encoded.replace('\n', '')
            cover_chars = list({c for c in sigil_chars if c != '\n'})
            if len(cover_chars) < 2:
                cover_chars = ['*', '+']
            cover1, cover0 = cover_chars[:2]

        char1, char0 = cover1, cover0

        # DEBUG: Print what we're looking for vs what's in the art
        print(f"DEBUG: Looking for char1='{char1}' and char0='{char0}'")
        print(f"DEBUG: Actual unique chars in art: {set(self.encoded.replace('\\n', ''))}")
        
        def count_embed_spots(art, char1, char0):
            return sum(1 for c in art if c == char1 or c == char0)

        embed_spots = count_embed_spots(self.encoded, char1, char0)
        print(f"DEBUG: embed_spots at start: {embed_spots}")
        print(f"DEBUG: scrambled_binary length: {len(scrambled_binary)}")
        max_repeats = 30 # Limit to prevent infinite loops
        repeat_count = 0
        while embed_spots < len(scrambled_binary):
            print(f"Repeating art... (repeat {repeat_count +1}), spots: {embed_spots}, needed: {len(scrambled_binary)}")
            lines = self.encoded.split('\n')
            # Repeat each line horizontally
            lines = [line + ' ' + line for line in lines]
            # Repeat vertically
            lines = lines + lines
            self.encoded = '\n'.join(lines)
            embed_spots = count_embed_spots(self.encoded, char1, char0)
            repeat_count += 1
            if repeat_count > max_repeats:
                raise RuntimeError("Could not create enough embedding spots after repeating sigil art.")

        stego_art = []
        bit_idx = 0
        for c in self.encoded:
            if (c == char1 or c == char0) and bit_idx < len(scrambled_binary):
                stego_art.append(char1 if scrambled_binary[bit_idx] == '1' else char0)
                bit_idx += 1
            else:
                stego_art.append(c)
        print("DEBUG: embed_spots at start:", embed_spots)
        print("DEBUG: scrambled_binary length:", len(scrambled_binary))
        return ''.join(stego_art), char1, char0

    @staticmethod
    def decode_binary_key(binary_chunks, encoding='utf-8', strict=False):
        """
        Decode a list of 8-bit binary strings into text with better error handling.
        
        Args:
            binary_chunks: List of 8-bit binary strings
            encoding: Text encoding to use ('utf-8', 'ascii', 'latin-1')
            strict: If True, raise errors on invalid chars. If False, skip/replace them.
        """
        chars = []
        
        for i, b in enumerate(binary_chunks):
            try:
                # Convert binary to integer
                if len(b) != 8:
                    if not strict:
                        print(f"Warning: Binary chunk {i+1} has {len(b)} bits, expected 8. Skipping.")
                        continue
                    else:
                        raise ValueError(f"Binary chunk {i+1} must be exactly 8 bits, got {len(b)}")
                
                # Convert to character code
                char_code = int(b, 2)
                
                # Handle different ranges
                if char_code == 0:
                    # NULL character - usually skip
                    if not strict:
                        continue
                    else:
                        chars.append('\x00')
                elif 1 <= char_code <= 31:
                    # Control characters - replace with readable representation
                    if strict:
                        chars.append(chr(char_code))
                    else:
                        control_names = {
                            1: '[SOH]', 2: '[STX]', 3: '[ETX]', 4: '[EOT]', 5: '[ENQ]',
                            6: '[ACK]', 7: '[BEL]', 8: '[BS]', 9: '[TAB]', 10: '[LF]',
                            11: '[VT]', 12: '[FF]', 13: '[CR]', 14: '[SO]', 15: '[SI]',
                            16: '[DLE]', 17: '[DC1]', 18: '[DC2]', 19: '[DC3]', 20: '[DC4]',
                            21: '[NAK]', 22: '[SYN]', 23: '[ETB]', 24: '[CAN]', 25: '[EM]',
                            26: '[SUB]', 27: '[ESC]', 28: '[FS]', 29: '[GS]', 30: '[RS]', 31: '[US]'
                        }
                        chars.append(control_names.get(char_code, f'[CTRL-{char_code}]'))
                elif 32 <= char_code <= 126:
                    # Standard printable ASCII
                    chars.append(chr(char_code))
                elif char_code == 127:
                    # DEL character
                    if strict:
                        chars.append(chr(127))
                    else:
                        chars.append('[DEL]')
                elif 128 <= char_code <= 255:
                    # Extended ASCII
                    try:
                        if encoding == 'utf-8':
                            # For UTF-8, try to decode as latin-1 first
                            chars.append(chr(char_code))
                        elif encoding == 'ascii':
                            if not strict:
                                chars.append(f'[{char_code}]')
                            else:
                                chars.append(chr(char_code))
                        else:
                            chars.append(chr(char_code))
                    except UnicodeError:
                        if not strict:
                            chars.append(f'[{char_code}]')
                        else:
                            raise
                else:
                    # Invalid character code (shouldn't happen with 8-bit)
                    if not strict:
                        chars.append(f'[INVALID-{char_code}]')
                    else:
                        raise ValueError(f"Invalid character code: {char_code}")
                        
            except ValueError as e:
                if not strict:
                    print(f"Warning: Could not decode binary '{b}': {e}")
                    chars.append(f'[ERROR-{b}]')
                else:
                    raise ValueError(f"Could not decode binary chunk {i+1} '{b}': {e}")
            except Exception as e:
                if not strict:
                    print(f"Warning: Unexpected error decoding '{b}': {e}")
                    chars.append(f'[ERROR-{b}]')
                else:
                    raise
    
        return ''.join(chars)

    @staticmethod
    def write_si_file(filepath, stego_art, char1, char0, pattern, binary_key):
        """
        Write a secure .si file with all decoding info, hash, and base64 obfuscation.
        """
        header = [
            "HASH:PLACEHOLDER",  # Placeholder, will be replaced after hash is computed
            "SIGILv1",
            f"char1:{char1}",
            f"char0:{char0}",
            f"pattern:{pattern}",
            f"binary_key:{binary_key}",
            "====SIGIL===="
        ]
        body = "\n".join(header) + "\n" + stego_art
        # Compute SHA-256 hash of the body (excluding the first line)
        body_for_hash = "\n".join(header[1:]) + "\n" + stego_art
        hash_digest = hashlib.sha256(body_for_hash.encode('utf-8')).hexdigest()
        # Replace placeholder with actual hash
        body = body.replace("HASH:PLACEHOLDER", f"HASH:{hash_digest}", 1)
        encoded = base64.b64encode(body.encode('utf-8')).decode('ascii')
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(encoded)

    @staticmethod
    def create_protected_si_file(filepath, stego_art, char1, char0, pattern, binary_key):
        """Create .si file with enhanced protection markers"""
        timestamp = int(time.time())
        machine_id = hashlib.sha256(platform.node().encode()).hexdigest()[:16]
        
        header = [
            "HASH:PLACEHOLDER",
            "SIGILv2",  # Version upgrade
            f"timestamp:{timestamp}",
            f"machine_id:{machine_id}",
            f"char1:{char1}",
            f"char0:{char0}",
            f"pattern:{pattern}",
            f"binary_key:{binary_key}",
            "====SIGIL===="
        ]
        body = "\n".join(header) + "\n" + stego_art
        # Compute SHA-256 hash of the body (excluding the first line)
        body_for_hash = "\n".join(header[1:]) + "\n" + stego_art
        hash_digest = hashlib.sha256(body_for_hash.encode('utf-8')).hexdigest()
        # Replace placeholder with actual hash
        body = body.replace("HASH:PLACEHOLDER", f"HASH:{hash_digest}", 1)
        encoded = base64.b64encode(body.encode('utf-8')).decode('ascii')
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(encoded)

    @staticmethod
    def add_copy_protection(filepath):
        """Add legitimate copy protection features"""
    
        # File permissions (Unix/Linux)
        os.chmod(filepath, 0o600)  # Owner read/write only
    
    # Hidden file attribute (Windows)
        if os.name == 'nt':
            subprocess.run(['attrib', '+H', filepath], check=False)
    
            # Backup verification
            create_checksum_file(filepath)

    @staticmethod
    def copy_si_file():
        """Safely copy a .si file to a new location."""
        si_files = glob.glob("*.si")
        if not si_files:
            print("No .si files found in the current directory.")
            return

        print("Available .si files:")
        for i, f in enumerate(si_files, 1):
            print(f"{i}. {f}")

        choice = input(f"Select a file to copy (1-{len(si_files)}): ").strip()
        if not choice.isdigit() or not (1 <= int(choice) <= len(si_files)):
            print("Invalid selection.")
            return

        source = si_files[int(choice) - 1]
        dest = input("Enter the destination filename: ").strip()

        if not dest.endswith(".si"):
            dest += ".si"

        try:
            Sigil.read_si_file(source)  # Verify hash
            shutil.copy2(source, dest)  # Preserve timestamps
            print(f"Successfully copied {source} to {dest}.")
        except Exception as e:
            print(f"Copy failed: {e}")

    @staticmethod
    def move_si_file():
        """Safely move a .si file to a new location."""
        si_files = glob.glob("*.si")
        if not si_files:
            print("No .si files found in the current directory.")
            return

        print("Available .si files:")
        for i, f in enumerate(si_files, 1):
            print(f"{i}. {f}")

        choice = input(f"Select a file to move (1-{len(si_files)}): ").strip()
        if not choice.isdigit() or not (1 <= int(choice) <= len(si_files)):
            print("Invalid selection.")
            return

        source = si_files[int(choice) - 1]
        dest = input("Enter the destination filename: ").strip()

        if not dest.endswith(".si"):
            dest += ".si"

        try:
            Sigil.read_si_file(source)  # Verify hash
            shutil.move(source, dest)
            print(f"Successfully moved {source} to {dest}.")
        except Exception as e:
            print(f"Move failed: {e}")

    @staticmethod
    def rename_si_file():
        """Safely rename a .si file."""
        si_files = glob.glob("*.si")
        if not si_files:
            print("No .si files found in the current directory.")
            return

        print("Available .si files:")
        for i, f in enumerate(si_files, 1):
            print(f"{i}. {f}")
    
        choice = input(f"Select a file to rename (1-{len(si_files)}): ").strip()
        if not choice.isdigit() or not (1 <= int(choice) <= len(si_files)):
            print("Invalid selection.")
            return

        source = si_files[int(choice) - 1]
        new_name = input("Enter the new filename (without extension): ").strip()
        if not new_name.endswith(".si"):
            new_name += ".si"

        try:
            Sigil.read_si_file(source)  # Verify hash
            os.rename(source, new_name)
            print(f"Successfully renamed {source} to {new_name}.")
        except Exception as e:
            print(f"Rename failed: {e}")

    @staticmethod
    def is_termux():
        """Detect if running in Termux environment."""
        return 'com.termux' in sys.executable or 'TERMUX_VERSION' in os.environ

    @staticmethod
    def create_checksum_file(filepath):
        """Create a checksum file for verification"""
        with open(filepath, 'rb') as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()
    
        checksum_file = filepath + ".checksum"
        with open(checksum_file, 'w') as f:
            f.write(f"{file_hash}  {os.path.basename(filepath)}\n")
    
        print(f"Checksum file created: {checksum_file}")

    @staticmethod
    def create_mythos_sigil(filepath, text, style="occult"):
        """
        Create a self-executing sigil that contains its own decoder.
        The sigil can interpret and execute itself without external tools.
        """
        
        # Step 1: Create the light decoder (minimal Python code)
        light_decoder = '''
import base64, hashlib, ast
def decode_self():
    with open(__file__.replace('.py', '.si'), 'r') as f:
        data = f.read()
    decoded = base64.b64decode(data).decode()
    lines = decoded.split('\\n')
    
    # Extract embedded data
    stego_art = []
    metadata = {}
    in_sigil = False
    
    for line in lines:
        if ':' in line and not in_sigil:
            key, val = line.split(':', 1)
            metadata[key] = val
        elif line == '====SIGIL====':
            in_sigil = True
        elif in_sigil:
            stego_art.append(line)
    
    # Decode the steganographic message
    char1, char0 = metadata['char1'], metadata['char0']
    pattern = ast.literal_eval(metadata['pattern'])
    
    extracted_bits = []
    for c in '\\n'.join(stego_art):
        if c == char1:
            extracted_bits.append('1')
        elif c == char0:
            extracted_bits.append('0')
    
    # Unscramble the binary
    unscrambled = [''] * len(pattern)
    for i, pos in enumerate(pattern):
        if i < len(extracted_bits):
            unscrambled[pos] = extracted_bits[i]
    
    # Convert binary to text
    binary_str = ''.join(unscrambled)
    chars = []
    for i in range(0, len(binary_str), 8):
        byte = binary_str[i:i+8]
        if len(byte) == 8:
            chars.append(chr(int(byte, 2)))
    
    message = ''.join(chars)
    print(f"🔮 MYTHOS SIGIL ACTIVATED 🔮")
    print(f"Decoded Message: {message}")
    
    # Self-destruct after revelation
    import os, time
    time.sleep(2)
    try:
        os.remove(__file__.replace('.py', '.si'))
        os.remove(__file__)
        print("🌟 Sigil has dissolved into the digital ether...")
    except:
        pass
    
    return message

if __name__ == "__main__":
    decode_self()
'''
        
        # Step 2: Create the sigil normally
        sigil = Sigil(text, style=style)
        binary_key = sigil.generate_binary_key()
        binary_string = ''.join(binary_key[c] for c in text)
        pattern = list(range(len(binary_string)))
        import random
        random.shuffle(pattern)
        scrambled = ''.join(binary_string[i] for i in pattern)
        stego_art, char1, char0 = sigil.embed_binary_steganographic(scrambled)
        
        # Step 3: Create mythos header
        mythos_id = hashlib.sha256(f"{filepath}{time.time()}".encode()).hexdigest()[:16]
        timestamp = int(time.time())
        
        header = [
            "HASH:PLACEHOLDER",
            "SIGILv4-MYTHOS",
            f"mythos_id:{mythos_id}",
            f"timestamp:{timestamp}",
            f"self_executable:true",
            f"char1:{char1}",
            f"char0:{char0}",
            f"pattern:{pattern}",
            f"binary_key:{binary_key}",
            "====SIGIL===="
        ]
        
        # Step 4: Create the sigil file
        body = "\n".join(header) + "\n" + stego_art
        body_for_hash = "\n".join(header[1:]) + "\n" + stego_art
        hash_digest = hashlib.sha256(body_for_hash.encode('utf-8')).hexdigest()
        body = body.replace("HASH:PLACEHOLDER", f"HASH:{hash_digest}", 1)
        encoded = base64.b64encode(body.encode('utf-8')).decode('ascii')
        
        # Step 5: Write the .si file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(encoded)
        
        # Step 6: Create the executable Python file
        python_filename = filepath.replace('.si', '_mythos.py')
        with open(python_filename, 'w', encoding='utf-8') as f:
            f.write(light_decoder)
        
        print(f"🔮 Mythos Sigil created: {filepath}")
        print(f"🐍 Self-executor created: {python_filename}")
        print(f"✨ Run 'python {python_filename}' to activate the sigil!")
        
        return filepath, python_filename

    @staticmethod
    def create_time_decay_mythos(filepath, text, decay_hours=24, style="occult", enable_entropy_decay=False, entropy_threshold=168):
        """
        Create a mythos sigil with optional entropy decay and environmental adaptation.
        
        Args:
            enable_entropy_decay: Enable message degradation over time
            entropy_threshold: Hours after which entropy decay begins (default: 1 week = 168 hours)
        """
        
        current_time = int(time.time())
        activation_time = current_time + int(decay_hours * 3600)
        entropy_start_time = current_time + int(entropy_threshold * 3600)
        
        # Enhanced time decoder with entropy decay capabilities
        time_decoder = f'''
import base64, hashlib, ast, time, os, random, platform
ACTIVATION_TIME = {activation_time}
ENTROPY_START_TIME = {entropy_start_time}
ENTROPY_ENABLED = {str(enable_entropy_decay).lower()}
ORIGINAL_CREATION = {current_time}

class DigitalEntropy:
    """Simulates digital decay and environmental adaptation"""
    
    @staticmethod
    def calculate_entropy_level():
        """Calculate current entropy level based on time elapsed"""
        current_time = int(time.time())
        if not ENTROPY_ENABLED or current_time < ENTROPY_START_TIME:
            return 0.0
        
        # Entropy increases over time (exponential decay model)
        time_beyond_threshold = current_time - ENTROPY_START_TIME
        weeks_elapsed = time_beyond_threshold / (7 * 24 * 3600)  # Convert to weeks
        
        # Entropy grows exponentially: 0.1 after 1 week, 0.3 after 2 weeks, etc.
        entropy = min(0.8, 0.1 * (1.5 ** weeks_elapsed))  # Cap at 80% corruption
        return entropy
    
    @staticmethod
    def environmental_stress_factor():
        """Calculate stress based on environmental factors"""
        stress = 0.0
        
        # System load stress
        try:
            load_avg = os.getloadavg()[0] if hasattr(os, 'getloadavg') else 0
            stress += min(0.1, load_avg / 10)  # High system load increases stress
        except:
            pass
        
        # File access patterns (defensive mechanism)
        try:
            # Check if sigil has been accessed recently
            sigil_file = __file__.replace('.py', '.si')
            if os.path.exists(sigil_file):
                last_access = os.path.getatime(sigil_file)
                current = time.time()
                access_frequency = (current - last_access) / 3600  # Hours since last access
                
                if access_frequency < 1:  # Accessed within last hour = suspicious
                    stress += 0.2  # Defensive response
        except:
            pass
        
        # Random quantum uncertainty
        quantum_noise = random.random() * 0.05  # Up to 5% random noise
        stress += quantum_noise
        
        return min(0.5, stress)  # Cap total environmental stress
    
    @staticmethod
    def apply_entropy_corruption(message, entropy_level, stress_factor):
        """Apply entropy decay to the message"""
        if entropy_level == 0 and stress_factor == 0:
            return message
        
        total_corruption = min(0.9, entropy_level + stress_factor)
        chars = list(message)
        corrupted_chars = int(len(chars) * total_corruption)
        
        # Define corruption types
        corruption_types = [
            'character_drift',    # Characters change to similar ones
            'bit_rot',           # Random character substitution  
            'quantum_tunneling', # Characters phase in/out of existence
            'temporal_echo',     # Characters repeat or disappear
            'dimensional_bleed'  # Characters from other dimensions
        ]
        
        # Apply corruptions
        for _ in range(corrupted_chars):
            if not chars:
                break
                
            pos = random.randint(0, len(chars) - 1)
            corruption_type = random.choice(corruption_types)
            
            if corruption_type == 'character_drift':
                # Drift to similar characters
                original = chars[pos]
                if original.isalpha():
                    # Drift within alphabet
                    if original.isupper():
                        chars[pos] = chr((ord(original) - ord('A') + random.randint(-2, 2)) % 26 + ord('A'))
                    else:
                        chars[pos] = chr((ord(original) - ord('a') + random.randint(-2, 2)) % 26 + ord('a'))
                elif original.isdigit():
                    chars[pos] = str((int(original) + random.randint(-2, 2)) % 10)
            
            elif corruption_type == 'bit_rot':
                # Random substitution
                substitutes = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*'
                chars[pos] = random.choice(substitutes)
            
            elif corruption_type == 'quantum_tunneling':
                # Character phases out of existence
                if random.random() < 0.3:  # 30% chance to disappear
                    chars[pos] = ''
                else:  # 70% chance to become quantum superposition
                    chars[pos] = random.choice(['◊', '◇', '◈', '◉', '◎', '●', '○'])
            
            elif corruption_type == 'temporal_echo':
                # Character repeats or creates echoes
                if random.random() < 0.5:
                    chars[pos] = chars[pos] * random.randint(2, 4)  # Echo
                else:
                    chars[pos] = ''  # Temporal void
            
            elif corruption_type == 'dimensional_bleed':
                # Characters from other dimensions/languages
                dimensional_chars = ['ξ', 'ψ', 'Ω', '∞', '∂', '∇', '∅', '∈', '∋', '∀', '∃', '∄', '∧', '∨', '⊕', '⊗']
                chars[pos] = random.choice(dimensional_chars)
        
        return ''.join(chars)
    
    @staticmethod
    def adaptive_learning():
        """Check for analysis attempts and adapt defensively"""
        threats_detected = []
        
        # Check for debugger
        import sys
        if hasattr(sys, 'gettrace') and sys.gettrace():
            threats_detected.append('debugger')
        
        # Check for unusual process behavior
        try:
            import psutil
            current_process = psutil.Process()
            if current_process.memory_percent() > 50:  # High memory usage
                threats_detected.append('memory_analysis')
        except ImportError:
            pass
        
        # Check file system for analysis tools
        analysis_tools = ['gdb', 'strace', 'ltrace', 'objdump', 'hexdump', 'strings']
        for tool in analysis_tools:
            try:
                import subprocess
                result = subprocess.run(['which', tool], capture_output=True, text=True)
                if result.returncode == 0:
                    threats_detected.append(f'tool_{{tool}}')
            except:
                pass
        
        return threats_detected

def check_time_lock():
    current_time = int(time.time())
    print(f"🕐 Current time: {{time.ctime(current_time)}}")
    print(f"🕐 Activation time: {{time.ctime(ACTIVATION_TIME)}}")
    
    if ENTROPY_ENABLED:
        entropy = DigitalEntropy.calculate_entropy_level()
        stress = DigitalEntropy.environmental_stress_factor()
        total_age = (current_time - ORIGINAL_CREATION) / (24 * 3600)  # Days
        
        print(f"🧬 Sigil age: {{total_age:.1f}} days")
        print(f"⚗️ Entropy level: {{entropy:.2%}}")
        print(f"🌡️ Environmental stress: {{stress:.2%}}")
        
        if entropy > 0.1:
            print(f"⚠️ WARNING: Message experiencing entropy decay!")
        
        # Adaptive threat detection
        threats = DigitalEntropy.adaptive_learning()
        if threats:
            print(f"🛡️ DEFENSIVE MODE: Threats detected: {{', '.join(threats)}}")
            return False  # Refuse to activate if under analysis
    
    if current_time < ACTIVATION_TIME:
        remaining = ACTIVATION_TIME - current_time
        hours = remaining // 3600
        minutes = (remaining % 3600) // 60
        seconds = remaining % 60
        print(f"🔒 Mythos Sigil is time-locked!")
        print(f"⏰ Will activate in {{hours}}h {{minutes}}m {{seconds}}s")
        return False
    return True

def decode_self():
    if not check_time_lock():
        return None
        
    print(f"⏰ TIME LOCK EXPIRED - MYTHOS SIGIL ACTIVATING!")
    
    # Check for entropy effects
    if ENTROPY_ENABLED:
        entropy = DigitalEntropy.calculate_entropy_level()
        stress = DigitalEntropy.environmental_stress_factor()
        
        if entropy > 0 or stress > 0:
            print(f"🧬 Applying entropy decay... ({{(entropy + stress):.1%}} corruption)")
    
    with open(__file__.replace('.py', '.si'), 'r') as f:
        data = f.read()
    decoded = base64.b64decode(data).decode()
    lines = decoded.split('\\n')
    
    # Extract embedded data
    stego_art = []
    metadata = {{}}
    in_sigil = False
    
    for line in lines:
        if ':' in line and not in_sigil:
            key, val = line.split(':', 1)
            metadata[key] = val
        elif line == '====SIGIL====':
            in_sigil = True
        elif in_sigil:
            stego_art.append(line)
    
    # Decode the steganographic message
    char1, char0 = metadata['char1'], metadata['char0']
    pattern = ast.literal_eval(metadata['pattern'])
    
    extracted_bits = []
    for c in '\\n'.join(stego_art):
        if c == char1:
            extracted_bits.append('1')
        elif c == char0:
            extracted_bits.append('0')
    
    # Unscramble the binary
    unscrambled = [''] * len(pattern)
    for i, pos in enumerate(pattern):
        if i < len(extracted_bits):
            unscrambled[pos] = extracted_bits[i]
    
    # Convert binary to text
    binary_str = ''.join(unscrambled)
    chars = []
    for i in range(0, len(binary_str), 8):
        byte = binary_str[i:i+8]
        if len(byte) == 8:
            chars.append(chr(int(byte, 2)))
    
    message = ''.join(chars)
    
    # Apply entropy corruption if enabled
    if ENTROPY_ENABLED:
        entropy = DigitalEntropy.calculate_entropy_level()
        stress = DigitalEntropy.environmental_stress_factor()
        
        if entropy > 0 or stress > 0:
            original_message = message
            message = DigitalEntropy.apply_entropy_corruption(message, entropy, stress)
            
            print(f"🔮✨ ENTROPIC MYTHOS SIGIL REVEALED ✨🔮")
            print(f"📜 Original Message ({{entropy + stress:.1%}} corrupted):")
            print(f"   '{{original_message}}'")
            print(f"🧬 Current State:")
            print(f"   '{{message}}'")
            
            # Show corruption analysis
            if entropy > 0.3:
                print(f"⚠️ SEVERE ENTROPY: Message heavily degraded by time")
            if stress > 0.2:
                print(f"🛡️ DEFENSIVE CORRUPTION: Environmental stress detected")
            
            # Quantum uncertainty message
            if random.random() < 0.1:  # 10% chance
                print(f"🌌 QUANTUM ECHO: '{{random.choice(['The void remembers...', 'Time is a flat circle...', 'All messages converge...', 'The entropy speaks...'])}}'")
        else:
            print(f"🔮✨ MYTHOS SIGIL REVEALED ✨🔮")
            print(f"📜 Ancient Message: {{message}}")
    else:
        print(f"🔮✨ MYTHOS SIGIL REVEALED ✨🔮")
        print(f"📜 Ancient Message: {{message}}")
    
    # Self-destruct after revelation
    time.sleep(3)
    try:
        os.remove(__file__.replace('.py', '.si'))
        os.remove(__file__)
        print("🌟 The sigil dissolves, its purpose fulfilled...")
    except:
        pass
    
    return message

if __name__ == "__main__":
    decode_self()
'''
    
        # Create the sigil normally
        sigil = Sigil(text, style=style)
        binary_key = sigil.generate_binary_key()
        binary_string = ''.join(binary_key[c] for c in text)
        pattern = list(range(len(binary_string)))
        import random
        random.shuffle(pattern)
        scrambled = ''.join(binary_string[i] for i in pattern)
        stego_art, char1, char0 = sigil.embed_binary_steganographic(scrambled)
    
        # Create mythos header
        mythos_id = hashlib.sha256(f"{filepath}{current_time}".encode()).hexdigest()[:16]
    
        # Add entropy configuration to header
        header = [
            "HASH:PLACEHOLDER",
            "SIGILv4-MYTHOS-TIMEDECAY-ENTROPIC" if enable_entropy_decay else "SIGILv4-MYTHOS-TIMEDECAY",
            f"mythos_id:{mythos_id}",
            f"timestamp:{current_time}",
            f"activation_time:{activation_time}",
            f"entropy_start_time:{entropy_start_time}",
            f"entropy_enabled:{enable_entropy_decay}",
            f"decay_hours:{decay_hours}",
            f"entropy_threshold:{entropy_threshold}",
            f"self_executable:true",
            f"char1:{char1}",
            f"char0:{char0}",
            f"pattern:{pattern}",
            f"binary_key:{binary_key}",
            "====SIGIL===="
        ]
    
        # Create the sigil file
        body = "\n".join(header) + "\n" + stego_art
        body_for_hash = "\n".join(header[1:]) + "\n" + stego_art
        hash_digest = hashlib.sha256(body_for_hash.encode('utf-8')).hexdigest()
        body = body.replace("HASH:PLACEHOLDER", f"HASH:{hash_digest}", 1)
        encoded = base64.b64encode(body.encode('utf-8')).decode('ascii')
    
        # Write the .si file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(encoded)
    
        # Create the executable Python file
        py_filename = filepath.replace('.si', '_timed_mythos.py')
        with open(py_filename, 'w', encoding='utf-8') as f:
            f.write(time_decoder)
    
        print(f"🔮 Time-Decay Mythos Sigil created: {filepath}")
        print(f"⏰ Will activate at: {time.ctime(activation_time)}")
        print(f"🐍 Self-executor: {py_filename}")
    
        if enable_entropy_decay:
            print(f"🧬 Entropic Mythos Sigil created with decay after {entropy_threshold} hours")
            print(f"⚗️ Message will begin degrading after: {time.ctime(entropy_start_time)}")
    
        return filepath, py_filename

    @staticmethod
    def decompile_machine_code(binary_file_path, architecture="auto"):
        """
        Decompile machine code into sigil-encoded pseudocode.
        Enhanced with Termux support and fallback options.
        """
    
        if architecture == "auto":
            if Sigil.is_termux():
                architecture = "arm64"
            else:
                architecture = "x86_64"

        try:
            # Fix: Use specific imports instead of wildcard
            import capstone
            return Sigil._decompile_with_capstone(binary_file_path, architecture, capstone)
        except ImportError:
            print("🔧 Capstone not available, using built-in disassembler...")
            return Sigil._decompile_builtin(binary_file_path, architecture)

    @staticmethod
    def _decompile_builtin(binary_file_path, architecture):
        """
        Built-in disassembler for when capstone is not available.
        Works purely with Python standard library.
        """
    
        with open(binary_file_path, 'rb') as f:
            data = f.read(256)  # Analyze first 256 bytes
    
        # Simple instruction pattern recognition
        pseudocode_lines = []
    
        for i in range(0, len(data), 4):  # Process in 4-byte chunks
            chunk = data[i:i+4]
            if len(chunk) < 4:
                break
            
            # Convert to hex representation
            hex_repr = ' '.join(f'{b:02x}' for b in chunk)
            
            # Simple pattern matching for common instructions
            if chunk[0] in [0x48, 0x49, 0x4c]:  # Common x64 prefixes
                pseudocode_lines.append(f"⛧ REGISTER_OPERATION ⛧ → {hex_repr}")
            elif chunk[0] in [0xe8, 0xe9]:  # Call/Jump instructions
                pseudocode_lines.append(f"⚚ CONTROL_FLOW ⚚ → {hex_repr}")
            elif chunk[0] in [0x89, 0x8b]:  # MOV instructions
                pseudocode_lines.append(f"📦 DATA_TRANSFER 📦 → {hex_repr}")
            else:
                pseudocode_lines.append(f"⟡ INSTRUCTION({hex_repr}) ⟡")
    
        return '\n'.join(pseudocode_lines)

    @staticmethod
    def decode_decompiled_sigil(sigil_file):
        """
        Decode a sigil containing decompiled pseudocode.
        """
    
        # Decode the sigil normally
        pseudocode = Sigil.decode_si_file(sigil_file)
    
        # Parse pseudocode into human-readable format
        human_readable = Sigil.pseudocode_to_human_readable(pseudocode)
    
        return human_readable
    
    @staticmethod
    def _decompile_with_capstone(binary_file_path, architecture, capstone):
        """
        Decompile using Capstone disassembly engine.
        """
        
        arch_map = {
            "x86_64": (capstone.CS_ARCH_X86, capstone.CS_MODE_64),
            "x86_32": (capstone.CS_ARCH_X86, capstone.CS_MODE_32),
            "arm64": (capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM),
            "mips": (capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32)
        }
        
        if architecture not in arch_map:
            raise ValueError(f"Unsupported architecture: {architecture}")
            
        cs_arch, cs_mode = arch_map[architecture]
        md = capstone.Cs(cs_arch, cs_mode)
        
        with open(binary_file_path, 'rb') as f:
            code = f.read(1024)  # Read first 1KB
            
        instructions = []
        for instruction in md.disasm(code, 0x1000):
            instructions.append({
                'address': instruction.address,
                'mnemonic': instruction.mnemonic,
                'operands': instruction.op_str,
                'bytes': instruction.bytes
            })
        
        # Convert to mystical pseudocode
        return Sigil._generate_semantic_pseudocode(instructions)
    
    @staticmethod
    def _generate_semantic_pseudocode(disassembly):
        """
        Convert assembly instructions to semantic pseudocode.
        """
        
        # Semantic mapping for common operations
        semantic_map = {
            # Stack operations
            'mov': {'stack_frame': '⛧ FRAME_OPERATION ⛧', 'data_move': '☿ DATA_TRANSFER ☿'},
            'push': '☽ STACK_PUSH ☽',
            'pop': '☾ STACK_POP ☾',
            'call': '⚚ FUNCTION_INVOKE ⚚',
            'ret': '⚕ FUNCTION_RETURN ⚕',
            
            # Arithmetic
            'add': '⊕ ARITHMETIC_ADD ⊕',
            'sub': '⊖ ARITHMETIC_SUB ⊖',
            'mul': '⊗ ARITHMETIC_MUL ⊗',
            'div': '⊘ ARITHMETIC_DIV ⊘',
            
            # Logic
            'and': '☯ LOGIC_AND ☯',
            'or': '☰ LOGIC_OR ☰',
            'xor': '☱ LOGIC_XOR ☱',
            'not': '☲ LOGIC_NOT ☲',
            
            # Control flow
            'jmp': '⤴ UNCONDITIONAL_JUMP ⤴',
            'je': '⤵ CONDITIONAL_JUMP_EQUAL ⤵',
            'jne': '⤶ CONDITIONAL_JUMP_NOT_EQUAL ⤶',
            'cmp': '⚖ COMPARISON ⚖',
            
            # Memory
            'lea': '🔗 MEMORY_ADDRESS_LOAD 🔗',
        }
        
        pseudocode_lines = []
        
        for instruction in disassembly:
            mnemonic = instruction['mnemonic']
            operands = instruction['operands']
            
            # Generate semantic representation
            if mnemonic in semantic_map:
                if isinstance(semantic_map[mnemonic], dict):
                    # Context-dependent mapping
                    if 'rbp' in operands or 'rsp' in operands or 'sp' in operands:
                        semantic = semantic_map[mnemonic]['stack_frame']
                    else:
                        semantic = semantic_map[mnemonic]['data_move']
                else:
                    semantic = semantic_map[mnemonic]
            else:
                semantic = f'⟡ UNKNOWN_OPERATION({mnemonic}) ⟡'
                
            # Create pseudocode line
            pseudocode_line = f"{semantic} → {operands}"
            pseudocode_lines.append(pseudocode_line)
        
        return '\n'.join(pseudocode_lines)

    @staticmethod
    def pseudocode_to_human_readable(pseudocode):
        """
        Convert symbolic pseudocode to plain English descriptions.
        """
    
        translation_map = {
            '⛧ FRAME_OPERATION ⛧': 'Set up function stack frame',
            '☽ STACK_PUSH ☽': 'Push value onto stack',
            '☾ STACK_POP ☾': 'Pop value from stack',
            '⚚ FUNCTION_INVOKE ⚚': 'Call function',
            '⚕ FUNCTION_RETURN ⚕': 'Return from function',
            '⊕ ARITHMETIC_ADD ⊕': 'Add two values',
            '⊖ ARITHMETIC_SUB ⊖': 'Subtract values',
            '⊗ ARITHMETIC_MUL ⊗': 'Multiply values',
            '⊘ ARITHMETIC_DIV ⊘': 'Divide values',
            '☯ LOGIC_AND ☯': 'Logical AND operation',
            '☰ LOGIC_OR ☰': 'Logical OR operation',
            '☱ LOGIC_XOR ☱': 'Logical XOR operation',
            '☲ LOGIC_NOT ☲': 'Logical NOT operation',
            '⤴ UNCONDITIONAL_JUMP ⤴': 'Jump to address',
            '⤵ CONDITIONAL_JUMP_EQUAL ⤵': 'Jump if equal',
            '⤶ CONDITIONAL_JUMP_NOT_EQUAL ⤶': 'Jump if not equal',
            '⚖ COMPARISON ⚖': 'Compare two values',
            '🔗 MEMORY_ADDRESS_LOAD 🔗': 'Load memory address',
            '📦 MEMORY_TRANSFER 📦': 'Transfer data in memory'
        }
    
        lines = pseudocode.split('\n')
        human_lines = []
    
        for line in lines:
            for symbol, description in translation_map.items():
                if symbol in line:
                    operands = line.split('→')[1].strip() if '→' in line else ''
                    human_line = f"{description}: {operands}"
                    human_lines.append(human_line)
                    break
            else:
                human_lines.append(line)  # Keep unrecognized lines as-is
    
        return '\n'.join(human_lines)

    @staticmethod
    def read_si_file(filepath):
        """
        Read and verify a .si file, returning the components needed for decoding.
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            encoded = f.read()
        decoded = base64.b64decode(encoded.encode('ascii')).decode('utf-8')
        lines = decoded.splitlines()
    
        # Verify hash
        if not lines[0].startswith("HASH:"):
            raise ValueError("Invalid .si file format")
        file_hash = lines[0].split(":", 1)[1]
        body = "\n".join(lines[1:])
        actual_hash = hashlib.sha256(body.encode('utf-8')).hexdigest()
        if file_hash != actual_hash:
            raise ValueError("File has been tampered with! Hash verification failed.")
    
        # Parse metadata
        metadata = {}
        sigil_start = None
        for i, line in enumerate(lines[1:], 1):
            if line == "====SIGIL====":
                sigil_start = i + 1
                break
            if ":" in line:
                key, value = line.split(":", 1)
                metadata[key] = value
    
        if sigil_start is None:
            raise ValueError("No sigil art found in file")
    
        stego_art = "\n".join(lines[sigil_start:])
        char1 = metadata['char1']
        char0 = metadata['char0']
        pattern = ast.literal_eval(metadata['pattern'])
        binary_key = ast.literal_eval(metadata['binary_key'])
    
        return stego_art, char1, char0, pattern, binary_key        

    @staticmethod
    def write_evolutionary_si_file(filepath, stego_art, char1, char0, pattern, binary_key, 
                          evolution_config=None):
        """
        Create evolutionary .si file that can mature/evolve over time or conditions.
        """
        
        if evolution_config is None:
            evolution_config = {
                'state': 'mature',
                'evolution_type': 'none',
                'mature_date': None,
                'dependencies': [],
                'generation': 0,
                'parent_sigils': [],
                'mutation_rate': 0.0,
                'trigger_conditions': {}
            }
        
        # Generate evolution metadata
        evolution_id = hashlib.sha256(f"{filepath}{time.time()}".encode()).hexdigest()[:16]
        timestamp = int(time.time())
        machine_id = hashlib.sha256(platform.node().encode()).hexdigest()[:16]
        
        # If immature, encode the actual data differently
        if evolution_config['state'] == 'immature':
            # Create "genetic" encoding - the sigil contains evolution instructions
            genetic_data = {
                'original_pattern': pattern,
                'original_binary_key': binary_key,
                'original_stego_art': stego_art,
                'original_char1': char1,
                'original_char0': char0
            }
            
            # Encode genetic data as base64
            genetic_encoded = base64.b64encode(str(genetic_data).encode()).decode()
            
            # Create immature sigil art (different from mature)
            immature_sigil = Sigil("EVOLVING", style="occult")
            immature_art = immature_sigil.encoded
            
            # Use genetic data instead of original
            actual_stego_art = immature_art
            actual_pattern = [0] * len(genetic_encoded)  # Dummy pattern
            actual_binary_key = {'E': '01000101', 'V': '01010110', 'O': '01001111', 'L': '01001100', 'I': '01001001', 'N': '01001110', 'G': '01000111'}
            actual_char1, actual_char0 = '☯', '☽'  # Occult symbols for immature state
        else:
            # Mature sigil uses original data
            actual_stego_art = stego_art
            actual_pattern = pattern
            actual_binary_key = binary_key
            actual_char1, actual_char0 = char1, char0
            genetic_encoded = ""
        
        header = [
            "HASH:PLACEHOLDER",
            "SIGILv3-EVOLUTIONARY",
            f"evolution_id:{evolution_id}",
            f"timestamp:{timestamp}",
            f"machine_id:{machine_id}",
            f"evolution_state:{evolution_config['state']}",
            f"evolution_type:{evolution_config['evolution_type']}",
            f"generation:{evolution_config['generation']}",
            f"mature_date:{evolution_config['mature_date']}",
            f"dependencies:{','.join(evolution_config['dependencies'])}",
            f"parent_sigils:{','.join(evolution_config['parent_sigils'])}",
            f"mutation_rate:{evolution_config['mutation_rate']}",
            f"trigger_conditions:{base64.b64encode(str(evolution_config['trigger_conditions']).encode()).decode()}",
            f"genetic_data:{genetic_encoded}",
            f"char1:{actual_char1}",
            f"char0:{actual_char0}",
            f"pattern:{actual_pattern}",
            f"binary_key:{actual_binary_key}",
            "====SIGIL===="
        ]
        
        body = "\n".join(header) + "\n" + actual_stego_art
        body_for_hash = "\n".join(header[1:]) + "\n" + actual_stego_art
        hash_digest = hashlib.sha256(body_for_hash.encode('utf-8')).hexdigest()
        body = body.replace("HASH:PLACEHOLDER", f"HASH:{hash_digest}", 1)
        encoded = base64.b64encode(body.encode('utf-8')).decode('ascii')
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(encoded)

    @staticmethod
    def check_evolution_conditions(filepath):
        """
        Check if an immature sigil is ready to evolve/mature.
        Returns (can_evolve, reason)
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                encoded = f.read()
            decoded = base64.b64decode(encoded.encode('ascii')).decode('utf-8')
            lines = decoded.splitlines()
            
            # Parse evolution metadata
            evolution_data = {}
            for line in lines[1:]:
                if ":" in line and not line.startswith("===="):
                    key, value = line.split(":", 1)
                    evolution_data[key] = value
            
            state = evolution_data.get('evolution_state', 'mature')
            if state == 'mature':
                return True, "Already mature"
            
            evolution_type = evolution_data.get('evolution_type', 'none')
            current_time = int(time.time())
            
            if evolution_type == 'temporal':
                mature_date = evolution_data.get('mature_date')
                if mature_date and mature_date != 'None':
                    mature_timestamp = int(mature_date)
                    if current_time >= mature_timestamp:
                        return True, f"Temporal trigger reached at {time.ctime(mature_timestamp)}"
                    else:
                        remaining = mature_timestamp - current_time
                        return False, f"Will mature in {remaining} seconds ({time.ctime(mature_timestamp)})"
            
            elif evolution_type == 'relational':
                dependencies = evolution_data.get('dependencies', '').split(',')
                dependencies = [d.strip() for d in dependencies if d.strip()]
                
                if not dependencies:
                    return True, "No dependencies required"
                
                # Check if dependency sigils exist and are mature
                missing_deps = []
                for dep in dependencies:
                    if not os.path.exists(dep):
                        missing_deps.append(f"{dep} (not found)")
                    else:
                        dep_can_evolve, _ = Sigil.check_evolution_conditions(dep)
                        if not dep_can_evolve:
                            missing_deps.append(f"{dep} (not mature)")
                
                if not missing_deps:
                    return True, "All dependencies satisfied"
                else:
                    return False, f"Missing dependencies: {', '.join(missing_deps)}"
            
            elif evolution_type == 'conditional':
                # Parse trigger conditions
                trigger_encoded = evolution_data.get('trigger_conditions', '')
                if trigger_encoded:
                    try:
                        trigger_conditions = eval(base64.b64decode(trigger_encoded).decode())
                        # Check custom conditions here
                        # For now, always return True for conditional
                        return True, "Conditional trigger met"
                    except:
                        return False, "Invalid trigger conditions"
            
            elif evolution_type == 'cyclical':
                # Cyclical evolution based on time patterns
                cycle_length = 3600  # 1 hour default
                creation_time = int(evolution_data.get('timestamp', current_time))
                elapsed = current_time - creation_time
                cycle_position = elapsed % cycle_length
                
                # Mature for half the cycle, immature for the other half
                if cycle_position < cycle_length // 2:
                    return True, f"In mature phase of cycle (position: {cycle_position}/{cycle_length})"
                else:
                    return False, f"In immature phase of cycle (position: {cycle_position}/{cycle_length})"
            
            return False, "Unknown evolution type"
            
        except Exception as e:
            return False, f"Error checking evolution: {e}"

    @staticmethod
    def evolve_sigil(filepath):
        """
        Evolve an immature sigil into its mature form.
        """
        can_evolve, reason = Sigil.check_evolution_conditions(filepath)
        if not can_evolve:
            raise ValueError(f"Cannot evolve sigil: {reason}")
        
        # Read the immature sigil
        with open(filepath, 'r', encoding='utf-8') as f:
            encoded = f.read()
        decoded = base64.b64decode(encoded.encode('ascii')).decode('utf-8')
        lines = decoded.splitlines()
        
        # Extract genetic data
        genetic_encoded = ""
        for line in lines:
            if line.startswith("genetic_data:"):
                genetic_encoded = line.split(":", 1)[1]
                break
        
        if not genetic_encoded:
            raise ValueError("No genetic data found in immature sigil")
        
        # Decode genetic information
        genetic_data = eval(base64.b64decode(genetic_encoded).decode())
        
        # Extract original sigil data
        original_stego_art = genetic_data['original_stego_art']
        original_char1 = genetic_data['original_char1']
        original_char0 = genetic_data['original_char0']
        original_pattern = genetic_data['original_pattern']
        original_binary_key = genetic_data['original_binary_key']
        
        # Create mature version
        evolution_config = {
            'state': 'mature',
            'evolution_type': 'evolved',
            'generation': 1,  # Increment generation
            'mature_date': int(time.time()),
            'dependencies': [],
            'parent_sigils': [filepath],
            'mutation_rate': 0.0,
            'trigger_conditions': {}
        }
        
        # Write evolved sigil
        evolved_path = filepath.replace('.si', '_evolved.si')
        Sigil.write_evolutionary_si_file(
            evolved_path, 
            original_stego_art, 
            original_char1, 
            original_char0, 
            original_pattern, 
            original_binary_key,
            evolution_config
        )
        
        print(f"✨ Sigil evolved: {filepath} → {evolved_path}")
        print(f"Reason: {reason}")
        
        return evolved_path

# --- Functional encoding helpers ---

def encode_payload_in_char(char, payload, payload_type="text", lang=None, filename=None):
    """
    Hide a payload (text, image, or code) inside a single character using zero-width spaces.
    """
    meta = f"{payload_type}|"
    if payload_type == "code":
        meta += f"{lang}|"
        b64 = base64.b64encode(payload.encode()).decode()
    elif payload_type == "image":
        meta += f"{filename}|"
        with open(payload, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
    else:
        b64 = base64.b64encode(payload.encode()).decode()
    hidden = char + ''.join('\u200b' + c for c in (meta + b64))
    return hidden

def decode_payload_from_char(encoded_char):
    """
    Extract and decode a payload hidden in a character using zero-width spaces.
    Returns (payload_type, payload, extra_info)
    """
    parts = encoded_char.split('\u200b')
    if len(parts) < 2:
        return None, None, None
    meta_and_b64 = ''.join(parts[1:])
    if "|" in meta_and_b64:
        meta, b64 = meta_and_b64.split("|", 1)
        if meta == "text":
            return "text", base64.b64decode(b64).decode(), None
        elif meta.startswith("code"):
            lang, b64 = b64.split("|", 1)
            return "code", base64.b64decode(b64).decode(), lang
        elif meta.startswith("image"):
            filename, b64 = b64.split("|", 1)
            return "image", base64.b64decode(b64), filename
    # fallback
    return "text", base64.b64decode(meta_and_b64).decode(), None

RED = "\033[1;31m"
GREEN = "\033[1;32m"
BOLD = "\033[1m"
RESET = "\033[0m"

if __name__ == "__main__":
    import glob

    while True:
        print("\nSigil Encoder/Decoder")
        print("1.  Encode text input")
        print("2.  Encode a file")
        print("3.  Decode/Decompile a file")
        print("4.  Functional Encoding (hide in a character)")
        print("5.  Decode from .si file (auto/self-destruct)")
        print("6.  Peek into .si file (safe, no self-destruct)")
        print("7.  File management (copy, move, rename)")
        print("8.  Create Evolutionary Sigil")
        print("9.  Check Evolution Status")
        print("10. Force Evolution")
        print("11. Create Mythos Sigil (Self-Executing)")
        print("12. Exit")
        choice = input("Choose an option (1-12): ").strip()

        # 1. Encode text input
        if choice == "1":
            text = input("Enter the text to encode: ")
            style = input("Choose encoding style (ascii, random, occult, custom): ").strip().lower()
            if style not in ("ascii", "random", "occult", "custom"):
                style = "ascii"
            sigil = Sigil(text, style=style)
            binary_key = sigil.generate_binary_key()
            binary_string = ''.join(binary_key[c] for c in text)
            pattern = list(range(len(binary_string)))
            import random
            random.shuffle(pattern)
            scrambled = ''.join(binary_string[i] for i in pattern)
            stego_art, char1, char0 = sigil.embed_binary_steganographic(scrambled)
            print("=== Encoded Sigil Art ===")
            print(sigil.encoded)
            print("=== Sigil Art with Embedded Binary ===")
            print(stego_art)
            save = input("Save to .si file? (y/n): ").strip().lower()
            if save == "y":
                filename = input("Enter filename (without extension): ").strip() + ".si"
                Sigil.write_si_file(filename, stego_art, char1, char0, pattern, binary_key)
                print(f"{GREEN}{BOLD}Saved to {filename}{RESET}")
            continue

        # 2. Encode a file
        elif choice == "2":
            # Search for files in current directory (excluding .si files and common non-text files)
            script_dir = os.path.dirname(os.path.abspath(__file__))
            cwd = os.getcwd()
            
            # Get all files, excluding certain extensions
            exclude_extensions = {'.si', '.pyc', '.exe', '.bin', '.jpg', '.jpeg', '.png', '.gif', '.mp4', '.avi', '.zip', '.tar', '.gz'}
            all_files = []
            
            # Look in current directory
            for file in os.listdir(cwd):
                if os.path.isfile(os.path.join(cwd, file)):
                    _, ext = os.path.splitext(file.lower())
                    if ext not in exclude_extensions:
                        all_files.append(os.path.join(cwd, file))
            
            # Also look in script directory if different
            if script_dir != cwd:
                for file in os.listdir(script_dir):
                    filepath = os.path.join(script_dir, file)
                    if os.path.isfile(filepath):
                        _, ext = os.path.splitext(file.lower())
                        if ext not in exclude_extensions and filepath not in all_files:
                            all_files.append(filepath)
            
            all_files = sorted(all_files)
            
            if not all_files:
                print("No suitable files found in current or script directory.")
                filepath = input("Enter the path to the file to encode manually: ").strip()
                filepath = os.path.expanduser(filepath)
                if not os.path.isfile(filepath):
                    print(f"File '{filepath}' does not exist.")
                    continue
            else:
                print("Found the following files to encode:")
                for idx, f in enumerate(all_files, 1):
                    # Show file size for reference
                    try:
                        size = os.path.getsize(f)
                        if size < 1024:
                            size_str = f"{size}B"
                        elif size < 1024*1024:
                            size_str = f"{size/1024:.1f}KB"
                        else:
                            size_str = f"{size/(1024*1024):.1f}MB"
                        print(f"{idx}. {os.path.basename(f)} ({size_str})")
                    except:
                        print(f"{idx}. {os.path.basename(f)}")
                
                print(f"{len(all_files)+1}. Enter custom path")
                sel = input(f"Choose a file (1-{len(all_files)+1}): ").strip()
                
                if sel == str(len(all_files)+1):
                    filepath = input("Enter the path to the file to encode: ").strip()
                    filepath = os.path.expanduser(filepath)
                    if not os.path.isfile(filepath):
                        print(f"File '{filepath}' does not exist.")
                        continue
                elif sel.isdigit() and 1 <= int(sel) <= len(all_files):
                    filepath = all_files[int(sel)-1]
                else:
                    print("Invalid selection.")
                    continue
            
            print(f"Selected file: {filepath}")
            
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    text = f.read()
            except UnicodeDecodeError:
                print("Warning: File contains non-UTF-8 content. Trying with error handling...")
                try:
                    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                        text = f.read()
                except Exception as e:
                    print(f"Could not read file: {e}")
                    continue
            except Exception as e:
                print(f"Could not read file: {e}")
                continue
            
            # Check file size warning
            if len(text) > 10000:
                print(f"Warning: File is large ({len(text)} characters). This may take some time to encode.")
                proceed = input("Continue? (y/n): ").strip().lower()
                if proceed != 'y':
                    continue
            
            style = input("Choose encoding style (ascii, random, occult, custom): ").strip().lower()
            if style not in ("ascii", "random", "occult", "custom"):
                style = "ascii"
            sigil = Sigil(text, style=style)
            binary_key = sigil.generate_binary_key()
            binary_string = ''.join(binary_key[c] for c in text)
            pattern = list(range(len(binary_string)))
            import random
            random.shuffle(pattern)
            scrambled = ''.join(binary_string[i] for i in pattern)
            stego_art, char1, char0 = sigil.embed_binary_steganographic(scrambled)
            print("=== Encoded Sigil Art ===")
            print(sigil.encoded)
            print("=== Sigil Art with Embedded Binary ===")
            print(stego_art)
            save = input("Save to .si file? (y/n): ").strip().lower()
            if save == "y":
                # Suggest filename based on original file
                original_name = os.path.splitext(os.path.basename(filepath))[0]
                suggested_name = f"{original_name}_sigil"
                filename = input(f"Enter filename (without extension) [{suggested_name}]: ").strip()
                if not filename:
                    filename = suggested_name
                filename += ".si"
                Sigil.write_si_file(filename, stego_art, char1, char0, pattern, binary_key)
                print(f"{GREEN}{BOLD}Saved to {filename}{RESET}")
            continue

        # 3. Enhanced decode/decompile options
        elif choice == "3":
            print("\n🔧 DECODE & DECOMPILE SUITE 🔧")
            print("1. Manual Binary Decode (original)")
            print("2. Decompile Binary File to Sigil")
            print("3. Decode Decompiled Sigil")
            print("4. Advanced Binary Analysis")
            print("5. Hexdump to Sigil Art")
            
            decode_choice = input("Choose decode option (1-5): ").strip()
            
            if decode_choice == "1":
                # Original manual binary decode
                print("Paste the binary key (space-separated 8-bit binary values):")
                print("Example: 01001000 01100101 01101100 01101100 01101111")
                binary_input = input("Binary key: ").strip()
                
                if not binary_input:
                    print("No binary input provided.")
                    continue
                    
                binary_list = binary_input.split()
                
                print("\nDecoding options:")
                print("1. Standard decode (skip control chars)")
                print("2. Strict decode (show all chars)")  
                print("3. Verbose decode (show analysis)")
                
                mode = input("Choose mode (1/2/3): ").strip()
                
                if mode == "3":
                    decoded = Sigil.decode_binary_key_verbose(binary_list)
                elif mode == "2":
                    decoded = Sigil.decode_binary_key(binary_list, strict=True)
                    print(f"Decoded text (strict): '{decoded}'")
                else:
                    decoded = Sigil.decode_binary_key(binary_list, strict=False)
                    print(f"Decoded text (standard): '{decoded}'")
    
            elif decode_choice == "2":
                # Decompile binary file to sigil
                print("\n🔧 BINARY DECOMPILATION 🔧")
                
                binary_file = input("Enter path to binary file: ").strip()
                if not os.path.exists(binary_file):
                    print("❌ File not found!")
                    continue
                    
                print("🏗️ Supported architectures:")
                print("1. x86_64 (64-bit Intel/AMD)")
                print("2. x86_32 (32-bit Intel/AMD)")
                print("3. arm64 (64-bit ARM - perfect for Termux!)")
                print("4. mips (MIPS)")
                print("5. Auto-detect")
                
                arch_choice = input("Choose architecture (1-5): ").strip()
                arch_map = {"1": "x86_64", "2": "x86_32", "3": "arm64", "4": "mips", "5": "auto"}
                architecture = arch_map.get(arch_choice, "auto")
                
                if architecture == "auto":
                    # Simple auto-detection for Termux
                    if is_termux():
                        architecture = "arm64"
                        print("🤖 Detected Termux environment - using ARM64")
                    else:
                        architecture = "x86_64"
                        print("🖥️ Detected desktop environment - using x86_64")
                
                print(f"🔍 Decompiling {binary_file} as {architecture}...")
                
                try:
                    sigil_encoded = Sigil.decompile_machine_code(binary_file, architecture)
                    
                    output_file = input("Save sigil as (without .si): ").strip() + "_decompiled.si"
                    
                    # Save the decompiled sigil
                    Sigil.write_si_file(output_file, sigil_encoded)
                    
                    print(f"✅ Decompiled sigil saved: {output_file}")
                    print("🔮 Use option 3 to decode into human-readable format!")
                    
                except Exception as e:
                    print(f"❌ Decompilation failed: {e}")
                    print("💡 Try installing: pip install capstone keystone-engine")
    
            elif decode_choice == "3":
                # Decode decompiled sigil
                print("\n📖 DECODE DECOMPILED SIGIL 📖")
                
                si_files = [f for f in os.listdir('.') if f.endswith('.si')]
                if not si_files:
                    print("❌ No .si files found!")
                    continue
                    
                print("Available decompiled sigils:")
                for i, f in enumerate(si_files, 1):
                    # Check if it's a decompiled sigil
                    if '_decompiled' in f:
                        print(f"{i}. {f} 🔧")
                    else:
                        print(f"{i}. {f}")
                
                choice_idx = input("Choose sigil to decode: ").strip()
                if not choice_idx.isdigit() or not (1 <= int(choice_idx) <= len(si_files)):
                    print("❌ Invalid choice!")
                    continue
                    
                sigil_file = si_files[int(choice_idx) - 1]
                
                print(f"🔮 Decoding {sigil_file}...")
                
                try:
                    human_readable = Sigil.decode_decompiled_sigil(sigil_file)
                    
                    print("\n" + "="*50)
                    print("🧠 HUMAN-READABLE PSEUDOCODE 🧠")
                    print("="*50)
                    print(human_readable)
                    print("="*50)
                    
                    save_choice = input("\n💾 Save to text file? (y/n): ").strip().lower()
                    if save_choice == 'y':
                        output_file = sigil_file.replace('.si', '_readable.txt')
                        with open(output_file, 'w') as f:
                            f.write(human_readable)
                        print(f"✅ Saved to: {output_file}")
                        
                except Exception as e:
                    print(f"❌ Decoding failed: {e}")
    
            elif decode_choice == "4":
                # Advanced binary analysis
                print("\n🔬 ADVANCED BINARY ANALYSIS 🔬")
                
                file_path = input("Enter binary file path: ").strip()
                if not os.path.exists(file_path):
                    print("❌ File not found!")
                    continue
                
                # Multiple analysis modes
                print("Analysis modes:")
                print("1. Hexdump view")
                print("2. Entropy analysis")
                print("3. String extraction")
                print("4. File signature detection")
                
                analysis_mode = input("Choose analysis (1-4): ").strip()
                
                if analysis_mode == "1":
                    # Hexdump
                    with open(file_path, 'rb') as f:
                        data = f.read(256)  # First 256 bytes
                    
                    print("\n📄 HEXDUMP (first 256 bytes):")
                    for i in range(0, len(data), 16):
                        chunk = data[i:i+16]
                        hex_part = ' '.join(f'{b:02x}' for b in chunk)
                        ascii_part = ''.join(chr(b) if 32 <= b <= 126 else '.' for b in chunk)
                        print(f"{i:08x}: {hex_part:<48} |{ascii_part}|")
                
                elif analysis_mode == "2":
                    # Entropy analysis (simplified)
                    with open(file_path, 'rb') as f:
                        data = f.read()
                    
                    # Calculate byte frequency
                    freq = [0] * 256
                    for byte in data:
                        freq[byte] += 1
                    
                    # Simple entropy calculation
                    import math
                    entropy = 0
                    for f in freq:
                        if f > 0:
                            p = f / len(data)
                            entropy -= p * math.log2(p)
                    
                    print(f"\n📊 ENTROPY ANALYSIS:")
                    print(f"File size: {len(data)} bytes")
                    print(f"Entropy: {entropy:.2f} bits/byte")
                    print(f"Compression ratio estimate: {entropy/8:.2f}")
                    
                    if entropy > 7.5:
                        print("🔒 High entropy - likely encrypted/compressed")
                    elif entropy > 6.0:
                        print("📝 Medium entropy - mixed content")
                    else:
                        print("📄 Low entropy - likely text/structured data")
                
                elif analysis_mode == "3":
                    # String extraction
                    with open(file_path, 'rb') as f:
                        data = f.read()
                    
                    # Extract printable strings (length >= 4)
                    strings = []
                    current_string = ""
                    
                    for byte in data:
                        if 32 <= byte <= 126:  # Printable ASCII
                            current_string += chr(byte)
                        else:
                            if len(current_string) >= 4:
                                strings.append(current_string)
                            current_string = ""
                    
                    if current_string and len(current_string) >= 4:
                        strings.append(current_string)
                    
                    print(f"\n🔤 EXTRACTED STRINGS (first 20):")
                    for i, s in enumerate(strings[:20]):
                        print(f"{i+1:2d}: {s}")
                    
                    if len(strings) > 20:
                        print(f"... and {len(strings)-20} more strings")
                
                elif analysis_mode == "4":
                    # File signature detection
                    with open(file_path, 'rb') as f:
                        header = f.read(16)
    
                    signatures = {
                        b'\x7fELF': 'ELF executable',
                        b'\x4d\x5a': 'PE executable (Windows)',
                        b'\xca\xfe\xba\xbe': 'Mach-O executable (macOS)',
                        b'\x89PNG': 'PNG image',
                        b'\xff\xd8\xff': 'JPEG image',
                        b'GIF8': 'GIF image',
                        b'PK\x03\x04': 'ZIP archive',
                        b'\x1f\x8b': 'GZIP compressed',
                        b'BZ': 'BZIP2 compressed'
                    }
                    
                    print(f"\n🔍 FILE SIGNATURE ANALYSIS:")
                    print(f"Header bytes: {' '.join(f'{b:02x}' for b in header)}")
                    
                    detected = False
                    for sig, desc in signatures.items():
                        if header.startswith(sig):
                            print(f"✅ Detected: {desc}")
                            detected = True
                            break
                    
                    if not detected:
                        print("❓ Unknown file type")

            elif decode_choice == "5":
                # Hexdump to sigil art
                print("\n🎨 HEXDUMP TO SIGIL ART 🎨")
                
                file_path = input("Enter file path: ").strip()
                if not os.path.exists(file_path):
                    print("❌ File not found!")
                    continue
                
                with open(file_path, 'rb') as f:
                    data = f.read(1024)  # First 1KB
                
                # Convert bytes to hex string
                hex_string = ''.join(f'{b:02x}' for b in data)
                
                # Create sigil from hex data
                style = input("Choose style (ascii/occult/random): ").strip().lower() or "occult"
                sigil = Sigil(hex_string, style=style)
                
                print("\n🎨 HEXDUMP SIGIL ART:")
                print(sigil.encoded)
                
                save_choice = input("\nSave as .si file? (y/n): ").strip().lower()
                if save_choice == 'y':
                    filename = input("Enter filename (without extension): ").strip() + "_hex.si"
                    
                    # Create standard sigil encoding
                    binary_key = sigil.generate_binary_key()
                    binary_string = ''.join(binary_key[c] for c in hex_string)
                    pattern = list(range(len(binary_string)))
                    import random
                    random.shuffle(pattern)
                    scrambled = ''.join(binary_string[i] for i in pattern)
                    stego_art, char1, char0 = sigil.embed_binary_steganographic(scrambled)
                    
                    Sigil.write_si_file(filename, stego_art, char1, char0, pattern, binary_key)
                    print(f"✅ Hexdump sigil saved: {filename}")

            continue
        # 4. Functional Encoding
        elif choice == "4":
            print("\nFunctional Encoding: Hide data inside a single character")
            print("1. Encode (hide data in a character)")
            print("2. Decode (extract data from a character)")
            mode = input("Choose mode (1/2): ").strip()
    
            if mode == "1":
                host_char = input("Enter a host character (e.g., 'A'): ").strip()
                if len(host_char) != 1:
                    print("Please enter exactly one character.")
                    continue
                
                print("What type of payload do you want to hide?")
                print("1. Text")
                print("2. Image file")
                print("3. Code")
                payload_type = input("Choose payload type (1/2/3): ").strip()
                
                if payload_type == "1":
                    payload = input("Enter the text to hide: ")
                    encoded = encode_payload_in_char(host_char, payload, "text")
                elif payload_type == "2":
                    payload = input("Enter the image file path: ").strip()
                    if not os.path.isfile(payload):
                        print("Image file not found.")
                        continue
                    filename = os.path.basename(payload)
                    encoded = encode_payload_in_char(host_char, payload, "image", filename=filename)
                elif payload_type == "3":
                    lang = input("Enter the programming language (e.g., python, javascript): ").strip()
                    payload = input("Enter the code: ")
                    encoded = encode_payload_in_char(host_char, payload, "code", lang=lang)
                else:
                    print("Invalid payload type.")
                    continue
                
                print(f"\nEncoded character: {encoded}")
                print("(Note: The character may look the same, but it contains hidden data)")
                print("Copy this character to share the hidden data.")
    
            elif mode == "2":
                encoded_char = input("Paste the encoded character: ").strip()
                if not encoded_char:
                    print("No input provided.")
                    continue
                
                payload_type, payload, extra_info = decode_payload_from_char(encoded_char)
                if payload_type is None:
                    print("No hidden data found in this character.")
                else:
                    print(f"\nPayload type: {payload_type}")
                    if payload_type == "text":
                        print(f"Hidden text: {payload}")
                    elif payload_type == "image":
                        filename = f"extracted_{extra_info}"
                        with open(filename, "wb") as f:
                            f.write(payload)
                        print(f"Image extracted to: {filename}")
                    elif payload_type == "code":
                        print(f"Programming language: {extra_info}")
                        print(f"Code:\n{payload}")
            else:
                print("Invalid mode.")
            continue

        # 5. Decode from .si file (auto/self-destruct)
        elif choice == "5":
            si_files = glob.glob("*.si")
            if not si_files:
                print("No .si files found in the current directory.")
                continue
            
            print("Available .si files:")
            for i, f in enumerate(si_files, 1):
                print(f"{i}. {f}")
            
            choice_idx = input(f"Select a file to decode (1-{len(si_files)}): ").strip()
            if not choice_idx.isdigit() or not (1 <= int(choice_idx) <= len(si_files)):
                print("Invalid selection.")
                continue
            
            filename = si_files[int(choice_idx) - 1]
            
            try:
                stego_art, char1, char0, pattern, binary_key = Sigil.read_si_file(filename)
                
                # Extract the binary data from the steganographic art
                extracted_bits = []
                for c in stego_art:
                    if c == char1:
                        extracted_bits.append('1')
                    elif c == char0:
                        extracted_bits.append('0')
                
                # Unscramble the binary using the pattern
                unscrambled = [''] * len(pattern)
                for i, pos in enumerate(pattern):
                    if i < len(extracted_bits):
                        unscrambled[pos] = extracted_bits[i]
                
                # Convert binary to text
                binary_str = ''.join(unscrambled)
                binary_chunks = [binary_str[i:i+8] for i in range(0, len(binary_str), 8)]
                decoded_text = Sigil.decode_binary_key(binary_chunks)
                
                print(f"{GREEN}{BOLD}=== DECODED MESSAGE ==={RESET}")
                print(decoded_text)
                print(f"{GREEN}{BOLD}======================{RESET}")
                
                # Self-destruct option
                destruct = input(f"{RED}Self-destruct the .si file after reading? (y/n): {RESET}").strip().lower()
                if destruct == "y":
                    os.remove(filename)
                    print(f"{RED}🔥 File {filename} has been destroyed. 🔥{RESET}")
                
            except Exception as e:
                print(f"Error decoding file: {e}")
            continue

        # 6. Peek into .si file (safe, no self-destruct)
        elif choice == "6":
            si_files = glob.glob("*.si")
            if not si_files:
                print("No .si files found in the current directory.")
                continue
            
            print("Available .si files:")
            for i, f in enumerate(si_files, 1):
                print(f"{i}. {f}")
            
            choice_idx = input(f"Select a file to peek into (1-{len(si_files)}): ").strip()
            if not choice_idx.isdigit() or not (1 <= int(choice_idx) <= len(si_files)):
                print("Invalid selection.")
                continue
            
            filename = si_files[int(choice_idx) - 1]
            
            try:
                stego_art, char1, char0, pattern, binary_key = Sigil.read_si_file(filename)
                
                print(f"\n=== SIGIL FILE INFO: {filename} ===")
                print(f"Embedding characters: '{char1}' (1) and '{char0}' (0)")
                print(f"Pattern length: {len(pattern)}")
                print(f"Binary key entries: {len(binary_key)}")
                print(f"Art dimensions: {len(stego_art.splitlines())} lines")
                
                show_content = input("Show decoded content? (y/n): ").strip().lower()
                if show_content == "y":
                    # Extract and decode (same as option 5 but no self-destruct)
                    extracted_bits = []
                    for c in stego_art:
                        if c == char1:
                            extracted_bits.append('1')
                        elif c == char0:
                            extracted_bits.append('0')
                    
                    unscrambled = [''] * len(pattern)
                    for i, pos in enumerate(pattern):
                        if i < len(extracted_bits):
                            unscrambled[pos] = extracted_bits[i]
                    
                    binary_str = ''.join(unscrambled)
                    binary_chunks = [binary_str[i:i+8] for i in range(0, len(binary_str), 8)]
                    decoded_text = Sigil.decode_binary_key(binary_chunks)
                    
                    print(f"{GREEN}{BOLD}=== DECODED CONTENT ==={RESET}")
                    print(decoded_text)
                    print(f"{GREEN}{BOLD}======================{RESET}")
                
            except Exception as e:
                print(f"Error reading file: {e}")
            continue

        # 7. File management (copy, move, rename)
        elif choice == "7":
            print("\nFile Management Options:")
            print("1. Copy .si file")
            print("2. Move .si file")
            print("3. Rename .si file")
            
            mgmt_choice = input("Choose management option (1-3): ").strip()
            
            if mgmt_choice == "1":
                Sigil.copy_si_file()
            elif mgmt_choice == "2":
                Sigil.move_si_file()
            elif mgmt_choice == "3":
                Sigil.rename_si_file()
            else:
                print("Invalid choice.")
            continue

        # 8. Create Evolutionary Sigil
        elif choice == "8":
            print("\n🧬 EVOLUTIONARY SIGIL CREATION 🧬")
            
            text = input("Enter message for evolutionary sigil: ")
            style = input("Choose style (ascii/occult/random): ").strip().lower() or "occult"
            
            print("\nEvolution Types:")
            print("1. Temporal Evolution (time-based maturation)")
            print("2. Relational Evolution (dependency-based)")
            print("3. Conditional Evolution (trigger-based)")
            print("4. Cyclical Evolution (periodic maturation)")
            
            evo_type = input("Choose evolution type (1-4): ").strip()
            
            if evo_type == "1":
                # Temporal evolution
                hours = input("Hours until maturation (default: 24): ").strip()
                hours = float(hours) if hours else 24
                mature_timestamp = int(time.time() + hours * 3600)
                
                evolution_config = {
                    'state': 'immature',
                    'evolution_type': 'temporal',
                    'mature_date': mature_timestamp,
                    'dependencies': [],
                    'generation': 0,
                    'parent_sigils': [],
                    'mutation_rate': 0.1,
                    'trigger_conditions': {}
                }
                
            elif evo_type == "2":
                # Relational evolution
                dep_file = input("Enter dependency .si file (or press Enter for none): ").strip()
                dependencies = [dep_file] if dep_file and os.path.exists(dep_file) else []
                
                evolution_config = {
                    'state': 'immature',
                    'evolution_type': 'relational',
                    'mature_date': None,
                    'dependencies': dependencies,
                    'generation': 0,
                    'parent_sigils': [],
                    'mutation_rate': 0.05,
                    'trigger_conditions': {}
                }
                
            elif evo_type == "3":
                # Conditional evolution
                condition = input("Enter trigger condition (e.g., 'system_load > 50'): ").strip()
                
                evolution_config = {
                    'state': 'immature',
                    'evolution_type': 'conditional',
                    'mature_date': None,
                    'dependencies': [],
                    'generation': 0,
                    'parent_sigils': [],
                    'mutation_rate': 0.2,
                    'trigger_conditions': {'condition': condition}
                }
                
            elif evo_type == "4":
                # Cyclical evolution
                cycle_hours = input("Cycle length in hours (default: 1): ").strip()
                cycle_hours = float(cycle_hours) if cycle_hours else 1
                
                evolution_config = {
                    'state': 'immature',
                    'evolution_type': 'cyclical',
                    'mature_date': None,
                    'dependencies': [],
                    'generation': 0,
                    'parent_sigils': [],
                    'mutation_rate': 0.0,
                    'trigger_conditions': {'cycle_length': cycle_hours * 3600}
                }
            else:
                print("Invalid evolution type.")
                continue
            
            filename = input("Enter filename (without .si): ").strip() + ".si"
            
            # Create the sigil normally first
            sigil = Sigil(text, style=style)
            binary_key = sigil.generate_binary_key()
            binary_string = ''.join(binary_key[c] for c in text)
            pattern = list(range(len(binary_string)))
            import random
            random.shuffle(pattern)
            scrambled = ''.join(binary_string[i] for i in pattern)
            stego_art, char1, char0 = sigil.embed_binary_steganographic(scrambled)
            
            # Write as evolutionary sigil
            Sigil.write_evolutionary_si_file(filename, stego_art, char1, char0, pattern, binary_key, evolution_config)
            
            print(f"🧬 Evolutionary sigil created: {filename}")
            print(f"Evolution type: {evolution_config['evolution_type']}")
            print(f"State: {evolution_config['state']}")
            continue

        # 9. Check Evolution Status
        elif choice == "9":
            si_files = [f for f in glob.glob("*.si") if 'evolutionary' in open(f, 'r').read()[:100]]
            if not si_files:
                print("No evolutionary sigils found.")
                continue
            
            print("Evolutionary sigils:")
            for i, f in enumerate(si_files, 1):
                print(f"{i}. {f}")
            
            choice_idx = input(f"Select sigil to check (1-{len(si_files)}): ").strip()
            if not choice_idx.isdigit() or not (1 <= int(choice_idx) <= len(si_files)):
                print("Invalid selection.")
                continue
            
            filename = si_files[int(choice_idx) - 1]
            
            can_evolve, reason = Sigil.check_evolution_conditions(filename)
            
            print(f"\n🧬 EVOLUTION STATUS: {filename}")
            print(f"Can evolve: {'✅ YES' if can_evolve else '❌ NO'}")
            print(f"Reason: {reason}")
            continue

        # 10. Force Evolution
        elif choice == "10":
            si_files = [f for f in glob.glob("*.si")]
            if not si_files:
                print("No .si files found.")
                continue
            
            print("Available sigils:")
            for i, f in enumerate(si_files, 1):
                print(f"{i}. {f}")
            
            choice_idx = input(f"Select sigil to evolve (1-{len(si_files)}): ").strip()
            if not choice_idx.isdigit() or not (1 <= int(choice_idx) <= len(si_files)):
                print("Invalid selection.")
                continue
            
            filename = si_files[int(choice_idx) - 1]
            
            try:
                evolved_file = Sigil.evolve_sigil(filename)
                print(f"🎉 Evolution successful!")
                print(f"Evolved sigil: {evolved_file}")
            except Exception as e:
                print(f"Evolution failed: {e}")
            continue

        # 11. Create Mythos Sigil (Self-Executing)
        elif choice == "11":
            print("\n🔮 MYTHOS SIGIL CREATION 🔮")
            print("Choose mythos type:")
            print("1. Instant Mythos (activates immediately)")
            print("2. Time-Decay Mythos (activates after delay)")
            
            mythos_type = input("Choose type (1/2): ").strip()
            
            text = input("Enter the secret message: ")
            style = input("Choose style (occult/ascii/random): ").strip().lower() or "occult"
            filename = input("Enter filename (without extension): ").strip() + ".si"
            
            if mythos_type == "1":
                # Instant mythos
                si_file, py_file = Sigil.create_mythos_sigil(filename, text, style)
                print(f"\n🔮 INSTANT MYTHOS CREATED!")
                print(f"✨ Execute: python {py_file}")
                
            elif mythos_type == "2":
                # Time-decay mythos with entropy options
                print("\nTime unit:")
                print("1. Minutes")
                print("2. Hours") 
                print("3. Days")
                
                time_unit = input("Choose time unit (1/2/3): ").strip()
                
                if time_unit == "1":
                    minutes = float(input("Minutes until activation: "))
                    hours = minutes / 60
                elif time_unit == "2":
                    hours = float(input("Hours until activation: "))
                elif time_unit == "3":
                    days = float(input("Days until activation: "))
                    hours = days * 24
                else:
                    hours = 24  # Default
                
                # NEW: Entropy decay option
                print("\n🧬 Entropy Decay Options:")
                print("1. Stable message (traditional)")
                print("2. Entropic decay (living cryptography)")
                
                entropy_choice = input("Choose entropy mode (1/2): ").strip()
                
                if entropy_choice == "2":
                    print("⚠️ ENTROPIC MODE ENABLED")
                    print("📖 Your message will begin degrading after one week")
                    print("🧬 Environmental stress will cause adaptive mutations")
                    print("🛡️ Defensive mechanisms will activate under analysis")
                    
                    entropy_threshold = input("Hours before entropy begins (default 168 = 1 week): ").strip()
                    entropy_threshold = float(entropy_threshold) if entropy_threshold else 168
                    
                    si_file, py_file = Sigil.create_time_decay_mythos(filename, text, hours, style, 
                                                                      enable_entropy_decay=True, 
                                                                      entropy_threshold=entropy_threshold)
                    print(f"\n🧬 ENTROPIC MYTHOS CREATED!")
                    print(f"⚗️ Will begin degrading after {entropy_threshold} hours")
                else:
                    si_file, py_file = Sigil.create_time_decay_mythos(filename, text, hours, style)
                    print(f"\n⏰ STABLE MYTHOS CREATED!")
                
                print(f"⏰ Will activate in {hours} hours")
                print(f"✨ Test: python {py_file}")
            else:
                print("Invalid mythos type.")
            continue

        # 12. Exit
        elif choice == "12":
            print("🔮 May your sigils reveal their secrets when the time is right... ✨")
            break
        
        else:
            print("Invalid choice. Please select 1-12.")


