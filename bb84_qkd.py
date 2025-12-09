#!/usr/bin/env python3
"""
BB84 Quantum Key Distribution Protocol Implementation
Implements the first quantum cryptography protocol for secure key exchange.
"""

import numpy as np
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, Aer, execute
from qiskit.visualization import plot_histogram
import random
import hashlib
from typing import List, Tuple, Dict
import seaborn as sns


class BB84Protocol:
    """
    Implementation of the BB84 Quantum Key Distribution Protocol.
    
    BB84 allows two parties (Alice and Bob) to establish a shared secret key
    with information-theoretic security guaranteed by quantum mechanics.
    """
    
    def __init__(self, num_qubits: int = 100, eve_present: bool = False, error_rate: float = 0.0):
        """
        Initialize BB84 protocol parameters.
        
        Args:
            num_qubits: Number of qubits to use for key generation
            eve_present: Whether to simulate eavesdropper (Eve)
            error_rate: Artificial error rate for simulation (0.0 to 1.0)
        """
        self.num_qubits = num_qubits
        self.eve_present = eve_present
        self.error_rate = error_rate
        
        # Alice's random bits and bases
        self.alice_bits = []
        self.alice_bases = []
        
        # Bob's random bases and measured bits
        self.bob_bases = []
        self.bob_bits = []
        
        # Eve's intercepted information (if present)
        self.eve_bases = []
        self.eve_bits = []
        
        # Final sifted key
        self.sifted_key = []
        
        print(f"BB84 Protocol initialized with {num_qubits} qubits")
        print(f"Eve present: {eve_present}")
        print(f"Error rate: {error_rate}")
    
    def generate_random_bits_and_bases(self, num_bits: int) -> Tuple[List[int], List[int]]:
        """
        Generate random bits and measurement bases.
        
        Args:
            num_bits: Number of random bits and bases to generate
            
        Returns:
            Tuple of (bits, bases) where bases are 0 for Z-basis, 1 for X-basis
        """
        bits = [random.randint(0, 1) for _ in range(num_bits)]
        bases = [random.randint(0, 1) for _ in range(num_bits)]
        return bits, bases
    
    def prepare_qubit(self, bit: int, basis: int) -> QuantumCircuit:
        """
        Prepare a qubit in the state specified by bit and basis.
        
        Args:
            bit: Classical bit (0 or 1)
            basis: Measurement basis (0 for Z, 1 for X)
            
        Returns:
            QuantumCircuit with 1 qubit prepared in the specified state
        """
        circuit = QuantumCircuit(1, 1)
        
        if basis == 0:  # Z-basis
            if bit == 1:
                circuit.x(0)
        else:  # X-basis
            if bit == 0:
                circuit.h(0)
            else:  # bit == 1
                circuit.x(0)
                circuit.h(0)
        
        return circuit
    
    def measure_qubit(self, circuit: QuantumCircuit, basis: int) -> QuantumCircuit:
        """
        Measure a qubit in the specified basis.
        
        Args:
            circuit: Quantum circuit with qubit to measure
            basis: Measurement basis (0 for Z, 1 for X)
            
        Returns:
            Circuit with measurement applied
        """
        if basis == 1:  # X-basis
            circuit.h(0)
        
        circuit.measure(0, 0)
        return circuit
    
    def simulate_eavesdropping(self, qubit_circuit: QuantumCircuit) -> Tuple[QuantumCircuit, int, int]:
        """
        Simulate Eve intercepting and measuring the qubit.
        
        Args:
            qubit_circuit: Circuit representing the qubit sent by Alice
            
        Returns:
            Tuple of (modified_circuit, eve_basis, eve_bit)
        """
        if not self.eve_present:
            return qubit_circuit, None, None
        
        # Eve chooses random basis
        eve_basis = random.randint(0, 1)
        eve_circuit = self.measure_qubit(qubit_circuit.copy(), eve_basis)
        
        # Run Eve's measurement
        backend = Aer.get_backend('qasm_simulator')
        job = execute(eve_circuit, backend, shots=1)
        result = job.result()
        counts = result.get_counts()
        eve_bit = int(list(counts.keys())[0], 2)
        
        # Eve prepares new qubit based on her measurement
        new_circuit = self.prepare_qubit(eve_bit, eve_basis)
        
        return new_circuit, eve_basis, eve_bit
    
    def introduce_errors(self, bits: List[int]) -> List[int]:
        """
        Introduce artificial errors for simulation.
        
        Args:
            bits: Original bits
            
        Returns:
            Bits with errors introduced
        """
        if self.error_rate == 0:
            return bits
        
        error_bits = bits.copy()
        for i in range(len(bits)):
            if random.random() < self.error_rate:
                error_bits[i] = 1 - error_bits[i]  # Flip bit
        
        return error_bits
    
    def run_key_distribution(self) -> Dict:
        """
        Run the complete BB84 key distribution protocol.
        
        Returns:
            Dictionary containing all protocol data and results
        """
        print("\nStarting BB84 key distribution protocol...")
        
        # Step 1: Alice generates random bits and bases
        print("Step 1: Alice generates random bits and bases")
        self.alice_bits, self.alice_bases = self.generate_random_bits_and_bases(self.num_qubits)
        
        # Step 2: Alice prepares and sends qubits
        print("Step 2: Alice prepares qubits")
        alice_qubits = []
        for i in range(self.num_qubits):
            qubit = self.prepare_qubit(self.alice_bits[i], self.alice_bases[i])
            alice_qubits.append(qubit)
        
        # Step 3: Simulate eavesdropping (if present)
        if self.eve_present:
            print("Step 3: Eve intercepts qubits")
            intercepted_qubits = []
            for qubit in alice_qubits:
                intercepted_qubit, eve_basis, eve_bit = self.simulate_eavesdropping(qubit)
                intercepted_qubits.append(intercepted_qubit)
                self.eve_bases.append(eve_basis)
                self.eve_bits.append(eve_bit)
            alice_qubits = intercepted_qubits
        
        # Step 4: Bob chooses random bases and measures
        print("Step 4: Bob chooses bases and measures qubits")
        self.bob_bases, _ = self.generate_random_bits_and_bases(self.num_qubits)
        
        for i, qubit in enumerate(alice_qubits):
            # Bob measures in his chosen basis
            measurement_circuit = self.measure_qubit(qubit.copy(), self.bob_bases[i])
            
            # Run measurement
            backend = Aer.get_backend('qasm_simulator')
            job = execute(measurement_circuit, backend, shots=1)
            result = job.result()
            counts = result.get_counts()
            measured_bit = int(list(counts.keys())[0], 2)
            
            self.bob_bits.append(measured_bit)
        
        # Introduce errors if specified
        self.bob_bits = self.introduce_errors(self.bob_bits)
        
        # Step 5: Basis reconciliation
        print("Step 5: Basis reconciliation")
        matching_indices = []
        for i in range(self.num_qubits):
            if self.alice_bases[i] == self.bob_bases[i]:
                matching_indices.append(i)
        
        # Step 6: Form sifted key
        alice_sifted = [self.alice_bits[i] for i in matching_indices]
        bob_sifted = [self.bob_bits[i] for i in matching_indices]
        
        print(f"Original qubits: {self.num_qubits}")
        print(f"Matching bases: {len(matching_indices)} ({len(matching_indices)/self.num_qubits*100:.1f}%)")
        print(f"Sifted key length: {len(alice_sifted)}")
        
        # Calculate error rate
        errors = sum(1 for a, b in zip(alice_sifted, bob_sifted) if a != b)
        error_rate = errors / len(alice_sifted) if alice_sifted else 0
        
        print(f"Errors in sifted key: {errors} ({error_rate*100:.1f}%)")
        
        # Return complete protocol data
        return {
            'alice_bits': self.alice_bits,
            'alice_bases': self.alice_bases,
            'bob_bits': self.bob_bits,
            'bob_bases': self.bob_bases,
            'eve_bits': self.eve_bits if self.eve_present else None,
            'eve_bases': self.eve_bases if self.eve_present else None,
            'matching_indices': matching_indices,
            'alice_sifted': alice_sifted,
            'bob_sifted': bob_sifted,
            'sifted_key_length': len(alice_sifted),
            'error_rate': error_rate,
            'qber': error_rate,  # Quantum Bit Error Rate
            'eve_present': self.eve_present
        }
    
    def estimate_eavesdropping(self, protocol_data: Dict, error_threshold: float = 0.1) -> Dict:
        """
        Estimate the presence of eavesdropping based on error rates.
        
        Args:
            protocol_data: Data from run_key_distribution()
            error_threshold: Maximum acceptable error rate
            
        Returns:
            Dictionary with eavesdropping analysis
        """
        qber = protocol_data['qber']  # Quantum Bit Error Rate
        
        # Theoretical expected error rates
        if protocol_data['eve_present']:
            # If Eve is present and uses random bases, expect 25% error rate
            expected_error = 0.25
        else:
            # Normal quantum channel errors (typically 1-5%)
            expected_error = 0.05
        
        # Estimate Eve's information
        if protocol_data['eve_present']:
            # Eve knows bits where her basis matched Alice's and Bob's
            eve_knowledge = 0
            for i in protocol_data['matching_indices']:
                if (i < len(protocol_data['eve_bases']) and 
                    protocol_data['eve_bases'][i] == protocol_data['alice_bases'][i]):
                    eve_knowledge += 1
            
            eve_info_rate = eve_knowledge / len(protocol_data['matching_indices']) if protocol_data['matching_indices'] else 0
        else:
            eve_info_rate = 0
        
        # Security decision
        if qber > error_threshold:
            security_status = "INSECURE - Potential eavesdropping detected"
            action = "Abort protocol and use different channel"
        else:
            security_status = "SECURE - Error rate within acceptable bounds"
            action = "Proceed with privacy amplification"
        
        analysis = {
            'qber': qber,
            'error_threshold': error_threshold,
            'security_status': security_status,
            'recommended_action': action,
            'eve_info_rate': eve_info_rate,
            'expected_vs_observed': {
                'expected': expected_error,
                'observed': qber,
                'difference': abs(qber - expected_error)
            }
        }
        
        return analysis
    
    def visualize_protocol(self, protocol_data: Dict):
        """
        Create visualizations of the protocol results.
        
        Args:
            protocol_data: Data from run_key_distribution()
        """
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('BB84 Quantum Key Distribution Protocol Results', fontsize=16)
        
        # 1. Basis choice comparison
        ax1 = axes[0, 0]
        matching_bases = sum(1 for a, b in zip(protocol_data['alice_bases'], protocol_data['bob_bases']) if a == b)
        different_bases = len(protocol_data['alice_bases']) - matching_bases
        
        ax1.pie([matching_bases, different_bases], 
                labels=['Matching Bases', 'Different Bases'],
                autopct='%1.1f%%',
                colors=['green', 'red'])
        ax1.set_title('Basis Choice Agreement')
        
        # 2. Error rate analysis
        ax2 = axes[0, 1]
        error_rates = [protocol_data['error_rate'], 1 - protocol_data['error_rate']]
        labels = ['Errors', 'Correct Bits']
        ax2.pie(error_rates, labels=labels, autopct='%1.1f%%', colors=['red', 'green'])
        ax2.set_title(f'Error Rate in Sifted Key\n(QBER: {protocol_data["error_rate"]*100:.1f}%)')
        
        # 3. Key length efficiency
        ax3 = axes[1, 0]
        stages = ['Original', 'After Basis Reconciliation', 'After Error Correction']
        lengths = [len(protocol_data['alice_bits']), 
                    protocol_data['sifted_key_length'],
                    int(protocol_data['sifted_key_length'] * (1 - protocol_data['error_rate']))]
        
        bars = ax3.bar(stages, lengths, color=['blue', 'orange', 'green'])
        ax3.set_ylabel('Key Length (bits)')
        ax3.set_title('Key Length at Different Stages')
        
        # Add value labels on bars
        for bar, length in zip(bars, lengths):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                    str(length), ha='center', va='bottom')
        
        # 4. Eavesdropping impact (if Eve is present)
        ax4 = axes[1, 1]
        if protocol_data['eve_present']:
            # Show Eve's basis choices vs Alice's
            eve_correct_basis = 0
            for i, (alice_base, eve_base) in enumerate(zip(protocol_data['alice_bases'], protocol_data['eve_bases'])):
                if alice_base == eve_base:
                    eve_correct_basis += 1
            
            ax4.pie([eve_correct_basis, len(protocol_data['alice_bases']) - eve_correct_basis],
                    labels=['Eve Correct Basis', 'Eve Wrong Basis'],
                    autopct='%1.1f%%',
                    colors=['yellow', 'red'])
            ax4.set_title('Eve\'s Basis Choice Accuracy')
        else:
            ax4.text(0.5, 0.5, 'No Eavesdropping\nSimulated', 
                    ha='center', va='center', fontsize=14)
            ax4.set_title('Security Status')
        
        plt.tight_layout()
        plt.savefig('bb84_protocol_results.png', dpi=300, bbox_inches='tight')
        plt.show()


