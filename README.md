# Quantum Cryptography Projects

This directory contains implementations of quantum cryptographic protocols that provide security guarantees based on the laws of quantum mechanics.

## Projects

### 1. BB84 Quantum Key Distribution (`bb84_qkd.py`)
**Difficulty**: Beginner  
**Description**: Implements the first and most famous quantum cryptography protocol for secure key distribution.

**Key Features**:
- Complete BB84 protocol implementation
- Simulation of quantum channel with noise
- Eavesdropping detection and analysis
- Security assessment based on quantum bit error rate (QBER)
- Visualization of protocol performance
- Privacy amplification and error correction considerations

**Usage**:
```python
from bb84_qkd import BB84Protocol

# Create BB84 protocol instance
bb84 = BB84Protocol(num_qubits=200, eve_present=True, error_rate=0.02)

# Run key distribution
protocol_data = bb84.run_key_distribution()

# Analyze security
security_analysis = bb84.estimate_eavesdropping(protocol_data)

# Visualize results
bb84.visualize_protocol(protocol_data)
```

**Protocol Steps**:
1. Alice generates random bits and bases
2. Alice prepares qubits according to her bits and bases
3. Alice sends qubits to Bob through quantum channel
4. Bob chooses random bases and measures qubits
5. Alice and Bob publicly compare bases (keeping bits secret)
6. They keep only bits where bases matched (sifted key)
7. Error estimation and eavesdropping detection
8. Privacy amplification and error correction

**Security Principles**:
- **No-cloning theorem**: Prevents perfect copying of quantum states
- **Measurement disturbance**: Eavesdropping introduces detectable errors
- **Information vs. disturbance tradeoff**: More information gain → more disturbance

### 2. E91 Protocol (Coming Soon)
**Difficulty**: Intermediate  
**Description**: Entanglement-based quantum key distribution protocol using Bell inequality violations.

**Planned Features**:
- Entangled photon pair generation
- Bell inequality measurement
- CHSH violation testing
- Device-independent security

## Security Analysis Features

### Eavesdropping Detection
- Quantum Bit Error Rate (QBER) calculation
- Information vs. disturbance analysis
- Mutual information calculations
- Security parameter estimation

### Privacy Amplification
- Key length optimization
- Error correction efficiency
- Information leakage quantification
- Final key security assessment

## Requirements

- Qiskit >= 0.45.0
- NumPy >= 1.24.0
- Matplotlib >= 3.7.0
- Seaborn >= 0.12.0

## Running the Projects

```bash
# Run BB84 protocol demonstration
python bb84_qkd.py

# Test with different parameters
python -c "from bb84_qkd import BB84Protocol; 
          bb84 = BB84Protocol(num_qubits=100, eve_present=True); 
          data = bb84.run_key_distribution(); 
          print(f'QBER: {data[\"error_rate\"]*100:.1f}%')"
```

## Learning Objectives

1. **Understand quantum cryptographic principles**
2. **Implement quantum communication protocols**
3. **Analyze security of quantum channels**
4. **Simulate eavesdropping attacks**
5. **Calculate information-theoretic security bounds**

## Advanced Topics

### Error Correction
- Cascade protocol implementation
- LDPC codes for QKD
- Reconciliation efficiency optimization

### Privacy Amplification
- Universal hash functions
- Toeplitz matrices
- Extractor constructions

### Real-world Considerations
- Decoy state protocols
- Finite key effects
- Device imperfections
- Side-channel attacks

## Next Steps

After mastering BB84:
1. Implement decoy-state BB84 for practical security
2. Try entanglement-based protocols (E91, BBM92)
3. Explore measurement-device-independent QKD
4. Implement post-processing (error correction + privacy amplification)
5. Study continuous-variable QKD protocols

## References

- [Original BB84 Paper (1984)](https://arxiv.org/abs/2003.06557)
- [QKD Tutorial Review](https://arxiv.org/abs/1902.07965)
- [Security Proofs for QKD](https://arxiv.org/abs/quant-ph/0503005)
- [Practical QKD Systems](https://arxiv.org/abs/1903.03996)

## Security Note

This is an educational implementation. Real-world QKD systems require:
- Authentication of classical channel
- Precise error rate estimation
- Sophisticated error correction
- Privacy amplification with proven security
- Protection against side-channel attacks
- Regular security parameter updates