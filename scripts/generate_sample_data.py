#!/usr/bin/env python3
"""
Generate sample FASTQ data for testing the quality control notebook
"""

import random
import gzip
from pathlib import Path

def generate_random_sequence(length=150):
    """Generate a random DNA sequence."""
    bases = ['A', 'T', 'G', 'C']
    return ''.join(random.choice(bases) for _ in range(length))

def generate_quality_scores(length=150, mean_quality=35):
    """Generate realistic quality scores."""
    qualities = []
    for i in range(length):
        # Simulate quality degradation toward end of read
        pos_factor = 1.0 - (i / length) * 0.3
        quality = max(20, int(random.normalvariate(mean_quality * pos_factor, 5)))
        quality = min(40, quality)  # Cap at 40
        qualities.append(chr(quality + 33))  # Convert to ASCII
    return ''.join(qualities)

def create_sample_fastq(filename, num_reads=1000):
    """Create a sample FASTQ file."""
    Path(filename).parent.mkdir(parents=True, exist_ok=True)
    
    with gzip.open(filename, 'wt') as f:
        for i in range(num_reads):
            # FASTQ format: @header, sequence, +, quality
            header = f"@read_{i+1:06d} simulated_read"
            sequence = generate_random_sequence()
            plus = "+"
            quality = generate_quality_scores()
            
            f.write(f"{header}\n{sequence}\n{plus}\n{quality}\n")
    
    print(f"Created {filename} with {num_reads} reads")

if __name__ == "__main__":
    # Create sample data
    data_dir = Path("../data/raw")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    print("Generating sample FASTQ files for testing...")
    
    create_sample_fastq(data_dir / "sample_R1.fastq.gz", 1000)
    create_sample_fastq(data_dir / "sample_R2.fastq.gz", 1000)
    
    print("Sample FASTQ files created successfully!")
    print("You can now run the quality control notebook to see the analysis.")