class BB84SecurityAnalysis:
    """Advanced security analysis for BB84 protocol."""
    
    @staticmethod
    def calculate_mutual_information(alice_data: List[int], bob_data: List[int], 
                                   eve_data: List[int] = None) -> Dict:
        """
        Calculate mutual information between parties.
        
        Args:
            alice_data: Alice's bits
            bob_data: Bob's bits
            eve_data: Eve's bits (optional)
            
        Returns:
            Dictionary with mutual information values
        """
        def entropy(data: List[int]) -> float:
            """Calculate binary entropy."""
            if not data:
                return 0
            p1 = sum(data) / len(data)
            p0 = 1 - p1
            if p1 == 0 or p0 == 0:
                return 0
            return -p0 * math.log2(p0) - p1 * math.log2(p1)
        
        def joint_entropy(data1: List[int], data2: List[int]) -> float:
            """Calculate joint entropy of two binary variables."""
            if len(data1) != len(data2) or not data1:
                return 0
            
            counts = {(0,0): 0, (0,1): 0, (1,0): 0, (1,1): 0}
            for b1, b2 in zip(data1, data2):
                counts[(b1, b2)] += 1
            
            total = len(data1)
            h = 0
            for count in counts.values():
                if count > 0:
                    p = count / total
                    h -= p * math.log2(p)
            return h
        
        # Calculate entropies
        h_a = entropy(alice_data)
        h_b = entropy(bob_data)
        h_ab = joint_entropy(alice_data, bob_data)
        
        # Mutual information
        i_ab = h_a + h_b - h_ab
        
        result = {
            'alice_entropy': h_a,
            'bob_entropy': h_b,
            'joint_entropy': h_ab,
            'mutual_information_ab': i_ab
        }
        
        if eve_data:
            h_e = entropy(eve_data)
            h_ae = joint_entropy(alice_data, eve_data)
            h_be = joint_entropy(bob_data, eve_data)
            
            i_ae = h_a + h_e - h_ae
            i_be = h_b + h_e - h_be
            
            result.update({
                'eve_entropy': h_e,
                'mutual_information_ae': i_ae,
                'mutual_information_be': i_be
            })
        
        return result
    
    @staticmethod
    def estimate_key_security(sifted_key_length: int, qber: float, 
                            information_leakage: float = 0.0) -> Dict:
        """
        Estimate the security of the final key.
        
        Args:
            sifted_key_length: Length of sifted key
            qber: Quantum bit error rate
            information_leakage: Estimated information leakage to Eve
            
        Returns:
            Security analysis results
        """
        # Error correction efficiency (typically 1.1-1.3)
        ec_efficiency = 1.2
        
        # Privacy amplification
        # Final key length = sifted_key_length - error_correction - privacy_amplification
        ec_bits = int(sifted_key_length * qber * ec_efficiency)
        pa_bits = int(sifted_key_length * (qber + information_leakage) * 2)  # Conservative estimate
        
        final_key_length = sifted_key_length - ec_bits - pa_bits
        
        return {
            'original_key_length': sifted_key_length,
            'error_correction_bits': ec_bits,
            'privacy_amplification_bits': pa_bits,
            'final_key_length': final_key_length,
            'efficiency': final_key_length / sifted_key_length if sifted_key_length > 0 else 0,
            'security_parameter': max(0, final_key_length)
        }


