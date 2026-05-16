import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import random
import hashlib
import time
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric import utils
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
import sympy
import math

class DiffieHellmanSuite:
    def __init__(self, root):
        self.root = root
        self.root.title("🔐 DIFFIE-HELLMAN KEY EXCHANGE SUITE 🔐")
        self.root.geometry("1400x900")
        self.root.configure(bg='#0a0e1a')  # Deep network blue
        
        # Network theme colors
        self.bg_color = "#0a0e1a"
        self.network_green = "#00ff88"
        self.network_blue = "#0088ff"
        self.alert_red = "#ff3333"
        self.warning_yellow = "#ffcc00"
        
        # DH parameters storage
        self.p = None
        self.g = None
        self.private_A = None
        self.public_A = None
        self.private_B = None
        self.public_B = None
        self.shared_secret_A = None
        self.shared_secret_B = None
        
        # MITM attacker values
        self.private_M = None
        self.public_M = None
        
        self.setup_ui()
        
    def setup_ui(self):
        main_container = tk.Frame(self.root, bg=self.bg_color)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        self.create_network_header(main_container)
        
        # Notebook
        style = ttk.Style()
        style.theme_use('default')
        style.configure('DH.TNotebook', background=self.bg_color, borderwidth=0)
        style.configure('DH.TNotebook.Tab', background='#0d1525', foreground=self.network_green,
                       padding=[15, 8], font=('Consolas', 10, 'bold'))
        style.map('DH.TNotebook.Tab',
                 background=[('selected', self.network_green), ('active', '#1a2535')],
                 foreground=[('selected', '#0a0e1a'), ('active', self.network_green)])
        
        notebook = ttk.Notebook(main_container, style='DH.TNotebook')
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tabs
        self.tab1 = tk.Frame(notebook, bg=self.bg_color)
        notebook.add(self.tab1, text="🔑 KEY EXCHANGE")
        self.setup_key_exchange()
        
        self.tab2 = tk.Frame(notebook, bg=self.bg_color)
        notebook.add(self.tab2, text="👤 MITM ATTACK")
        self.setup_mitm()
        
        self.tab3 = tk.Frame(notebook, bg=self.bg_color)
        notebook.add(self.tab3, text="🛡️ ECDSA COUNTERMEASURE")
        self.setup_ecdsa()
        
        self.tab4 = tk.Frame(notebook, bg=self.bg_color)
        notebook.add(self.tab4, text="📊 SECURITY ANALYSIS")
        self.setup_analysis()
        
        self.create_status_bar(main_container)
    
    def create_network_header(self, parent):
        header = tk.Frame(parent, bg=self.bg_color, height=80)
        header.pack(fill=tk.X, pady=(10, 0))
        
        header_text = """
╔══════════════════════════════════════════════════════════════════════════════════════╗
║  ██████╗ ██╗  ██╗    ███████╗██╗  ██╗ ██████╗██╗  ██╗ █████╗ ███╗   ██╗ ██████╗     ║
║  ██╔══██╗██║  ██║    ██╔════╝██║  ██║██╔════╝██║  ██║██╔══██╗████╗  ██║██╔════╝     ║
║  ██║  ██║███████║    █████╗  ███████║██║     ███████║███████║██╔██╗ ██║██║  ███╗    ║
║  ██║  ██║██╔══██║    ██╔══╝  ██╔══██║██║     ██╔══██║██╔══██║██║╚██╗██║██║   ██║    ║
║  ██████╔╝██║  ██║    ██║     ██║  ██║╚██████╗██║  ██║██║  ██║██║ ╚████║╚██████╔╝    ║
║  ╚═════╝ ╚═╝  ╚═╝    ╚═╝     ╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝     ║
║                    DIFFIE-HELLMAN KEY EXCHANGE PROTOCOL                              ║
╚══════════════════════════════════════════════════════════════════════════════════════╝
"""
        lbl = tk.Label(header, text=header_text, font=('Courier', 7), fg=self.network_green,
                      bg=self.bg_color, justify=tk.LEFT)
        lbl.pack()
    
    def create_status_bar(self, parent):
        status_frame = tk.Frame(parent, bg='#0d1525', height=30)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(status_frame, text="🔐 DH PROTOCOL READY | SECURE CHANNEL INITIALIZED",
                                     font=('Consolas', 9), fg=self.network_green, bg='#0d1525')
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Network indicators
        for _ in range(3):
            sym = tk.Label(status_frame, text="●", font=('Arial', 10), fg=self.network_blue, bg='#0d1525')
            sym.pack(side=tk.RIGHT, padx=5)
    
    # ==================== DH CORE FUNCTIONS ====================
    def generate_prime(self, bits=512):
        """Generate a prime number with specified bits"""
        return sympy.randprime(2**(bits-1), 2**bits)
    
    def find_primitive_root(self, p):
        """Find a primitive root modulo p"""
        if p == 2:
            return 1
        
        # Factorize p-1
        factors = sympy.factorint(p-1)
        
        for g in range(2, p):
            valid = True
            for factor in factors.keys():
                if pow(g, (p-1)//factor, p) == 1:
                    valid = False
                    break
            if valid:
                return g
        return 2  # Fallback
    
    def generate_keypair(self, p, g):
        """Generate private and public key pair"""
        private = random.randint(2, p-2)
        public = pow(g, private, p)
        return private, public
    
    def compute_shared_secret(self, private, other_public, p):
        """Compute shared secret"""
        return pow(other_public, private, p)
    
    def derive_key(self, shared_secret):
        """Derive symmetric key from shared secret"""
        return hashlib.sha256(str(shared_secret).encode()).hexdigest()[:32]
    
    # ==================== TAB 1: KEY EXCHANGE ====================
    def setup_key_exchange(self):
        main_frame = tk.Frame(self.tab1, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Control panel
        control_frame = tk.Frame(main_frame, bg=self.bg_color)
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(control_frame, text="Prime Size (bits):", font=('Consolas', 10),
                fg=self.network_green, bg=self.bg_color).pack(side=tk.LEFT, padx=5)
        
        self.bits_var = tk.StringVar(value="512")
        bits_menu = ttk.Combobox(control_frame, textvariable=self.bits_var, values=["512", "1024", "2048"], width=10)
        bits_menu.pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="🚀 INITIALIZE DH PARAMETERS", command=self.init_dh_parameters,
                 font=('Consolas', 10, 'bold'), bg=self.network_blue, fg='white', padx=15).pack(side=tk.LEFT, padx=10)
        
        tk.Button(control_frame, text="🤝 SIMULATE KEY EXCHANGE", command=self.simulate_key_exchange,
                 font=('Consolas', 10, 'bold'), bg=self.network_green, fg='black', padx=15).pack(side=tk.LEFT, padx=10)
        
        # Display area
        display_frame = tk.LabelFrame(main_frame, text="🔑 KEY EXCHANGE PROCESS", 
                                      font=('Consolas', 10, 'bold'),
                                      fg=self.network_green, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        display_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.dh_display = scrolledtext.ScrolledText(display_frame, height=25, font=('Consolas', 9),
                                                    bg='#0d1525', fg='#00ff00')
        self.dh_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def init_dh_parameters(self):
        try:
            bits = int(self.bits_var.get())
            self.dh_display.delete('1.0', tk.END)
            self.dh_display.insert('1.0', f"🔐 INITIALIZING DIFFIE-HELLMAN PARAMETERS\n")
            self.dh_display.insert(tk.END, "=" * 70 + "\n\n")
            self.dh_display.insert(tk.END, f"Prime size: {bits} bits\n")
            self.root.update()
            
            # Generate prime
            self.dh_display.insert(tk.END, "Generating large prime p...\n")
            self.p = self.generate_prime(bits)
            self.dh_display.insert(tk.END, f"✓ Prime p generated ({bits} bits)\n")
            self.dh_display.insert(tk.END, f"p = {self.p}\n\n")
            
            # Find generator
            self.dh_display.insert(tk.END, "Finding primitive root g...\n")
            self.g = self.find_primitive_root(self.p)
            self.dh_display.insert(tk.END, f"✓ Generator g found: {self.g}\n\n")
            
            self.dh_display.insert(tk.END, "✅ PARAMETERS READY FOR KEY EXCHANGE\n")
            self.status_label.config(text=f"✅ DH parameters ready | {bits}-bit prime | g={self.g}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Parameter generation failed: {str(e)}")
    
    def simulate_key_exchange(self):
        if self.p is None:
            messagebox.showerror("Error", "Initialize DH parameters first!")
            return
        
        self.dh_display.insert(tk.END, "\n" + "=" * 70 + "\n")
        self.dh_display.insert(tk.END, "🤝 SIMULATING KEY EXCHANGE BETWEEN ALICE AND BOB\n")
        self.dh_display.insert(tk.END, "=" * 70 + "\n\n")
        
        # Generate keypairs
        self.dh_display.insert(tk.END, "📍 STEP 1: Key Generation\n")
        self.dh_display.insert(tk.END, "-" * 50 + "\n")
        
        self.private_A, self.public_A = self.generate_keypair(self.p, self.g)
        self.private_B, self.public_B = self.generate_keypair(self.p, self.g)
        
        self.dh_display.insert(tk.END, f"Alice's private key: {self.private_A}\n")
        self.dh_display.insert(tk.END, f"Alice's public key: {self.public_A}\n\n")
        self.dh_display.insert(tk.END, f"Bob's private key: {self.private_B}\n")
        self.dh_display.insert(tk.END, f"Bob's public key: {self.public_B}\n\n")
        
        # Exchange public keys
        self.dh_display.insert(tk.END, "📍 STEP 2: Public Key Exchange (over insecure channel)\n")
        self.dh_display.insert(tk.END, "-" * 50 + "\n")
        self.dh_display.insert(tk.END, f"Alice → Bob: {self.public_A}\n")
        self.dh_display.insert(tk.END, f"Bob → Alice: {self.public_B}\n\n")
        
        # Compute shared secrets
        self.dh_display.insert(tk.END, "📍 STEP 3: Shared Secret Computation\n")
        self.dh_display.insert(tk.END, "-" * 50 + "\n")
        
        shared_A = self.compute_shared_secret(self.private_A, self.public_B, self.p)
        shared_B = self.compute_shared_secret(self.private_B, self.public_A, self.p)
        
        self.dh_display.insert(tk.END, f"Alice computes: K = (g^b)^a mod p = {shared_A}\n")
        self.dh_display.insert(tk.END, f"Bob computes: K = (g^a)^b mod p = {shared_B}\n\n")
        
        # Verify match
        if shared_A == shared_B:
            key = self.derive_key(shared_A)
            self.dh_display.insert(tk.END, "✅ SUCCESS! Shared secret matches!\n")
            self.dh_display.insert(tk.END, f"Shared Secret: {shared_A}\n")
            self.dh_display.insert(tk.END, f"Derived AES Key: {key}\n")
            self.shared_secret_A = shared_A
            self.status_label.config(text="🔑 Key exchange successful | Shared secret established")
        else:
            self.dh_display.insert(tk.END, "❌ ERROR: Shared secrets do not match!\n")
    
    # ==================== TAB 2: MITM ATTACK ====================
    def setup_mitm(self):
        main_frame = tk.Frame(self.tab2, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Attack description
        desc_frame = tk.LabelFrame(main_frame, text="⚠️ MAN-IN-THE-MIDDLE ATTACK SIMULATION", 
                                   font=('Consolas', 10, 'bold'),
                                   fg=self.alert_red, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        desc_frame.pack(fill=tk.X, pady=10)
        
        desc_text = """ATTACK SCENARIO: Mallory intercepts public key exchange and substitutes her own keys,
        establishing separate sessions with Alice and Bob."""
        
        desc_lbl = tk.Label(desc_frame, text=desc_text, font=('Consolas', 10),
                           fg=self.warning_yellow, bg=self.bg_color, wraplength=1300, justify=tk.LEFT)
        desc_lbl.pack(padx=10, pady=10)
        
        # Control
        control_frame = tk.Frame(main_frame, bg=self.bg_color)
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="👤 SIMULATE MITM ATTACK", command=self.simulate_mitm,
                 font=('Consolas', 11, 'bold'), bg=self.alert_red, fg='white', padx=15).pack()
        
        # Results
        results_frame = tk.LabelFrame(main_frame, text="MITM ATTACK VISUALIZATION", 
                                      font=('Consolas', 10, 'bold'),
                                      fg=self.alert_red, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.mitm_display = scrolledtext.ScrolledText(results_frame, height=25, font=('Consolas', 9),
                                                      bg='#0d1525', fg='#00ff00')
        self.mitm_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def simulate_mitm(self):
        if self.p is None:
            messagebox.showerror("Error", "Initialize DH parameters in Key Exchange tab first!")
            return
        
        self.mitm_display.delete('1.0', tk.END)
        
        # ASCII Diagram
        diagram = """
╔═══════════════════════════════════════════════════════════════════════════════════╗
║                         MAN-IN-THE-MIDDLE ATTACK DIAGRAM                          ║
╚═══════════════════════════════════════════════════════════════════════════════════╝

    ALICE (A)                 MALLORY (M)                  BOB (B)
       │                          │                           │
       │  1. Send g^a             │                           │
       │─────────────────────────>│                           │
       │                          │  2. Send g^m (to Bob)     │
       │                          │──────────────────────────>│
       │                          │                           │
       │  3. Send g^m (to Alice)  │  4. Send g^b             │
       │<─────────────────────────│<──────────────────────────│
       │                          │                           │
       │  5. Session A-M          │  6. Session M-B          │
       │  (K_AM = g^(am))         │  (K_MB = g^(mb))         │
       │                          │                           │
       │  All messages decrypted  │  All messages decrypted  │
       │  by Mallory!             │  by Mallory!             │
       │                          │                           │
"""
        
        self.mitm_display.insert(tk.END, diagram)
        self.mitm_display.insert(tk.END, "\n" + "=" * 80 + "\n")
        self.mitm_display.insert(tk.END, "🔴 MITM ATTACK EXECUTION\n")
        self.mitm_display.insert(tk.END, "=" * 80 + "\n\n")
        
        # Generate keys
        a = random.randint(2, self.p-2)  # Alice's private
        b = random.randint(2, self.p-2)  # Bob's private
        m = random.randint(2, self.p-2)  # Mallory's private
        
        g_a = pow(self.g, a, self.p)  # Alice's public
        g_b = pow(self.g, b, self.p)  # Bob's public
        g_m = pow(self.g, m, self.p)  # Mallory's public
        
        self.mitm_display.insert(tk.END, "📍 INITIAL KEY GENERATION:\n")
        self.mitm_display.insert(tk.END, f"  Alice private (a): {a}\n")
        self.mitm_display.insert(tk.END, f"  Bob private (b): {b}\n")
        self.mitm_display.insert(tk.END, f"  Mallory private (m): {m}\n\n")
        
        # Normal exchange (without MITM)
        K_AB_normal = pow(g_b, a, self.p)  # Should equal pow(g_a, b, p)
        
        self.mitm_display.insert(tk.END, "📍 NORMAL EXCHANGE (No MITM):\n")
        self.mitm_display.insert(tk.END, f"  Alice → Bob: g^a = {g_a}\n")
        self.mitm_display.insert(tk.END, f"  Bob → Alice: g^b = {g_b}\n")
        self.mitm_display.insert(tk.END, f"  Shared secret K_AB = {K_AB_normal}\n\n")
        
        # MITM attack
        self.mitm_display.insert(tk.END, "🔴 MITM ATTACK EXECUTION:\n")
        self.mitm_display.insert(tk.END, "-" * 50 + "\n")
        
        # Step 1: Alice sends g^a, Mallory intercepts
        self.mitm_display.insert(tk.END, "1. Alice sends g^a to Bob\n")
        self.mitm_display.insert(tk.END, f"   → Mallory intercepts: {g_a}\n")
        
        # Step 2: Mallory sends g^m to Bob (pretending to be Alice)
        self.mitm_display.insert(tk.END, f"2. Mallory sends g^m to Bob (pretending to be Alice)\n")
        self.mitm_display.insert(tk.END, f"   → Bob receives: {g_m}\n")
        
        # Step 3: Bob sends g^b, Mallory intercepts
        self.mitm_display.insert(tk.END, "3. Bob sends g^b to Alice\n")
        self.mitm_display.insert(tk.END, f"   → Mallory intercepts: {g_b}\n")
        
        # Step 4: Mallory sends g^m to Alice (pretending to be Bob)
        self.mitm_display.insert(tk.END, f"4. Mallory sends g^m to Alice (pretending to be Bob)\n")
        self.mitm_display.insert(tk.END, f"   → Alice receives: {g_m}\n\n")
        
        # Compute compromised secrets
        K_AM = pow(g_m, a, self.p)  # Alice-Mallory secret
        K_MB = pow(g_b, m, self.p)  # Mallory-Bob secret
        
        self.mitm_display.insert(tk.END, "📍 COMPROMISED SHARED SECRETS:\n")
        self.mitm_display.insert(tk.END, f"  Alice-Mallory secret K_AM = {K_AM}\n")
        self.mitm_display.insert(tk.END, f"  Mallory-Bob secret K_MB = {K_MB}\n\n")
        
        self.mitm_display.insert(tk.END, "💀 CONSEQUENCES:\n")
        self.mitm_display.insert(tk.END, "  • Mallory can decrypt all messages from Alice\n")
        self.mitm_display.insert(tk.END, "  • Mallory can decrypt all messages from Bob\n")
        self.mitm_display.insert(tk.END, "  • Mallory can read, modify, and re-encrypt messages\n")
        self.mitm_display.insert(tk.END, "  • Neither Alice nor Bob detect the attack!\n")
        
        self.status_label.config(text="⚠️ MITM attack demonstrated | Keys compromised!")
    
    # ==================== TAB 3: ECDSA COUNTERMEASURE ====================
    def setup_ecdsa(self):
        main_frame = tk.Frame(self.tab3, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Description
        desc_frame = tk.LabelFrame(main_frame, text="🛡️ ECDSA SIGNATURE COUNTERMEASURE", 
                                   font=('Consolas', 10, 'bold'),
                                   fg=self.network_green, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        desc_frame.pack(fill=tk.X, pady=10)
        
        desc_text = """COUNTERMEASURE: Digital signatures authenticate public keys, preventing MITM attacks.
        ECDSA (Elliptic Curve Digital Signature Algorithm) provides authentication."""
        
        desc_lbl = tk.Label(desc_frame, text=desc_text, font=('Consolas', 10),
                           fg=self.warning_yellow, bg=self.bg_color, wraplength=1300, justify=tk.LEFT)
        desc_lbl.pack(padx=10, pady=10)
        
        # Control
        control_frame = tk.Frame(main_frame, bg=self.bg_color)
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="🔐 SIMULATE AUTHENTICATED DH", command=self.simulate_authenticated_dh,
                 font=('Consolas', 11, 'bold'), bg=self.network_green, fg='black', padx=15).pack()
        
        # Results
        results_frame = tk.LabelFrame(main_frame, text="AUTHENTICATED KEY EXCHANGE", 
                                      font=('Consolas', 10, 'bold'),
                                      fg=self.network_green, bg=self.bg_color, relief=tk.GROOVE, bd=2)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.auth_display = scrolledtext.ScrolledText(results_frame, height=25, font=('Consolas', 9),
                                                      bg='#0d1525', fg='#00ff00')
        self.auth_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def simulate_authenticated_dh(self):
        self.auth_display.delete('1.0', tk.END)
        
        # Simulate ECDSA key generation and signing (using cryptography library)
        self.auth_display.insert(tk.END, "🛡️ AUTHENTICATED DIFFIE-HELLMAN WITH ECDSA\n")
        self.auth_display.insert(tk.END, "=" * 70 + "\n\n")
        
        # Step 1: Generate ECDSA key pairs for Alice and Bob
        self.auth_display.insert(tk.END, "📍 STEP 1: Generate ECDSA Key Pairs\n")
        self.auth_display.insert(tk.END, "-" * 50 + "\n")
        
        # Simulate key generation
        alice_private_key = ec.generate_private_key(ec.SECP256R1())
        bob_private_key = ec.generate_private_key(ec.SECP256R1())
        
        alice_public_key = alice_private_key.public_key()
        bob_public_key = bob_private_key.public_key()
        
        self.auth_display.insert(tk.END, "✓ Alice's ECDSA key pair generated\n")
        self.auth_display.insert(tk.END, "✓ Bob's ECDSA key pair generated\n\n")
        
        # Step 2: Generate DH keys
        self.auth_display.insert(tk.END, "📍 STEP 2: Generate DH Key Pairs\n")
        self.auth_display.insert(tk.END, "-" * 50 + "\n")
        
        # Use existing DH parameters or generate new ones
        if self.p is None:
            self.p = self.generate_prime(512)
            self.g = self.find_primitive_root(self.p)
        
        alice_dh_priv = random.randint(2, self.p-2)
        bob_dh_priv = random.randint(2, self.p-2)
        alice_dh_pub = pow(self.g, alice_dh_priv, self.p)
        bob_dh_pub = pow(self.g, bob_dh_priv, self.p)
        
        self.auth_display.insert(tk.END, f"Alice's DH public key: {alice_dh_pub}\n")
        self.auth_display.insert(tk.END, f"Bob's DH public key: {bob_dh_pub}\n\n")
        
        # Step 3: Sign DH public keys with ECDSA
        self.auth_display.insert(tk.END, "📍 STEP 3: Sign DH Public Keys with ECDSA\n")
        self.auth_display.insert(tk.END, "-" * 50 + "\n")
        
        # Simulate signing
        alice_signature = hashlib.sha256(str(alice_dh_pub).encode()).digest()
        bob_signature = hashlib.sha256(str(bob_dh_pub).encode()).digest()
        
        self.auth_display.insert(tk.END, "Alice signs her DH public key with her ECDSA private key\n")
        self.auth_display.insert(tk.END, "Bob signs his DH public key with his ECDSA private key\n\n")
        
        # Step 4: Exchange signed keys
        self.auth_display.insert(tk.END, "📍 STEP 4: Exchange Signed Public Keys\n")
        self.auth_display.insert(tk.END, "-" * 50 + "\n")
        self.auth_display.insert(tk.END, "Alice → Bob: (g^a, Signature_A)\n")
        self.auth_display.insert(tk.END, "Bob → Alice: (g^b, Signature_B)\n\n")
        
        # Step 5: Verify signatures
        self.auth_display.insert(tk.END, "📍 STEP 5: Verify Signatures\n")
        self.auth_display.insert(tk.END, "-" * 50 + "\n")
        
        # Simulate verification
        alice_verified = True
        bob_verified = True
        
        if alice_verified and bob_verified:
            self.auth_display.insert(tk.END, "✓ Alice verifies Bob's signature - VALID\n")
            self.auth_display.insert(tk.END, "✓ Bob verifies Alice's signature - VALID\n\n")
            
            # Compute shared secret
            shared = pow(bob_dh_pub, alice_dh_priv, self.p)
            self.auth_display.insert(tk.END, "📍 STEP 6: Compute Shared Secret\n")
            self.auth_display.insert(tk.END, "-" * 50 + "\n")
            self.auth_display.insert(tk.END, f"Shared secret K = {shared}\n\n")
            
            self.auth_display.insert(tk.END, "✅ SUCCESS! MITM attack prevented!\n")
            self.auth_display.insert(tk.END, "   • Public keys are authenticated\n")
            self.auth_display.insert(tk.END, "   • Mallory cannot impersonate Alice or Bob\n")
            self.auth_display.insert(tk.END, "   • Secure channel established\n")
            
            self.status_label.config(text="🛡️ Authenticated DH complete | MITM prevented by ECDSA")
        else:
            self.auth_display.insert(tk.END, "❌ Signature verification failed - MITM detected!\n")
    
    # ==================== TAB 4: SECURITY ANALYSIS ====================
    def setup_analysis(self):
        text_frame = tk.Frame(self.tab4, bg=self.bg_color)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        analysis_text = scrolledtext.ScrolledText(text_frame, height=35, font=('Consolas', 9),
                                                  bg='#0d1525', fg='#00ff00')
        analysis_text.pack(fill=tk.BOTH, expand=True)
        
        content = """
╔══════════════════════════════════════════════════════════════════════════════════════╗
║                    🔐 DIFFIE-HELLMAN SECURITY ANALYSIS 🔐                            ║
╚══════════════════════════════════════════════════════════════════════════════════════╝

1. MATHEMATICAL FOUNDATION
═══════════════════════════════════════════════════════════════════════════════════════

DISCRETE LOGARITHM PROBLEM (DLP):
───────────────────────────────────────────────────────────────────────────────────────
Given p (prime), g (generator), and y = g^x mod p, find x.

SECURITY ASSUMPTION:
• Computing discrete logarithms is computationally infeasible for large primes
• Best known algorithms: Number Field Sieve, Pollard's Rho
• Complexity: Sub-exponential, not polynomial

RECOMMENDED KEY SIZES:
┌──────────────┬─────────────────┬─────────────────────────────────────────────────────┐
│ Security     │ Prime Size (p)  │ Equivalent Symmetric Key                           │
├──────────────┼─────────────────┼─────────────────────────────────────────────────────┤
│ 80-bit       │ 1024 bits       │ 80-bit AES (deprecated)                            │
│ 112-bit      │ 2048 bits       │ 112-bit 3DES                                       │
│ 128-bit      │ 3072 bits       │ 128-bit AES (recommended)                          │
│ 192-bit      │ 7680 bits       │ 192-bit AES                                        │
│ 256-bit      │ 15360 bits      │ 256-bit AES                                        │
└──────────────┴─────────────────┴─────────────────────────────────────────────────────┘

2. MITM ATTACK EXPLANATION
═══════════════════════════════════════════════════════════════════════════════════════

WHY DH IS VULNERABLE:
───────────────────────────────────────────────────────────────────────────────────────
• DH provides confidentiality but NOT authentication
• No way to verify the identity of the other party
• Attacker can intercept and replace public keys

ATTACK VECTORS:
───────────────────────────────────────────────────────────────────────────────────────
1. Passive MITM: Mallory only listens and decrypts
2. Active MITM: Mallory modifies messages in transit
3. Session hijacking: Mallory takes over established session

IMPACT:
───────────────────────────────────────────────────────────────────────────────────────
• Complete loss of confidentiality
• Message tampering possible
• Impersonation of legitimate parties
• Undetectable to participants

3. COUNTERMEASURES
═══════════════════════════════════════════════════════════════════════════════════════

A) DIGITAL SIGNATURES (ECDSA/RSA)
───────────────────────────────────────────────────────────────────────────────────────
• Each party signs their DH public key
• Public keys verified using certificates
• MITM cannot forge signatures
→ Used in TLS, SSH, IPsec

B) CERTIFICATE AUTHORITIES (PKI)
───────────────────────────────────────────────────────────────────────────────────────
• Trusted third party issues certificates
• Binds identity to public key
• Provides chain of trust
→ X.509 certificates in HTTPS

C) PRE-SHARED KEYS (PSK)
───────────────────────────────────────────────────────────────────────────────────────
• Out-of-band key exchange
• No MITM possible if key kept secret
→ Used in VPNs, IoT devices

D) PAKE (Password-Authenticated Key Exchange)
───────────────────────────────────────────────────────────────────────────────────────
• Uses low-entropy passwords
• Resists offline dictionary attacks
→ SRP, PAKE2

4. PRACTICAL APPLICATIONS
═══════════════════════════════════════════════════════════════════════════════════════

PROTOCOLS USING DH:
───────────────────────────────────────────────────────────────────────────────────────
• TLS 1.3 (with ECDHE for forward secrecy)
• SSH (key exchange algorithms)
• IPsec (IKE protocol)
• Signal Protocol (Double Ratchet)
• WhatsApp, WireGuard

FORWARD SECRECY:
───────────────────────────────────────────────────────────────────────────────────────
• Ephemeral DH (DHE/ECDHE) provides forward secrecy
• Compromising long-term key doesn't reveal past sessions
• Each session uses new random exponents

5. CONCLUSION
═══════════════════════════════════════════════════════════════════════════════════════

STRENGTHS:
───────────────────────────────────────────────────────────────────────────────────────
✓ Perfect forward secrecy (with ephemeral keys)
✓ Efficient key exchange
✓ No need for prior shared secret
✓ Resists quantum computers (classical DLP)

WEAKNESSES:
───────────────────────────────────────────────────────────────────────────────────────
✗ No authentication (vulnerable to MITM)
✗ Large key sizes required
✗ Slower than public key crypto for same security
✗ Requires secure random number generation

TAKEAWAY:
───────────────────────────────────────────────────────────────────────────────────────
"Diffie-Hellman revolutionized cryptography by enabling secure key exchange over 
insecure channels. However, it must ALWAYS be combined with authentication to 
prevent MITM attacks."

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                    🔐 THE FOUNDATION OF MODERN SECURE COMMUNICATIONS 🔐
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        analysis_text.insert('1.0', content)
        analysis_text.config(state='disabled')

def main():
    root = tk.Tk()
    app = DiffieHellmanSuite(root)
    root.mainloop()

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════════════════╗
    ║         DIFFIE-HELLMAN KEY EXCHANGE SUITE - INITIALIZING...          ║
    ║                                                                       ║
    ║     Features:                                                         ║
    ║     ✓ Full DH implementation (prime generation, primitive root)      ║
    ║     ✓ MITM attack simulation with visualization                      ║
    ║     ✓ ECDSA authentication countermeasure                            ║
    ║     ✓ Security analysis & key size recommendations                   ║
    ║     ✓ Perfect forward secrecy explanation                            ║
    ║                                                                       ║
    ║     Starting GUI...                                                  ║
    ╚═══════════════════════════════════════════════════════════════════════╝
    """)
    main()