def demonstrate_bb84_protocol():
    """
    Demonstrate BB84 protocol with different scenarios.
    """
    print("BB84 Quantum Key Distribution Protocol Demonstration")
    print("=" * 60)
    
    scenarios = [
        {"name": "Ideal Channel", "eve_present": False, "error_rate": 0.0},
        {"name": "Noisy Channel", "eve_present": False, "error_rate": 0.05},
        {"name": "With Eavesdropper", "eve_present": True, "error_rate": 0.0},
        {"name": "Noisy + Eavesdropper", "eve_present": True, "error_rate": 0.03}
    ]
    
    results = []
    
    for scenario in scenarios:
        print(f"\n{'='*60}")
        print(f"Scenario: {scenario['name']}")
        print('='*60)
        
        # Run BB84 protocol
        bb84 = BB84Protocol(
            num_qubits=200,
            eve_present=scenario["eve_present"],
            error_rate=scenario["error_rate"]
        )
        
        protocol_data = bb84.run_key_distribution()
        results.append({"scenario": scenario["name"], "data": protocol_data})
        
        # Security analysis
        security_analysis = bb84.estimate_eavesdropping(protocol_data, error_threshold=0.1)
        
        print(f"\nSecurity Analysis:")
        print(f"QBER: {security_analysis['qber']*100:.1f}%")
        print(f"Security Status: {security_analysis['security_status']}")
        print(f"Recommended Action: {security_analysis['recommended_action']}")
        
        # Visualize results
        bb84.visualize_protocol(protocol_data)
    
    # Compare scenarios
    print(f"\n{'='*60}")
    print("Comparison of All Scenarios")
    print('='*60)
    
    for result in results:
        data = result["data"]
        print(f"\n{result['scenario']}:")
        print(f"  Sifted key length: {data['sifted_key_length']}")
        print(f"  QBER: {data['error_rate']*100:.1f}%")
        print(f"  Eve present: {data['eve_present']}")


if __name__ == "__main__":
    import math
    demonstrate_bb84_protocol()